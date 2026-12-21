#!/usr/bin/env python3
"""Buat lembar latih grid penuh A4: 3 blok x 40 baris x 5 opsi = 600 sel."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = '/home/trfth/sekolah&OSIS/dokumen/ujian/Lembar-Latih-Grid-Penuh-120-baris.pdf'
W, H = A4
MARGIN_X = 42.5
TOP = 54.0
BLOCK_W = 55 * 72 / 25.4
GAP = 7.5 * 72 / 25.4
NO_W = 9 * 72 / 25.4
OPT_W = (55 - 9) * 72 / 25.4 / 5
ROWS = 40
PITCH = 6.3 * 72 / 25.4
HEADER_H = 11.0

c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle('Lembar Latih Grid Penuh 120 baris')
c.setAuthor('Hermes Agent')

c.setFont('Helvetica-Bold', 9)
c.drawCentredString(W / 2, H - 24, 'LEMBAR LATIH CORETAN - GRID PENUH 120 BARIS / 600 SEL')
c.setFont('Helvetica', 7)
c.drawCentredString(W / 2, H - 36, 'Coret / bulati / garis Huruf A-E sesuai kebutuhan. Foto, lalu pilih label: dicoret atau kosong.')

for b in range(3):
    x0 = MARGIN_X + b * (BLOCK_W + GAP)
    y_top = H - TOP
    y_bottom = y_top - HEADER_H - ROWS * PITCH
    # border luar
    c.setLineWidth(0.9)
    c.rect(x0, y_bottom, BLOCK_W, y_top - y_bottom)
    # header band
    c.setFillColorRGB(0.86, 0.87, 0.89)
    c.rect(x0, y_top - HEADER_H, BLOCK_W, HEADER_H, fill=1, stroke=0)
    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont('Helvetica-Bold', 7)
    c.drawCentredString(x0 + NO_W / 2, y_top - HEADER_H + 3.2, 'No')
    for o in range(5):
        cx = x0 + NO_W + (o + 0.5) * OPT_W
        c.drawCentredString(cx, y_top - HEADER_H + 3.2, 'ABCDE'[o])
    # baris
    c.setFont('Times-Roman', 9.2)
    for r in range(ROWS):
        q = b * ROWS + r + 1
        cy = y_top - HEADER_H - (r + 0.5) * PITCH
        c.setFillColorRGB(0.35, 0.35, 0.35)
        c.setFont('Helvetica', 5.6)
        c.drawRightString(x0 + NO_W - 5, cy - 1.8, str(q))
        c.setFillColorRGB(0.05, 0.05, 0.05)
        c.setFont('Times-Roman', 9.2)
        for o in range(5):
            cx = x0 + NO_W + (o + 0.5) * OPT_W
            c.drawCentredString(cx, cy - 3.2, 'ABCDE'[o])

c.showPage()
c.save()
print(OUT, os.path.getsize(OUT))
