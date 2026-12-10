"""
Builds portrait-data.js for the Living ASCII Portrait from assets/portrait.jpg.

Usage (from the project root or anywhere):
    python3 tools/build_portrait_data.py

Requires: Pillow, numpy, scikit-image (optional - used for local contrast)
All regions (hair / face / eyes / body) are traced by hand in ORIGINAL
image pixel coordinates (1280 x 720). If you swap the photo, re-trace them.
"""
import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

try:
    from skimage import exposure
except Exception:  # skimage is optional
    exposure = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_PATH = os.path.join(ROOT, 'assets', 'portrait.jpg')
OUT_JS = os.path.join(ROOT, 'portrait-data.js')
PREVIEW_DIR = os.path.join(ROOT, 'tools', 'preview')
os.makedirs(PREVIEW_DIR, exist_ok=True)

# ---- Crop window (original pixels). Background scenery is dropped / blacked out.
X0, Y0 = 190, 215
SRC_W, SRC_H = 840, 505

COLS, ROWS = 240, 104
CW, CH = SRC_W / COLS, SRC_H / ROWS

R_HAIR, R_FACE, R_EYE_L, R_EYE_R, R_BINDI, R_HAND, R_BODY = 1, 2, 3, 4, 5, 6, 7

# --------------------------------------------------------------------------
# Hand-traced shapes, ORIGINAL image coordinates (1280 x 720)
# --------------------------------------------------------------------------
# Whole person (hair + face + flower + body). Everything outside is scenery -> black.
SILHOUETTE = [
    (433, 232), (470, 226), (520, 225), (560, 240), (598, 262), (630, 290), (660, 318),
    (676, 350), (690, 385), (715, 430), (735, 470), (752, 520), (754, 570), (760, 586),
    (847, 598), (913, 652), (980, 706), (1008, 720), (205, 720), (222, 688), (250, 640),
    (282, 562), (305, 500), (310, 440), (318, 380), (335, 325), (355, 292), (380, 260), (405, 240),
]

FACE_POLY = [
    (393, 300), (433, 277), (480, 267), (533, 273), (573, 300), (593, 320), (613, 367),
    (620, 420), (613, 480), (595, 520), (592, 570), (588, 592), (500, 594), (486, 578),
    (465, 555), (430, 535), (407, 513), (388, 470), (380, 420), (375, 360), (377, 327),
]

# White frangipani flower behind the ear (moves with the head)
FLOWER_POLY = [
    (610, 300), (655, 296), (668, 320), (662, 345), (655, 368), (655, 390), (656, 412),
    (635, 420), (618, 415), (607, 398), (594, 388), (591, 362), (602, 345), (608, 325),
]

HAND_POLY = []   # no hand in this photo

BODY_POLYS = [
    # maroon turtleneck
    [(473, 590), (588, 590), (592, 565), (650, 565), (713, 582), (708, 720), (490, 720), (468, 650)],
    # white knit sweater (right)
    [(713, 582), (750, 586), (847, 600), (913, 653), (980, 707), (1008, 720), (708, 720)],
]

# Eyes: ellipse (cx, cy, rx, ry) + tilt (radians, +ve = slopes down to the right)
EYE_L = {'cx': 417.5, 'cy': 414.0, 'rx': 25.0, 'ry': 10.5, 'tilt': -0.25}
EYE_R = {'cx': 519.5, 'cy': 380.0, 'rx': 27.0, 'ry': 11.0, 'tilt': -0.35}

FACE_CENTER = (480.0, 420.0)   # camera focus for the close-up zoom (original px)

# --------------------------------------------------------------------------
def point_in_poly(x, y, poly):
    inside, n, j = False, len(poly), len(poly) - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside

def dist_to_poly_edges(x, y, poly):
    best, n = 1e9, len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / l2))
        best = min(best, math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)))
    return best

def eye_local_coords(x, y, eye):
    dx, dy = x - eye['cx'], y - eye['cy']
    ct, st = math.cos(eye['tilt']), math.sin(eye['tilt'])
    u = (dx * ct + dy * st) / eye['rx']
    v = (-dx * st + dy * ct) / eye['ry']
    if abs(u) >= 1.0:
        return None
    max_v = (1.0 - u * u) ** 0.70
    if abs(v) <= max_v:
        return (u, v / (max_v + 1e-6), max_v)
    return None

# --------------------------------------------------------------------------
# Load + local-contrast boost (hair strands & facial features pop in ASCII)
# --------------------------------------------------------------------------
full = Image.open(IMG_PATH).convert('RGB')
crop = full.crop((X0, Y0, X0 + SRC_W, Y0 + SRC_H))
gray = np.array(crop.convert('L'), dtype=float) / 255.0

if exposure is not None:
    clahe = exposure.equalize_adapthist(gray, kernel_size=80, clip_limit=0.018)
    gray_mix = 0.82 * gray + 0.18 * clahe
