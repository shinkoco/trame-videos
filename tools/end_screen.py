"""Écran de fin dynamique : image 8 de l'histoire assombrie + couleur d'accent. make(slug_dir, accent_hex) -> PIL RGBA 1080x1920"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
W,H,M=1080,1920,80
def make(img_path, accent, parts=False):
    f=lambda s:ImageFont.truetype(str(ROOT/"assets/fonts/InterDisplay-SemiBold.otf"),s)
    acc=tuple(int(accent.lstrip("#")[i:i+2],16) for i in (0,2,4))
    im=Image.open(img_path).convert("RGB"); s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x0=(im.width-W)//2; y0=(im.height-H)//2; im=im.crop((x0,y0,x0+W,y0+H))
    g=np.linspace(0.45,0.93,H)[:,None,None]; A=Image.fromarray((np.asarray(im).astype(float)*(1-g)).astype("uint8")).convert("RGBA")
    BG=A; A=Image.new("RGBA",(W,H),(0,0,0,0)) if parts else A
    d=ImageDraw.Draw(A)
    # le logo est ajouté par build_video (même position/taille que dans la vidéo)
    d.text((M,1060),"Tu veux",font=f(112),fill="white"); d.text((M,1180),"la suite ?",font=f(112),fill="white")
    x,y,w,h=M,1360,470,116; d.rounded_rectangle([x,y,x+w,y+h],radius=h//2,fill=acc)
    d.text((x+48,y+h//2),"S’abonner",font=f(44),fill="white",anchor="lm")
    ax=x+w-100; ay=y+h//2; 
    for p in [(ax,ay,ax+58,ay),(ax+34,ay-22,ax+60,ay),(ax+34,ay+22,ax+60,ay)]: d.line(p,fill="white",width=6)
    d.text((M,1560),"Des histoires bien réelles.",font=f(42),fill=(235,235,235))
    return (BG,A) if parts else A
if __name__=="__main__":
    import sys; make(sys.argv[1],sys.argv[2]).convert("RGB").save(sys.argv[3])
