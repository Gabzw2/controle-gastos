import sys
from PIL import Image
src,dst,pref=sys.argv[1],sys.argv[2],sys.argv[3:]
rows=[]
for p in pref:
    fs=[Image.open(f"{src}/tiras/{p}_{k:02d}.png") for k in range(6)]
    rows.append(fs)
S=fs[0].width
im=Image.new("RGB",(6*S+5*4,len(rows)*S+(len(rows)-1)*4),(16,16,24))
for r,fs in enumerate(rows):
    for k,f in enumerate(fs): im.paste(f,(k*(S+4),r*(S+4)))
im.save(dst);print(im.size)