else:
    gray_mix = gray
img_arr = gray_mix * 255.0
# Difference-of-Gaussians: pulls out lips, nose, brows, lashes and hair strands
_g = Image.fromarray(np.clip(img_arr, 0, 255).astype(np.uint8))
_dog = np.array(_g.filter(ImageFilter.GaussianBlur(1.2)), dtype=float) - np.array(_g.filter(ImageFilter.GaussianBlur(12)), dtype=float)
img_arr = np.clip(img_arr + 1.9 * _dog, 0, 255)
raw_arr = img_arr
sm_arr = np.array(Image.fromarray(img_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)), dtype=float)
orig_gray = gray * 255.0  # un-boosted, used for background rejection

RAMP = " .,:;-~=+*!?#%@08&$"

# --------------------------------------------------------------------------
# Pass 1: region label + raw value for every grid cell
# --------------------------------------------------------------------------
region = np.zeros((ROWS, COLS), dtype=np.uint8)   # 0 = not part of the person
flower = np.zeros((ROWS, COLS), dtype=bool)
rawv = np.zeros((ROWS, COLS))
eyeinfo = {}

for r in range(ROWS):
    y0, y1 = int(r * CH), max(int(r * CH) + 1, int((r + 1) * CH))
    oy = Y0 + (r + 0.5) * CH
    for c in range(COLS):
        x0, x1 = int(c * CW), max(int(c * CW) + 1, int((c + 1) * CW))
        ox = X0 + (c + 0.5) * CW

        if not point_in_poly(ox, oy, SILHOUETTE):
            continue

        blk_s = sm_arr[y0:y1, x0:x1].mean()
        blk_r = raw_arr[y0:y1, x0:x1].mean()
        blk_p = np.percentile(raw_arr[y0:y1, x0:x1], 90)
        rawv[r, c] = 0.50 * blk_s + 0.35 * blk_r + 0.15 * blk_p

        el = eye_local_coords(ox, oy, EYE_L)
        er = eye_local_coords(ox, oy, EYE_R)
        if el is not None:
            region[r, c] = R_EYE_L; eyeinfo[(r, c)] = el
        elif er is not None:
            region[r, c] = R_EYE_R; eyeinfo[(r, c)] = er
        elif point_in_poly(ox, oy, FLOWER_POLY):
            region[r, c] = R_FACE; flower[r, c] = True
        elif point_in_poly(ox, oy, FACE_POLY):
            region[r, c] = R_FACE
        elif any(point_in_poly(ox, oy, p) for p in BODY_POLYS):
            region[r, c] = R_BODY
        else:
            # hair - but reject bright wall / wardrobe slivers that leak inside the outline
            blk = orig_gray[y0:y1, x0:x1]
            if blk.mean() > 118 or (blk > 125).mean() > 0.22:
                continue
            region[r, c] = R_HAIR

# Silhouette mask (for stray-hair "edge" detection)
sil = (region > 0)

# --------------------------------------------------------------------------
# Per-region tone normalisation
# --------------------------------------------------------------------------
def pct(mask, lo, hi):
    vals = rawv[mask]
    if vals.size < 10:
        return 0.0, 255.0
    return float(np.percentile(vals, lo)), float(np.percentile(vals, hi))

face_mask = (region == R_FACE) & ~flower
body_mask = (region == R_BODY)
hair_mask = (region == R_HAIR)
f_lo, f_hi = pct(face_mask, 3, 99.0)
b_lo, b_hi = pct(body_mask, 4, 99.5)
h_lo, h_hi = pct(hair_mask, 2, 99.7)
print('face', round(f_lo, 1), round(f_hi, 1), 'body', round(b_lo, 1), round(b_hi, 1), 'hair', round(h_lo, 1), round(h_hi, 1))

def _norm(v, lo, hi):
    return max(0.0, min(1.0, (v - lo) / (hi - lo + 1e-6)))

def tone(reg, raw_v, is_flower=False):
    if reg == R_HAIR:
        return 255.0 * (_norm(raw_v, h_lo, h_hi) ** 0.78) * 0.95, 12.0
    if reg in (R_EYE_L, R_EYE_R):
        return 255.0 * (_norm(raw_v, f_lo * 0.6, f_hi) ** 1.25), -1.0
    if reg == R_BODY:
        return 255.0 * (_norm(raw_v, b_lo, b_hi) ** 1.3) * 0.9, 13.0
    if is_flower:
        return 255.0 * (_norm(raw_v, f_lo, f_hi * 1.15) ** 1.2), 13.0
    return 255.0 * (_norm(raw_v, f_lo, f_hi) ** 1.3), 13.0

