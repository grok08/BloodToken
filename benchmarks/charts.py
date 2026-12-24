"""Regenerate the README charts from the same results as COMPARISON.md."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1]
out = root / "docs/charts"
out.mkdir(exist_ok=True)
data = json.loads((root / "results/comparison.json").read_text())
rss = json.loads((root / "results/native_rss.json").read_text())
groups = {"latin": "Latin", "asian": "East Asian", "mixed": "Mixed"}
series = {
    "before": ("BloodToken before", "#94a3b8"),
    "after": ("BloodToken", "#5ce1be"),
    "buffer": ("tiktoken buffer", "#8abaff"),
    "hf": ("Hugging Face", "#f9be76"),
}


def chart(file, title, labels, maximum, memory=False):
    step = 40 * len(labels) + 28
    height = 104 + len(groups) * step
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="960",
                     height=str(height), viewBox=f"0 0 960 {height}", role="img")
    ET.SubElement(svg, "title").text = title

    def rect(x, y, width, h, color, radius=0):
        ET.SubElement(svg, "rect", x=str(x), y=str(y), width=str(width),
                      height=str(h), fill=color, rx=str(radius))

    def text(x, y, value, size=18, color="#e6edf6", weight=400, anchor="start"):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill=color, **{
            "font-family": "Arial, DejaVu Sans, sans-serif", "font-size": str(size),
            "font-weight": str(weight), "text-anchor": anchor}).text = value

    rect(0, 0, 960, height, "#101923", 16)
    text(24, 40, title, 25, weight=700)
    text(934, 39, "o200k_base   /   lower is better", 17, "#b3c4d5", anchor="end")
    for tick in range(5):
        x = 364 + 116 * tick
        text(x, 76, f"{maximum * tick / 4:g}", 16, "#aabed2", anchor="middle")
        rect(x, 88, 1, height - 117, "#304154")
    for i, (group, label) in enumerate(groups.items()):
        case = f"o200k_base/{group}.txt"
        y = 92 + i * step
        if i:
            rect(24, y - 14, 912, 1, "#304154")
        text(24, y + 20 * len(labels) + 6, label, 19, weight=700)
        for j, key in enumerate(labels):
            name, color = series[key]
            if key == "after" and "before" in labels:
                name += " after"
            if memory and key in rss[case]:
                value = rss[case][key]
            else:
                value = data[case][key]["peak_rss_mib" if memory else "median_ms"]
            assert 0 < value <= maximum
            cy = y + j * 40 + 20
            text(154, cy + 6, name, 18, color)
            rect(364, cy - 9, round(464 * value / maximum, 2), 18, color, 3)
            text(934, cy + 6, f"{value:,.2f}", 19, color, 700, "end")
    ET.indent(svg)
    ET.ElementTree(svg).write(out / (file + ".svg"), encoding="utf-8")


chart("speed", "Median encoding time (ms)", ["after", "buffer", "hf"], 1600)
chart("optimization", "BloodToken encoding time (ms)", ["before", "after"], 360)
chart("memory", "Peak process memory (MiB)", ["before", "after", "buffer", "hf"], 480, True)
