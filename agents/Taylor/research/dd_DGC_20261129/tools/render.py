import fitz, sys, os
src, out = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(src)):
    if not f.endswith('.pdf'): continue
    d = fitz.open(os.path.join(src, f)); stem = f[:-4]
    od = os.path.join(out, stem); os.makedirs(od, exist_ok=True)
    for i, p in enumerate(d):
        pix = p.get_pixmap(dpi=110); pix.save(os.path.join(od, f'p{i+1:02d}.png'))
    print(len(d), f)