# --------------------------------------------------------------------------
# Pass 2: emit cells + preview
# --------------------------------------------------------------------------
PW = 1500
PH = int(PW * SRC_H / SRC_W)
prev = Image.new('RGB', (PW, PH), (0, 0, 0))
pdraw = ImageDraw.Draw(prev)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', int(PH / ROWS * 1.12))
except Exception:
    font = ImageFont.load_default()
sx_p, sy_p = PW / COLS, PH / ROWS

mask_img = crop.copy()
mdraw = ImageDraw.Draw(mask_img)
MASK_COL = {R_HAIR: (40, 140, 255), R_FACE: (255, 200, 80), R_EYE_L: (80, 255, 110),
            R_EYE_R: (80, 255, 110), R_HAND: (230, 110, 255), R_BODY: (180, 180, 180)}

cells = []
counts = {k: 0 for k in range(1, 8)}
face_poly_edges = FACE_POLY

for r in range(ROWS):
    oy = Y0 + (r + 0.5) * CH
    for c in range(COLS):
        reg = int(region[r, c])
        if reg == 0:
            continue
        ox = X0 + (c + 0.5) * CW
        v, thr = tone(reg, rawv[r, c], bool(flower[r, c]))
        if v < thr:
            continue

        hw = hs = hz = 0
        edge = 0
        if reg == R_HAIR:
            d_face = dist_to_poly_edges(ox, oy, face_poly_edges)
            w_dist = min(1.0, d_face / 60.0)
            w_vert = min(1.0, max(0.0, (oy - 230.0) / 480.0))
            hwf = max(0.06, min(1.0, 0.25 * w_dist + 0.75 * (w_dist ** 0.65) * (0.34 + 0.66 * w_vert)))
            if oy > 600:
                hwf = min(1.0, hwf * 1.2)
            hw = hwf

            # zones: 0 crown, 1 left strands, 2 right cascade, 3 left-lower, 4 right-lower
            if oy < 300 and 380 < ox < 620:
                hz = 0
                hs = int((ox - 380) / 30) % 8
            elif ox < 460:
                hz = 3 if oy > 580 else 1
                hs = int(((ox + math.sin(oy * 0.02) * 16.0) - 200) / 24.0) % 10
            else:
                hz = 4 if oy > 580 else 2
                hs = (10 + int(((ox - 460) + math.sin(oy * 0.022 + 1.2) * 14.0) / 22.0)) % 16

            # outer-edge flag: two cells further out is outside the silhouette
            outward = 2 if ox > FACE_CENTER[0] else -2
            oc = c + outward
            edge = 1 if (oc < 0 or oc >= COLS or not sil[r, oc]) and oy > 260 else 0

        idx = 0 if v < 10 else min(len(RAMP) - 1, max(1, int((v / 255.0) ** 0.90 * (len(RAMP) - 1))))
        lum = int(min(255, 0 if v < 10 else (50 + v * 0.82)))

        if reg in (R_EYE_L, R_EYE_R):
            u, vv, mv = eyeinfo[(r, c)]
            a, b = int(round(u * 100)), int(round(vv * 100))
        else:
            a, b = edge, 0

        cells.append([c, r, idx, lum, reg, int(round(hw * 100)), hs, hz, a, b])
        counts[reg] += 1

        if idx > 0:
            pdraw.text((c * sx_p, r * sy_p), RAMP[idx], fill=(lum, lum, lum), font=font)
        mdraw.rectangle([int(c * CW), int(r * CH), int(c * CW) + 3, int(r * CH) + 4], fill=MASK_COL[reg])

prev.save(os.path.join(PREVIEW_DIR, 'ascii_preview.png'))
mask_img.save(os.path.join(PREVIEW_DIR, 'mask_preview.png'))

payload = {
    'cols': COLS, 'rows': ROWS, 'srcW': SRC_W, 'srcH': SRC_H, 'ramp': RAMP,
    'faceCenter': [(FACE_CENTER[0] - X0) / SRC_W, (FACE_CENTER[1] - Y0) / SRC_H],
    'eyes': {
        'left':  {'cx': (EYE_L['cx'] - X0) / SRC_W, 'cy': (EYE_L['cy'] - Y0) / SRC_H,
                  'rx': EYE_L['rx'] / SRC_W, 'ry': EYE_L['ry'] / SRC_H},
        'right': {'cx': (EYE_R['cx'] - X0) / SRC_W, 'cy': (EYE_R['cy'] - Y0) / SRC_H,
                  'rx': EYE_R['rx'] / SRC_W, 'ry': EYE_R['ry'] / SRC_H},
    },
    'cells': cells,
}
with open(OUT_JS, 'w') as f:
    f.write('// Auto-generated from assets/portrait.jpg (%dx%d grid)\n' % (COLS, ROWS))
    f.write('window.PORTRAIT_DATA = ')
    json.dump(payload, f, separators=(',', ':'))
    f.write(';\n')

print('cells:', len(cells), 'regions:', counts, 'KB:', round(os.path.getsize(OUT_JS) / 1024, 1))
