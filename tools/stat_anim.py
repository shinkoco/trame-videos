"""Blocs de chiffres animés pour TRAME. layer(style,big,small,t,mont,accent,navy,cream) -> RGBA
t = secondes depuis l'apparition du bloc. Styles : A compteur, B compteur + barre, C odomètre sur marine."""
import re
from PIL import Image, ImageDraw
NUM=re.compile(r"\d[\d ]*")
def _ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def _split(big):
    m=NUM.search(big)
    if not m: return big,None,""
    s=m.group(0).rstrip(); return big[:m.start()],s,big[m.start()+len(s):]
def _fmt(v,ref):
    s=f"{int(round(v)):,}".replace(","," ") if " " in ref else str(int(round(v)))
    return s
def _text(big,t,dur):
    pre,num,suf=_split(big)
    if num is None: return big
    final=int(num.replace(" ",""))
    start=final-25 if (1900<=final<=2100 and not suf.strip() and not pre.strip()) else 0
    v=start+(final-start)*_ease(t/dur)
    return pre+_fmt(v,num)+suf
def layer(style,big,small,t,mont,accent,navy,cream,dur=0.9):
    fb=mont(150,800); fs=mont(34,700)
    wb=fb.getlength(big); ws=fs.getlength(small)+len(small)*2
    w=int(max(wb,ws)+64); extra=30 if style=="B" else 0
    h=150+36+34+40+extra
    bg=navy if style=="C" else accent
    img=Image.new("RGBA",(w,h),bg+(255 if style!="C" else 235,)); d=ImageDraw.Draw(img)
    txt=_text(big,t,dur) if style!="C" else big
    lab=cream if style=="C" else navy
    if style=="C":
        d.rectangle((0,0,12,h),fill=accent)
        pre,num,suf=_split(big); x=40
        # chaque caractère glisse du bas, décalé
        for i,ch in enumerate(big):
            tt=_ease((t-0.04*i)/0.45); off=int((1-tt)*70)
            if tt<=0: x+=fb.getlength(ch); continue
            lay=Image.new("RGBA",(int(fb.getlength(ch))+8,170),(0,0,0,0)); ImageDraw.Draw(lay).text((0,0),ch,font=fb,fill=cream)
            lay.putalpha(lay.getchannel("A").point(lambda v:int(v*tt)))
            img.alpha_composite(lay,(int(x),18+off)); x+=fb.getlength(ch)
        lab=accent
    else:
        d.text((32,18),txt,font=fb,fill=cream)
    x=(40 if style=="C" else 32)
    for ch in small:
        d.text((x,150+36-30+0),ch,font=fs,fill=lab) if False else d.text((x,h-extra-34-30),ch,font=fs,fill=lab); x+=fs.getlength(ch)+2
    if style=="B":
        p=_ease(t/1.2); bw=w-64
        d.rectangle((32,h-26,32+bw,h-16),fill=navy+(90,)); d.rectangle((32,h-26,32+int(bw*p),h-16),fill=cream)
    return img
