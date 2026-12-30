# agrandit de 0,4 % pour que les fonds touchent les bords, format A4 exact
import sys
from pypdf import PdfWriter, Transformation
from pypdf.generic import RectangleObject
f = sys.argv[1]; w = PdfWriter(clone_from=f); W, H, k = 595.276, 841.89, 1.004
for p in w.pages:
    a, b = float(p.mediabox.width), float(p.mediabox.height)
    p.add_transformation(Transformation().translate(-a/2, -b/2).scale(k).translate(W/2, H/2))
    for n in ("mediabox", "cropbox", "trimbox", "bleedbox", "artbox"): setattr(p, n, RectangleObject([0, 0, W, H]))
w.compress_identical_objects(); w.write(f)
