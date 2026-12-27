"""Fits the glasses to the nose.
1. The right lens (as you look at it) cut across the side of the nose. Its inner edge moves out to match the left one.
2. The frame hovered in front of the face and slid sideways when the head turned. It now sits back against the nose.
Only glasses dots move; the soft shadow under the reshaped edge moves with it.
Already applied to portrait.bin. Run: python3 glasses.py old.bin new.bin front.npz (needs numpy, scipy)"""
import sys, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
N, GLASSES, ARMS, EYE = 109327, 3127, 2200, 4.  # the glasses are the last dots: rims first, then the two arms
b = open(sys.argv[1], 'rb').read()
p = np.frombuffer(b, '<i2', N * 3).reshape(-1, 3) / 8000
normals = b[N * 6:N * 9]
tone = np.frombuffer(b, np.uint8, N, N * 9).astype(float)
label = np.frombuffer(b, np.uint8, N, N * 10).copy(); label[N - GLASSES:] = 3  # 3 = glasses, drawn over the skin
face, rim, arm = p[:N - GLASSES], p[N - GLASSES:N - ARMS], p[N - ARMS:]
flat = lambda q: q[:, :2] / (EYE - q[:, 2:3])             # where a dot lands on screen
def back(q, z): return np.c_[q[:, :2] * ((EYE - z) / (EYE - q[:, 2]))[:, None], z]
front = face[face[:, 2] > .1]; tree = cKDTree(flat(front))
def skin(q):                                               # depth of the face behind each dot
    return np.array([front[i, 2].max() if len(i) else -1 for i in tree.query_ball_point(flat(q), .006)])
drop = np.median(rim[np.abs(rim[:, 0]) < .03, 2]) - (np.median(skin(rim[np.abs(rim[:, 0]) < .03])) + .016)
stiff = rim[:, 2] - drop                                   # one rigid piece: every dot moves back by the same amount
print('moved back', round(float(drop), 3), '| deepest skin overlap', round(float((skin(rim) - stiff).max()), 3), '(the page draws glasses up to .12 in front)')
rim = back(rim, stiff)
ear, hinge = arm[:, 2].min(), arm[:, 2].max()
arm = back(arm, arm[:, 2] - drop * np.clip((arm[:, 2] - ear) / (hinge - ear), 0, 1))
# u is the distance right of the nose's center line, in photo pixels (.003 each)
SHIFT, KNOTS = 8.5, [0, 11, 45, 112]
move = lambda u: np.interp(u, KNOTS, [0, SHIFT, SHIFT, 0], 0, 0)
unit = .003 * (EYE - rim[:, 2]) / (EYE - .55)
rim[:, 0] += move(rim[:, 0] / unit) * unit
# the bridge got a little longer, so 70 spare arm dots fill it in evenly
rng = np.random.default_rng(5); bar = rim[np.abs(rim[:, 0]) < .055]; fill = rng.permutation(ARMS)[:70]
arm[fill] = np.c_[np.linspace(-.05, .055, 70), np.median(bar[:, 1]) + rng.uniform(-.006, .006, 70), np.full(70, np.median(bar[:, 2]))]
tone[N - ARMS + fill] = np.median(tone[N - GLASSES:N - ARMS])
# the shadow follows the same edge
frame = np.load(sys.argv[3])['frame'].astype(float); H, W = frame.shape
Y, X = np.mgrid[0:H, 0:W]
grid = np.arange(0, W - 640.); there = grid + move(grid)
src = X.astype(float); src[:, 640:] = 640 + np.interp(grid, there, grid)
moved = nd.map_coordinates(frame, [Y, src], order=1)
fx = np.clip((face[:, 0] / .003 + 640).astype(int), 0, W - 1); fy = np.clip(((1.1 - face[:, 1]) / .003 + 112).astype(int), 0, H - 1)
shade = lambda f: (nd.gaussian_filter(np.roll(f, 11, 0), 5) * (1 - f))[fy, fx]
tone[:N - GLASSES] += (face[:, 2] > .1) * 24 * (shade(frame) - shade(moved))
out = np.r_[face, rim, arm]
open(sys.argv[2], 'wb').write(np.round(out * 8000).astype('<i2').tobytes() + normals + np.clip(np.round(tone), 0, 255).astype(np.uint8).tobytes() + label.tobytes())
u = rim[:, 0] / unit; yy = rim[:, 1] / unit * .003
for lo in (.30, .26, .22, .18):
    m = np.abs(yy - lo) < .012; a = u[m]
    print('height', lo, '| left gap', round(-a[(a < 0) & (a > -70)].max(), 1), '| right gap', round(a[(a > 0) & (a < 70)].min(), 1))
