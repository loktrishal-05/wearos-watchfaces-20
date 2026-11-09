from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/realistic"))
(ROOT / "build/shots").mkdir(parents=True, exist_ok=True)
import sys; sys.argv=['x']
import a01_avatar_vrm as A
from PIL import Image
ims=[A.idle(0), A.idle(14), A.idle(20), A.reaction("a",5), A.reaction("b",5), A.reaction("c",5)]
W=Image.new("RGB",(450*3,900))
for i,im in enumerate(ims): W.paste(im,((i%3)*450,(i//3)*450))
W.save(ROOT / "build/shots/t_a01v4.png"); A.AV.close()
