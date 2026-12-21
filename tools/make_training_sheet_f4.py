#!/usr/bin/env python3
"""Buat lembar latih grid penuh F4: 3 blok x 50 baris x 5 opsi = 750 sel."""
import os
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas

OUT = '/home/trfth/sekolah&OSIS/dokumen/ujian/Lembar-Latih-Grid-Penuh-F4-150-baris.pdf'
# F4 Indonesia: 215 x 330 mm
W = 215 * 72 / 25.4
H = 330 * 72 / 25.4
MARGIN_X = (W - (3 * 55 + 2 * 7.5) * 72 / 25.4) / 2
TOP = 48.0
BLOCK_W = 55 * 72 / 25.4
GAP = 7.5 * 72 / 25.4
NO_W = 9 * 72 / 25.4
OPT_W = (55 - 9) * 72 / 25.4 / 5
ROWS = 50
PITCH = 5.9 * 72 / 25.4
HEADER_H = 11.0

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle('Lembar Latih Grid Penuh F4 150 baris')
c.setAuthor('Hermes Agent')

c.setFont('Helvetica-Bold', 9)
c.drawCentredString(W / 2, H - 20, 'LEMBAR LATIH CORETAN - GRID PENUH F4 - 150 BARIS / 750 SEL')
c.setFont('Helvetica', 7)
c.drawCentredString(W / 2, H - 31, 'Coret / bulati / garis Huruf A-E sesuai kebutuhan. Foto, lalu pilih label: dicoret atau kosong.')

for b in range(3):
    x0 = MARGIN_X + b * (BLOCK_W + GAP)
    y_top = H - TOP
    y_bottom = y_top - HEADER_H - ROWS * PITCH
    c.setLineWidth(0.9)
    c.rect(x0, y_bottom, BLOCK_W, y_top - y_bottom)
    c.setFillColorRGB(0.86, 0.87, 0.89)
    c.rect(x0, y_top - HEADER_H, BLOCK_W, HEADER_H, fill=1, stroke=0)
    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont('Helvetica-Bold', 7)
    c.drawCentredString(x0 + NO_W / 2, y_top - HEADER_H + 3.2, 'No')
    for o in range(5):
        cx = x0 + NO_W + (o + 0.5) * OPT_W
        c.drawCentredString(cx, y_top - HEADER_H + 3.2, 'ABCDE'[o])
    for r in range(ROWS):
        q = b * ROWS + r + 1
        cy = y_top - HEADER_H - (r + 0.5) * PITCH
        c.setFillColorRGB(0.35, 0.35, 0.35)
        c.setFont('Helvetica', 5.0)
        c.drawRightString(x0 + NO_W - 4, cy - 1.5, str(q))
        c.setFillColorRGB(0.05, 0.05, 0.05)
        c.setFont('Times-Roman', 8.4)
        for o in range(5):
            cx = x0 + NO_W + (o + 0.5) * OPT_W
            c.drawCentredString(cx, cy - 2.9, 'ABCDE'[o])

c.showPage()
c.save()
print(OUT, os.path.getsize(OUT))
