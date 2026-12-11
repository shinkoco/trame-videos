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
def layer(style,big,small,t,mont,accent,navy,cream,dur=0.9,trend='up'):
    if style in 'DEF': return _extra(style,big,small,t,mont,accent,navy,cream,dur,trend)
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

import math
def _spark(trend,n=24):
    pts=[]
    for i in range(n):
        x=i/(n-1); w=0.07*math.sin(i*1.9)+0.04*math.sin(i*4.3)
        y=(0.12+0.78*x**1.4+w) if trend=="up" else (0.88-0.78*x**1.4+w)
        pts.append((x,min(max(y,0.03),0.97)))
    return pts
def _extra(style,big,small,t,mont,accent,navy,cream,dur,trend):
    fb=mont(150,800); fs=mont(34,700)
    wb=fb.getlength(big); ws=fs.getlength(small)+len(small)*2
    w=int(max(wb,ws)+64); extra={"D":120,"E":0,"F":0}[style]
    if style=="E": w+=170
    h=150+36+34+40+extra
    img=Image.new("RGBA",(w,h),accent+(255,)); d=ImageDraw.Draw(img)
    txt=_text(big,t,dur) if style!="F" else big
    d.text((32,18),txt,font=fb,fill=cream)
    x=32
    for ch in small:
        d.text((x,150+36+40-34+0-6+0 if False else h-extra-34-30),ch,font=fs,fill=navy); x+=fs.getlength(ch)+2
    if style=="D":
        p=_ease(t/1.3); pts=_spark(trend); top=h-extra+4; hh=extra-26; ww=w-64
        n=len(pts); upto=p*(n-1); xy=[]
        for i,(px,py) in enumerate(pts):
            if i<=upto: xy.append((32+px*ww,top+(1-py)*hh))
            elif i-1<upto:
                f=upto-(i-1); qx,qy=pts[i-1]; xy.append((32+(qx+(px-qx)*f)*ww,top+(1-(qy+(py-qy)*f))*hh))
        if len(xy)>1: d.line(xy,fill=cream,width=7,joint="curve")
        if xy: ex,ey=xy[-1]; d.ellipse((ex-11,ey-11,ex+11,ey+11),fill=navy)
    if style=="E":
        cx,cy,r=w-32-70,h//2,62; p=_ease(t/1.2)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=navy+(110,),width=14)
        d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*p,fill=cream,width=14)
    if style=="F":
        a=_ease(t/0.28); sc=1.0+0.28*(1-_ease(t/0.35))
        if sc>1.001:
            big_=img.resize((int(w*sc),int(h*sc)),Image.LANCZOS); can=Image.new("RGBA",(w,h),(0,0,0,0))
            can.alpha_composite(big_.crop(((big_.width-w)//2,(big_.height-h)//2,(big_.width-w)//2+w,(big_.height-h)//2+h)))
            img=can
        flash=max(0,1-t/0.25)
        if flash>0:
            wh=Image.new("RGBA",(w,h),(255,255,255,int(90*flash))); img=Image.alpha_composite(img,wh)
    return img
