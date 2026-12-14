import sys
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
ambs=[("trabalho","Trabalho"),("lazer","Lazer"),("casa","Casa"),("comer","Comer")]
ests=[("padrao","Padrão"),("primavera","Primavera"),("verao","Verão"),("outono","Outono"),("inverno","Inverno"),("festas","Festas (noite)")]
S=480; HDR=64; LAB=140; G=6
W=LAB+len(ests)*(S+G); H=HDR+len(ambs)*(S+G)
im=Image.new("RGB",(W,H),(16,16,24)); d=ImageDraw.Draw(im)
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
for j,(k,n) in enumerate(ests):
    d.text((LAB+j*(S+G)+S//2,HDR//2),n,font=fb,fill=(235,235,255),anchor="mm")
for i,(a,n) in enumerate(ambs):
    d.text((LAB//2,HDR+i*(S+G)+S//2),n,font=fb,fill=(235,235,255),anchor="mm")
    for j,(k,_) in enumerate(ests):
        im.paste(Image.open(f"{src}/folha/{a}_{k}.png"),(LAB+j*(S+G),HDR+i*(S+G)))
im.save(dst)
print(im.size)
