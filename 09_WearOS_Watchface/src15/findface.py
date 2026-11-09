import glob, os, cv2, numpy as np, mediapipe as mp
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=3, min_detection_confidence=.5)
for p in sorted(glob.glob(os.path.expanduser("~/Pictures/Camera Roll/*.jpg"))):
    im = cv2.imread(p); r = fm.process(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); H, W = im.shape[:2]; n = os.path.basename(p)
    if not r.multi_face_landmarks: print(n, "no face"); continue
    out = []
    for lm in r.multi_face_landmarks:
        xs = np.array([l.x for l in lm.landmark]) * W; ys = np.array([l.y for l in lm.landmark]) * H; out.append((int(xs.max() - xs.min()), int(ys.max() - ys.min())))
    print(n, W, H, out, round(cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var(), 1))
