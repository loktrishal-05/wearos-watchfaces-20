"""render frames of a VRM avatar in headless Chrome (three.js + three-vrm) -> list of PIL RGBA images"""
import subprocess, sys, time, base64, io, os, atexit, threading, http.server, socketserver, functools
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))   # = 09_WearOS_Watchface/src15 ; served root is its parent
SERVE = os.path.abspath(os.path.join(ROOT, ".."))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
_SRV = {}


class TS(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True


def serve(port=8765):
    if port not in _SRV:
        s = TS(("127.0.0.1", port), functools.partial(Q, directory=SERVE)); threading.Thread(target=s.serve_forever, daemon=True).start(); _SRV[port] = s
    return _SRV[port]
class Avatar:
    def __init__(self, vrm_rel, port=8765):
        self.srv = serve(port); self.pw = sync_playwright().start()
        self.br = self.pw.chromium.launch(channel="chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        self.pg = self.br.new_page(viewport={"width": 900, "height": 900}); self.pg.on("pageerror", lambda e: print("PAGEERR", e))
        self.pg.goto(f"http://127.0.0.1:{port}/src15/vrm_render/viewer.html?m=/{vrm_rel}"); self.pg.wait_for_function("window.READY || window.ERR", timeout=120000)
        err = self.pg.evaluate("window.ERR"); assert not err, err
    def frame(self, **p):
        d = self.pg.evaluate("p => window.pose(p)", p); self.eyes = self.pg.evaluate("window.EYES"); return Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert("RGBA")
    def close(self): self.br.close(); self.pw.stop()
if __name__ == "__main__":
    a = Avatar(sys.argv[1]); a.frame(expr={}).save(sys.argv[2]); a.close()
