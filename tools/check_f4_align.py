#!/usr/bin/python3
"""Bandingkan garis grid overlay vs garis cetak asli pada lembar F4 yang sudah diluruskan.
Hanya garis menerus panjang yang dihitung (buang teks)."""
import cv2, numpy as np

img = cv2.imread('/tmp/f4_rectified.png', cv2.IMREAD_GRAYSCALE)
H, W = img.shape
G = dict(top=6.31, bottom=4.30, left=8.14, right=8.14, gap=4.17, no=16.36)
rc = [50, 50, 50]

x0 = W * G['left'] / 100
x1 = W * (1 - G['right'] / 100)
y0 = H * G['top'] / 100
y1 = H * (1 - G['bottom'] / 100)
usable = x1 - x0
gapW = usable * G['gap'] / 100
blockW = (usable - 2 * gapW) / 3
noW = blockW * G['no'] / 100
optW = (blockW - noW) / 5
rowH = (y1 - y0) / rc[0]


def longest_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


# ---- horizontal: garis baris harus menerus >= 0.8 * blockW ----
print('=== HORIZONTAL (garis baris) ===')
printed_h = []
xb0, xb1 = int(x0), int(x0 + blockW)          # pakai blok kiri saja
for y in range(int(y0) - 5, int(y1) + 6):
    if y < 0 or y >= H:
        continue
    if longest_run(img[y, xb0:xb1] < 120) >= 0.8 * blockW:
        printed_h.append(float(y))
# gabungkan yang berdekatan
merged = []
for p in printed_h:
    if merged and p - merged[-1][-1] <= 3:
        merged[-1].append(p)
    else:
        merged.append([p])
printed_h = [float(np.mean(m)) for m in merged]
overlay_h = [y0 + r * rowH for r in range(rc[0] + 1)]
dh = [min(abs(x - y) for y in overlay_h) for x in printed_h]
print(f'cetak={len(printed_h)}  overlay={len(overlay_h)}  rowH={rowH:.2f}px')
if dh:
    print(f'deviasi garis cetak->overlay: mean={np.mean(dh):.2f}px max={np.max(dh):.2f}px')
# juga arah sebaliknya supau tidak ada baris overlay yang meleset total
dh2 = [min(abs(x - y) for y in printed_h) for x in overlay_h]
print(f'deviasi overlay->cetak      : mean={np.mean(dh2):.2f}px max={np.max(dh2):.2f}px')

# ---- vertical: hanya tepi blok (menerus >= 0.8 * tinggi tabel) ----
print('\n=== VERTICAL (tepi blok) ===')
printed_v = []
yb0, yb1 = int(y0), int(y1)
for x in range(int(x0) - 5, int(x1) + 6):
    if x < 0 or x >= W:
        continue
    if longest_run(img[yb0:yb1, x] < 120) >= 0.8 * (yb1 - yb0):
        printed_v.append(float(x))
merged = []
for p in printed_v:
    if merged and p - merged[-1][-1] <= 3:
        merged[-1].append(p)
    else:
        merged.append([p])
printed_v = [float(np.mean(m)) for m in merged]
overlay_v = []
for b in range(3):
    bx = x0 + b * (blockW + gapW)
    overlay_v += [bx, bx + blockW]
dv = [min(abs(x - y) for y in overlay_v) for x in printed_v]
dv2 = [min(abs(x - y) for y in printed_v) for x in overlay_v]
print(f'cetak={len(printed_v)}  overlay={len(overlay_v)}')
if dv:
    print(f'deviasi cetak->overlay: mean={np.mean(dv):.2f}px max={np.max(dv):.2f}px')
if dv2:
    print(f'deviasi overlay->cetak: mean={np.mean(dv2):.2f}px max={np.max(dv2):.2f}px')

print(f'\nsel overlay optW={optW:.2f} rowH={rowH:.2f} aspect={optW/rowH:.3f}')
print(f'sel cetak   9.2mm x 5.9mm aspect={9.2/5.9:.3f}')
