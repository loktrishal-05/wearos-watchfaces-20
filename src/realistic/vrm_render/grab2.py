import io, base64, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from grab import serve
from PIL import Image
from playwright.sync_api import sync_playwright
class GLB:
    def __init__(self, rel, port=8765, hide=''):
        serve(port); self.pw = sync_playwright().start(); self.br = self.pw.chromium.launch(channel="chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        self.pg = self.br.new_page(viewport={"width": 900, "height": 900}); self.pg.on("pageerror", lambda e: print("PAGEERR", e)); self.pg.goto(f"http://127.0.0.1:{port}/src/realistic/vrm_render/viewer2.html?m=/{rel}&hide={hide}")
        self.pg.wait_for_function("window.READY || window.ERR", timeout=120000); err = self.pg.evaluate("window.ERR"); assert not err, err; self.info = self.pg.evaluate("window.INFO")
    def frame(self, **p): d = self.pg.evaluate("p => window.pose(p)", p); self.eyes = self.pg.evaluate("window.EYES"); self.mouth = self.pg.evaluate("window.MOUTH"); return Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert("RGBA")
    def close(self): self.br.close(); self.pw.stop()
