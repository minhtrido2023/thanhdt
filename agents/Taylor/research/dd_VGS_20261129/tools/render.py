import sys; sys.path.insert(0,'/tmp/pdflib')
import fitz, os
f=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]; z=float(sys.argv[3]) if len(sys.argv)>3 else 1.6
d=fitz.open(f); out='pages/'+os.path.basename(f)[:-4]; os.makedirs(out,exist_ok=True)
for p in pages:
    pix=d[p-1].get_pixmap(matrix=fitz.Matrix(z,z)); pix.save(f'{out}/p{p:03d}.png'); print(f'{out}/p{p:03d}.png')
