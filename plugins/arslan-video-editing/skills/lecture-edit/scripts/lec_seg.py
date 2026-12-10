"""Person masks for the camera (u2netp), one every STEP frames; the compositor blends between them."""
import os, sys, json, time, av, numpy as np, onnxruntime as ort
from PIL import Image
from lec_config import *
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 10
so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count()
sess = ort.InferenceSession(U2NETP, so, providers=["CPUExecutionProvider"])
name = sess.get_inputs()[0].name
MEAN, STD = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)
c = av.open(os.path.join(L, "cam_edit2.mov")); v = c.streams.video[0]; v.thread_type = "AUTO"
masks = []; t0 = time.time()
for i, f in enumerate(c.decode(video=0)):
    if i % STEP: continue
    im = f.to_image().convert("RGB")
    x = (np.asarray(im.resize((320, 320), Image.BILINEAR), np.float32) / 255 - MEAN) / STD
    o = sess.run(None, {name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    o = np.clip((o - o.min()) / (o.max() - o.min() + 1e-6) * 1.15, 0, 1)
    masks.append(np.asarray(Image.fromarray((o * 255).astype(np.uint8)).resize((185, 247), Image.BILINEAR)))
    if len(masks) % 200 == 0: print(len(masks), "masks", round((time.time() - t0) / len(masks), 2), "s/mask", flush=True)
np.save(os.path.join(L, "masks.npy"), np.stack(masks)); json.dump({"step": STEP}, open(os.path.join(L, "masks.json"), "w"))
print("masks done", len(masks))
