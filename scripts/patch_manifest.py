import sys
import xml.etree.ElementTree as ET
from pathlib import Path

manifest_path = Path(sys.argv[1] if len(sys.argv) > 1 else "tv_src/AndroidManifest.xml")
ANDROID_NS = "http://schemas.android.com/apk/res/android"
NS = f"{{{ANDROID_NS}}}"

ET.register_namespace("android", ANDROID_NS)
tree = ET.parse(manifest_path)
root = tree.getroot()


def ensure_feature(name: str, required: str = "false") -> None:
    for elem in root.findall("uses-feature"):
        if elem.attrib.get(NS + "name") == name:
            elem.attrib[NS + "required"] = required
            return
    ET.SubElement(root, "uses-feature", {NS + "name": name, NS + "required": required})


ensure_feature("android.software.leanback", "false")
ensure_feature("android.hardware.touchscreen", "false")

app = root.find("application")
if app is not None:
    if not app.attrib.get(NS + "banner"):
        app.attrib[NS + "banner"] = "@mipmap/ic_launcher"
    app.attrib[NS + "hardwareAccelerated"] = "true"
    app.attrib[NS + "usesCleartextTraffic"] = "true"

for activity in root.findall(".//activity"):
    activity.attrib[NS + "hardwareAccelerated"] = "true"
    intent_filters = activity.findall("intent-filter")
    has_launcher = any(
        any(c.attrib.get(NS + "name") == "android.intent.category.LAUNCHER" for c in f.findall("category"))
        for f in intent_filters
    )
    if has_launcher:
        for f in intent_filters:
            cats = [c.attrib.get(NS + "name") for c in f.findall("category")]
            if (
                "android.intent.category.LAUNCHER" in cats
                and "android.intent.category.LEANBACK_LAUNCHER" not in cats
            ):
                ET.SubElement(f, "category", {NS + "name": "android.intent.category.LEANBACK_LAUNCHER"})

tree.write(manifest_path, encoding="utf-8", xml_declaration=True)

# Patch offline.html (if present) for visible D-pad focus & scrolling
offline_html = manifest_path.parent / "assets" / "offline.html"
if offline_html.exists():
    html = offline_html.read_text(encoding="utf-8", errors="ignore")
    marker = "/* TV_FOCUS_PATCH */"
    if marker not in html:
        style = (
            f"<style>{marker}"
            "html,body{overflow-y:auto!important;scroll-behavior:smooth;}"
            ":focus,:focus-visible{outline:3px solid #00e5ff!important;outline-offset:2px!important;}"
            "</style>"
        )
        if "</head>" in html:
            html = html.replace("</head>", style + "</head>", 1)
        else:
            html = style + html
        offline_html.write_text(html, encoding="utf-8")
