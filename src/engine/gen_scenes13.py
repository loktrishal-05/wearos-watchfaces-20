"""Backgrounds for the 3 new interactive faces (private, personal project). Generic prompts only: no people, no animals, no text, no Titan material."""
import os, subprocess, sys
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "build", "scenes_ai")); os.makedirs(OUT, exist_ok=True)
COMMON = " Extremely sharp, crisp, high detail, photorealistic, cinematic, square 1:1 composition, no people, no animals, no text, no logos, no watermark."
SCENES = {
 13: "A cozy living room corner at golden hour: a warm wooden floor in the lower third, a soft knitted rug, a large window with sunset light and potted plants, warm lamp glow, empty clear space in the center-bottom of the frame.",
 14: "A bright, friendly morning city skyline seen from a rooftop terrace: soft pastel sunrise sky in peach and teal, glass buildings in the distance, a clean empty terrace floor in the lower third.",
}
def gen(n):
    d = os.path.join(OUT, f"_w{n:02d}"); os.makedirs(d, exist_ok=True); final = os.path.join(OUT, f"scene_{n:02d}.png")
    if os.path.exists(final): return n, "exists"
    prompt = f"Use your image generation tool to create ONE image: {SCENES[n]}{COMMON} Save the final image into the current directory as scene.png. Do nothing else."
    subprocess.run(["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", prompt], cwd=d, capture_output=True, text=True, timeout=900, shell=(os.name == "nt"))
    src = os.path.join(d, "scene.png")
    if os.path.exists(src): os.replace(src, final); return n, "ok"
    return n, "no file"
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as ex:
        for n, st in ex.map(gen, [int(a) for a in sys.argv[1:]] or list(SCENES)): print(n, st, flush=True)
