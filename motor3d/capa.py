# python3 capa.py base.jpg saida.jpg "TÍTULO" "linha menor" [x y tamanho]
import cairocffi as cf, io, sys
from PIL import Image, ImageEnhance
_,B,O,A,L=sys.argv[:5]; x,y,z=(list(map(float,sys.argv[5:8]))+[70,235,230][len(sys.argv)-5:])[:3]
im=Image.open(B).convert("RGB"); im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.06); b=io.BytesIO(); im.save(b,"PNG"); b.seek(0); s=cf.ImageSurface.create_from_png(b); c=cf.Context(s)
def t(x,y,txt,tam,cor):
    c.select_font_face("Poppins ExtraBold",cf.FONT_SLANT_NORMAL,cf.FONT_WEIGHT_BOLD); c.set_font_size(tam); w=c.text_extents(txt)[2]; m=1920-2*50
    if w>m-x+50: tam*=(m-x+50)/w; c.set_font_size(tam)
    c.move_to(x,y); c.text_path(txt); c.set_line_join(cf.LINE_JOIN_ROUND); c.set_source_rgb(.09,.15,.30); c.set_line_width(tam*.24); c.stroke_preserve(); c.set_source_rgb(*cor); c.fill()
t(x,y,A,z,(1,.82,.30)); t(x+6,y+z*.56,L,z*.45,(1,1,1)); b=io.BytesIO(); s.write_to_png(b); b.seek(0); Image.open(b).convert("RGB").resize((1280,720),Image.LANCZOS).save(O,quality=93)
