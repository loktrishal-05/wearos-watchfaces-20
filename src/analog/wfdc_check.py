"""Measurement helpers for the watch face entry. Runs locally; nothing is uploaded.
Needs: pip install pillow numpy

  python wfdc_check.py lit   always_on.png [--threshold 24]   -> % lit pixels inside the inscribed circle
  python wfdc_check.py contrast "#e8f0f2" "#0a1216"           -> WCAG contrast ratio
  python wfdc_check.py cvd   face.png                         -> writes face_protan/deutan/tritan/gray.png
  python wfdc_check.py times 20                               -> random times for glance self-tests
  python wfdc_check.py score trials.csv                       -> accuracy and median seconds
"""
import sys, csv, random, statistics
import numpy as np
from PIL import Image

def lit(path, threshold=24):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    h, w, _ = a.shape
    yy, xx = np.ogrid[:h, :w]
    r = min(h, w) / 2
    inside = (xx - w / 2) ** 2 + (yy - h / 2) ** 2 <= r * r
    on = (a.max(axis=2) > threshold) & inside
    return 100.0 * on.sum() / inside.sum()

def _lin(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def _srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255

def _lum(hexc):
    h = hexc.lstrip("#"); rgb = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])
    l = _lin(rgb); return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2]

def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

# approximate dichromacy matrices (Machado et al. 2009, severity 1.0), applied in linear RGB
M = {
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
def cvd(path):
    base = path.rsplit(".", 1)[0]
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(float)
    lin = _lin(rgb)
    for name, m in M.items():
        out = _srgb(lin @ np.array(m).T)
        Image.fromarray(out.astype("uint8")).save(f"{base}_{name}.png")
    Image.fromarray(np.asarray(Image.open(path).convert("L"))).save(f"{base}_gray.png")
    return [f"{base}_{n}.png" for n in (*M, "gray")]

def times(n):
    return sorted({f"{random.randint(1, 12)}:{random.randint(0, 59):02d}" for _ in range(n * 3)}, key=lambda _: random.random())[:n]

def score(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    ok = [r for r in rows if r["shown"].strip() == r["read"].strip()]
    secs = [float(r["seconds"]) for r in rows if r.get("seconds")]
    return len(ok), len(rows), (statistics.median(secs) if secs else None)

if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "lit":
        t = int(args[args.index("--threshold") + 1]) if "--threshold" in args else 24
        print("%.1f%% lit pixels (threshold %d); target <= 10%%" % (lit(args[0], t), t))
    elif cmd == "contrast":
        c = contrast(args[0], args[1])
        print("%.2f:1  text>=4.5 %s  time>=7 %s" % (c, "PASS" if c >= 4.5 else "FAIL", "PASS" if c >= 7 else "FAIL"))
    elif cmd == "cvd":
        print("wrote:", *cvd(args[0]))
    elif cmd == "times":
        print(*times(int(args[0])), sep="\n")
    elif cmd == "score":
        ok, n, med = score(args[0]); print(f"{ok}/{n} correct ({100*ok/n:.0f}%), median seconds: {med}")
    else:
        print(__doc__)

def _selftest():
    # runs with: python -c "import wfdc_check; wfdc_check._selftest()"
    import tempfile, os
    d = tempfile.mkdtemp(); p = os.path.join(d, "t.png")
    a = np.zeros((466, 466, 3), "uint8"); a[200:230, 200:266] = 255        # 30x66 lit block
    Image.fromarray(a).save(p)
    expected = 100 * 30 * 66 / (np.pi * 233 ** 2)
    assert abs(lit(p) - expected) < 0.3, (lit(p), expected)
    assert abs(contrast("#000000", "#ffffff") - 21) < 0.01 and abs(contrast("#777777", "#777777") - 1) < 1e-6
    assert len(cvd(p)) == 4 and all(os.path.exists(f) for f in cvd(p))
    csvp = os.path.join(d, "s.csv"); open(csvp, "w").write("shown,read,seconds\n4:37,4:37,1\n9:05,9:15,2\n")
    assert score(csvp) == (1, 2, 1.5)
    assert len(times(5)) == 5
    return "selftest ok"
