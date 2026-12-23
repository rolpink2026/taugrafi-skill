"""e1.jpg (tanpa benda) + e2.jpg (dengan benda, tapak=0) -> topeng0.png. Batas bawah 1230 = garis pita/label pada bidikan ini."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_opening, label
a = np.asarray(Image.open('e1.jpg').convert('RGB'), float); b = np.asarray(Image.open('e2.jpg').convert('RGB'), float)
m = np.abs(a - b).max(-1) > 26; m[1230:] = False; m = binary_opening(binary_closing(m, iterations=3), iterations=2)
L, n = label(m); s = np.bincount(L.ravel()); s[0] = 0; m = np.isin(L, np.argsort(s)[-2:]) if n > 1 else m
Image.fromarray((m * 255).astype(np.uint8)).save('topeng0.png')
