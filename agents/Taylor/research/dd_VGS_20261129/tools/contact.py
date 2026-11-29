import sys; sys.path.insert(0,'/tmp/pdflib')
import pymupdf as fitz, os
f=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3]); cols=int(sys.argv[4]) if len(sys.argv)>4 else 5
src=fitz.open(f); W,H=595,842; rows=(b-a+cols)//cols
out=fitz.open(); pg=out.new_page(width=W*cols/2, height=H*rows/2)
for i,p in enumerate(range(a,b+1)):
    r,c=divmod(i,cols); rect=fitz.Rect(c*W/2, r*H/2, (c+1)*W/2, (r+1)*H/2)
    pg.show_pdf_page(rect, src, p-1); pg.insert_text((c*W/2+5, r*H/2+15), str(p), fontsize=14, color=(1,0,0))
os.makedirs('pages/contact',exist_ok=True); fn=f'pages/contact/{os.path.basename(f)[:20]}_{a}_{b}.png'
pg.get_pixmap(matrix=fitz.Matrix(1.0,1.0)).save(fn); print(fn)
