import os, sys
try:
    import fitz
except ImportError:
    sys.exit('NEED_INSTALL')
pdf = r'e:/MovedFromC/workbuddyE/数理斩/方程运算表1-102.pdf'
out = r'e:/MovedFromC/workbuddyE/数理斩/pdf_pages'
os.makedirs(out, exist_ok=True)
doc = fitz.open(pdf)
for i in range(doc.page_count):
    pix = doc[i].get_pixmap(matrix=fitz.Matrix(3, 3))
    pix.save(os.path.join(out, 'p%03d.png' % (i + 1)))
print('done', doc.page_count)
