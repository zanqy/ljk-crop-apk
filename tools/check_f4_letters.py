#!/usr/bin/python3
"""Verifikasi huruf A-E cetak jatuh di TENGAH sel overlay (bukan di garis)."""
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

# blok kiri, kolom A (o=0): x dari bx+noW sampai bx+noW+optW
bx = x0
ca0, ca1 = int(bx + noW + 2), int(bx + noW + optW - 2)
band = img[int(y0):int(y1), ca0:ca1]
ink = (band < 140).sum(axis=1)

# baris yang punya tinta tapi BUKAN garis penuh (teks)
rows_with_ink = [i for i, v in enumerate(ink) if v >= 3]
clusters = []
for r in rows_with_ink:
    if clusters and r - clusters[-1][-1] <= 4:
        clusters[-1].append(r)
    else:
        clusters.append([r])
centers = [float(np.mean(c)) + int(y0) for c in clusters]
# buang yang kemungkinan garis tepi (tinta hampir penuh lebar kolom)
full = [i + int(y0) for i, v in enumerate(ink) if v >= 0.9 * (ca1 - ca0)]
centers = [c for c in centers if not any(abs(c - f) <= 3 for f in full)]

overlay_centers = [y0 + (r + 0.5) * rowH for r in range(rc[0])]
dev = [min(abs(c - o) for o in overlay_centers) for c in centers]

print(f'baris teks terdeteksi di kolom A: {len(centers)} (harus ~50)')
print(f'rowH overlay = {rowH:.2f}px, pusat sel overlay = y0+(r+0.5)*rowH')
if dev:
    print(f'deviasi pusat huruf -> pusat sel terdekat: mean={np.mean(dev):.2f}px max={np.max(dev):.2f}px')
    print(f'(dalam satuan baris: mean={np.mean(dev)/rowH:.3f} max={np.max(dev)/rowH:.3f})')
print(f'\nbaris teks pertama={centers[0] if centers else None}  terakhir={centers[-1] if centers else None}')
print(f'sel overlay pertama={overlay_centers[0]:.1f}  terakhir={overlay_centers[-1]:.1f}')
