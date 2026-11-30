#!/usr/bin/env python3
"""Incruste le contour rouge de la boite de masque sur un rendu d'inpainting. Usage: boxed.py rendu.png mask.png out.png"""
import sys, numpy as np
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); m=np.array(Image.open(sys.argv[2]).convert('L'))
ys,xs=np.where(m>128); box=(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
ImageDraw.Draw(im).rectangle(box,outline=(255,0,0),width=3); im.save(sys.argv[3]); print(box)
