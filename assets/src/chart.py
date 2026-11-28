"""Regenerate the monthly order charts with Python's standard library."""

from pathlib import Path
from xml.etree import ElementTree as ET


MONTHS = [
    ("Apr", 669), ("May", 1178), ("Jun", 1499), ("Jul", 2111),
    ("Aug", 2603), ("Sep", 2344), ("Oct", 2914), ("Nov", 2357),
]
PARTIAL_MONTHS = {"Apr", "Nov"}
ASSETS = Path(__file__).resolve().parents[1]


def draw(theme, background, text, secondary, bar, partial_bar, baseline):
    svg = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg", "width": "800", "height": "300",
        "viewBox": "0 0 800 300", "role": "img", "aria-labelledby": "title description",
    })
    ET.SubElement(svg, "title", id="title").text = "Monthly orders in 2026, excluding cancellations"
    values = ", ".join(f"{month} {orders:,}" for month, orders in MONTHS)
    ET.SubElement(svg, "desc", id="description").text = (
        f"{values}. April starts on the 20th and November ends on the 27th."
    )
    ET.SubElement(svg, "rect", width="800", height="300", fill=background)
    group = ET.SubElement(svg, "g", {"font-family": "system-ui, -apple-system, Segoe UI, sans-serif"})

    def label(x, y, value, size, color, weight="400", align="start"):
        ET.SubElement(group, "text", {
            "x": str(x), "y": str(y), "fill": color, "font-size": str(size),
            "font-weight": weight, "text-anchor": align,
        }).text = value

    label(32, 35, "Orders by month", 24, text, "650")
    label(32, 60, "2026  ·  Excludes cancelled orders", 15, secondary)
    bottom = 226
    band = 92
    width = 52
    for index, (month, orders) in enumerate(MONTHS):
        center = 32 + band * index + band // 2
        height = round(orders * 132 / 3000, 2)
        top = round(bottom - height, 2)
        partial = month in PARTIAL_MONTHS
        ET.SubElement(group, "rect", {
            "x": str(center - width // 2), "y": str(top), "width": str(width),
            "height": str(height), "fill": partial_bar if partial else bar,
        })
        label(center, top - 9, f"{orders:,}", 17, text, "600", "middle")
        label(center, 250, month + ("*" if partial else ""), 15, text, align="middle")
    ET.SubElement(group, "line", {
        "x1": "32", "x2": "768", "y1": str(bottom), "y2": str(bottom), "stroke": baseline,
    })
    label(32, 282, "* Partial months. April starts on the 20th and November ends on the 27th.", 14, secondary)
    ET.indent(svg, space="  ")
    (ASSETS / f"orders-by-month-{theme}.svg").write_text(
        ET.tostring(svg, encoding="unicode") + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    draw("light", "#ffffff", "#172423", "#455853", "#187965", "#84beaf", "#b1c4bf")
    draw("dark", "#0d1117", "#f0f6f4", "#b1c2bd", "#35a88a", "#8ad1c0", "#415851")
