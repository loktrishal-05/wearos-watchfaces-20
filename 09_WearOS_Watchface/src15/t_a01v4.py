import sys; sys.argv=['x']
import a01_avatar_vrm as A
from PIL import Image
ims=[A.idle(0), A.idle(14), A.idle(20), A.reaction("a",5), A.reaction("b",5), A.reaction("c",5)]
W=Image.new("RGB",(450*3,900))
for i,im in enumerate(ims): W.paste(im,((i%3)*450,(i//3)*450))
W.save("vrm_render/t_a01v4.png"); A.AV.close()
