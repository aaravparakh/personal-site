"""Labels each portrait dot below the jaw as skin, shirt or jacket, read from the headshot.
Positions never change. Writes portrait.bin (positions, normals, tones, labels), which build.py embeds.
Run only if the headshot or dots change: python3 collar.py headshot.png dots.bin (needs numpy, pillow, scipy)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255
H, W = im.shape[:2]
raw = open(sys.argv[2], 'rb').read(); n = len(raw) // 10
pos = np.frombuffer(raw, '<i2', n * 3).reshape(-1, 3) / 8000
tone = np.frombuffer(raw, np.uint8, n, n * 9) / 255
soft = nd.gaussian_filter(im, (1, 1, 0)); r, g, b = soft[..., 0], soft[..., 1], soft[..., 2]
grey = .299 * im[..., 0] + .587 * im[..., 1] + .114 * im[..., 2]
Y, X = np.mgrid[0:H, 0:W]
def biggest(m, size=5):
    m = nd.binary_opening(nd.binary_closing(m, iterations=size), iterations=2)
    lab, k = nd.label(m)
    return nd.binary_fill_holes(lab == 1 + np.argmax(nd.sum(m, lab, range(1, k + 1))))
low = Y > 578
shirt = biggest(low & (X > 500) & (X < 785) & (grey > .5) & ((r - b) < .16) & ~((X < 512) & (Y < 640)) & ~((X > 772)))
skin = biggest(low & (X > 505) & (X < 770) & ((r - b) > .10) & ~shirt)
skin = biggest(nd.binary_opening(skin, iterations=7), 1)
label = np.where(shirt, 1, np.where(skin | ~low, 0, 2)).astype(np.uint8)
px = np.clip((pos[:, 0] / .003 + 640).round().astype(int), 0, W - 1)
py = np.clip(((1.1 - pos[:, 1]) / .003 + 112).round().astype(int), 0, H - 1)
mat = label[py, px]
# shirt: near white, with the folds and the collar edge kept from the photo
fold = grey - nd.gaussian_filter(grey, 8)
white = np.clip(.76 + 1.3 * (grey - .87) + 3.2 * fold, .12, 1)
# neck: one even skin tone down to the bottom of the opening
face = grey[330:560, 530:750]; lo, hi = np.percentile(face, [2, 98])
neck = .10 + .55 * np.clip((grey - lo) / (hi - lo), 0, 1)
t = tone.copy()
t[mat == 1] = white[py, px][mat == 1]
fix = (mat == 0) & (py > 612)
t[fix] = neck[py, px][fix]
open('portrait.bin', 'wb').write(raw[:n * 9] + np.round(np.clip(t, .03, 1) * 255).astype(np.uint8).tobytes() + mat.tobytes())
print({k: int((mat == i).sum()) for i, k in enumerate(('skin and head', 'shirt', 'jacket'))}, 'neck dots retoned', int(fix.sum()))
if len(sys.argv) > 3:
    o = (im * 255).astype(np.uint8); o[label == 1] = o[label == 1] // 2 + [0, 100, 127]; o[skin] = o[skin] // 2 + [127, 0, 0]
    Image.fromarray(o.astype(np.uint8)[540:1000, 420:860]).save(sys.argv[3])
