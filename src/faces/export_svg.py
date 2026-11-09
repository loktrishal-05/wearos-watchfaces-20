"""Layered SVG for Figma: python export_svg.py ID... -> ../build/figma/ID.svg (one <g id=layer name> per layer, circular clip)"""
import base64, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
(ROOT / "build/figma").mkdir(parents=True, exist_ok=True)
for fid in sys.argv[1:]:
    d = ROOT / "build/export" / fid; m = json.loads((d / "layers.json").read_text(encoding="utf-8")); g = ""
    for i, e in enumerate(m["layers"]):
        b = base64.b64encode((d / e["file"]).read_bytes()).decode()
        g += f'<g id="{i:02d} {e["name"].replace("&", "and")}"><image x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" href="data:image/png;base64,{b}"/></g>'
    (ROOT / "build/figma" / f"{fid}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="450" height="450" viewBox="0 0 450 450"><title>{fid} ({m["note"]})</title><defs><clipPath id="r"><circle cx="225" cy="225" r="225"/></clipPath></defs><g clip-path="url(#r)">{g}</g></svg>', encoding="utf-8")
    print(fid, len(m["layers"]), "layers")
