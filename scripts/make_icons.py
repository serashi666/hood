"""Делает все иконки Android из одного файла icon.png (512x512).
Запуск: python scripts/make_icons.py android/app/src/main/res
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

res = sys.argv[1] if len(sys.argv) > 1 else 'android/app/src/main/res'
src = Image.open(os.path.join(os.path.dirname(__file__), '..', 'icon.png')).convert('RGB')
S = src.width
a = np.array(src).astype(float)
bg_col = a[:, 2, :]                                   # цвет градиента по строкам
bg = np.repeat(bg_col[:, None, :], S, axis=1)
alpha = np.clip((a[:, :, 1] - bg[:, :, 1]) / (255 - bg[:, :, 1]), 0, 1)
fg = np.zeros((S, S, 4), np.uint8); fg[:, :, :3] = 255
fg[:, :, 3] = (alpha * 255).round().astype(np.uint8)
FG = Image.fromarray(fg, 'RGBA')

def background(size):
    out = np.zeros((size, size, 3), np.uint8)
    v0 = size * (1 - 2 / 3) / 2; v1 = size - v0
    for y in range(size):
        t = min(max((y - v0) / (v1 - v0), 0), 1)
        i = t * (S - 1); lo = int(i); hi = min(lo + 1, S - 1); f = i - lo
        out[y, :, :] = (bg_col[lo] * (1 - f) + bg_col[hi] * f).round()
    return Image.fromarray(out, 'RGB')

def foreground(size):
    g = size * 2 // 3
    c = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    c.paste(FG.resize((g, g), Image.LANCZOS), ((size - g) // 2, (size - g) // 2))
    return c

def rounded(img, r):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    o = img.convert('RGBA'); o.putalpha(m); return o

def circle(img):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, img.width - 1, img.height - 1), fill=255)
    o = img.convert('RGBA'); o.putalpha(m); return o

# убираем иконки шаблона (png/webp/xml), чтобы не было дублей ресурсов
for root, _, files in os.walk(res):
    if 'mipmap' in os.path.basename(root):
        for f in files:
            if f.startswith('ic_launcher'):
                os.remove(os.path.join(root, f))
for p in ('drawable-v24/ic_launcher_foreground.xml', 'drawable/ic_launcher_background.xml'):
    fp = os.path.join(res, p)
    if os.path.exists(fp): os.remove(fp)

dens = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
for d, (leg, ad) in dens.items():
    p = os.path.join(res, 'mipmap-' + d); os.makedirs(p, exist_ok=True)
    big = src.resize((leg * 4, leg * 4), Image.LANCZOS)
    rounded(big, int(leg * 4 * 0.2)).resize((leg, leg), Image.LANCZOS).save(os.path.join(p, 'ic_launcher.png'))
    circle(big).resize((leg, leg), Image.LANCZOS).save(os.path.join(p, 'ic_launcher_round.png'))
    foreground(ad).save(os.path.join(p, 'ic_launcher_foreground.png'))
    background(ad).save(os.path.join(p, 'ic_launcher_background.png'))

p = os.path.join(res, 'mipmap-anydpi-v26'); os.makedirs(p, exist_ok=True)
xml = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
'''
for n in ('ic_launcher.xml', 'ic_launcher_round.xml'):
    open(os.path.join(p, n), 'w').write(xml)
print('Иконки готовы:', res)
