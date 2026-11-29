import fitz, sys
d = fitz.open(sys.argv[1])
for p in sys.argv[3:]:
    d[int(p)-1].get_pixmap(dpi=150).save(f"{sys.argv[2]}_p{int(p):02d}.png")
