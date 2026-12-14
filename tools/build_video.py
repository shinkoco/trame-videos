import json, subprocess, sys, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
SLUG=sys.argv[1]
SC=json.load(open(ROOT/f"histoires/{SLUG}/script.json"))
SCENES=[(x["spoken"],x["display"],x["stats"]) for x in SC["scenes"]]
BUILD=ROOT/f"build/{SLUG}"
W,H,FPS=1080,1920,30
import os
ACCENT="red" if SC.get("recolor_orange_to_red") else "orange"
_h=SC.get("accent","#EE491D").lstrip("#"); ORANGE=tuple(int(_h[i:i+2],16) for i in (0,2,4))
NAVY=(16,28,58); CREAM=(244,232,208)
OUT=str(BUILD/"video.mp4")
def recolor(im):
    if ACCENT=="orange": return im
    hsv=np.array(im.convert("HSV")).astype(np.float32)
    h=hsv[...,0]*360/255; sat=hsv[...,1]/255
    w=np.clip((sat-0.45)/0.2,0,1)*np.clip((28-h)/8,0,1)*(h>=0)
    h2=(h-14*w)%360
    hsv[...,0]=h2*255/360
    hsv[...,1]=np.clip(hsv[...,1]+(255-hsv[...,1])*0.12*w,0,255)
    return Image.fromarray(hsv.astype(np.uint8),"HSV").convert("RGB")
_lg=Image.open(ROOT/"assets/logo_blanc.png").convert("RGBA"); LOGO=_lg.resize((230,int(_lg.height*230/_lg.width)),Image.LANCZOS)
sys.path.insert(0,str(ROOT/"tools")); import end_screen, stat_anim
STAT_STYLE=os.environ.get('STAT_STYLE','auto')
def IMG(k):
    for d in ("images",""):   # sous-dossier images/ OU racine du dossier de l'histoire
      for e in ("png","jpg","jpeg","PNG","JPG","JPEG","webp"):
        p=ROOT/f"histoires/{SLUG}/{d}/{k}.{e}" if d else ROOT/f"histoires/{SLUG}/{k}.{e}"
        if p.exists(): return p
    raise FileNotFoundError(f"image {k} manquante pour {SLUG}")
# Mise en page réduite depuis le centre (zone sûre TikTok/Shorts) : tout ce qui est texte/logo/chiffres est dessiné sur un calque puis réduit de SAFE autour du centre.
SAFE=float(os.environ.get("SAFE_SCALE","0.82"))
def shrink(ov):
    if SAFE>=1: return ov
    w,h=int(W*SAFE),int(H*SAFE); out=Image.new("RGBA",(W,H),(0,0,0,0)); out.paste(ov.resize((w,h),Image.BILINEAR),((W-w)//2,(H-h)//2)); return out
_ebg,_eov=end_screen.make(IMG(len(SC['scenes'])),SC.get("accent","#EE491D"),parts=True); _eov.alpha_composite(LOGO,(80,150))
ENDIMG=_ebg.copy(); ENDIMG.alpha_composite(shrink(_eov))
LOGO_OV=Image.new("RGBA",(W,H),(0,0,0,0)); LOGO_OV.alpha_composite(LOGO,(80,150)); LOGO_OV=shrink(LOGO_OV)
FONT=str(ROOT/"assets/fonts/Montserrat.ttf")
_fc={}
def mont(sz,w=800):
    k=(sz,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,sz)
        try: f.set_variation_by_axes([w])
        except Exception: pass
        _fc[k]=f
    return _fc[k]
T=json.load(open(BUILD/"timing.json")); S=T["starts"]; E=T["ends"]; NARR=T["total"]+0.5; ENDD=5.0; TOTAL=NARR
words=json.load(open(BUILD/"words.json"))
N=len(SCENES)
bounds=S+[TOTAL]   # scene k visible in [bounds[k], bounds[k+1])
bounds[0]=0.0
# ---- word timing: map display words onto whisper timings per scene
disp=[]  # list of (word, t_start, scene)
for k,(sp,ds,_) in enumerate(SCENES):
    dw=ds.split(" ")
    a,b=S[k]-0.05,E[k]+0.25
    ww=[x for x in words if a<=x[1]<=b]
    st=[x[1] for x in ww]; en=ww[-1][2] if ww else E[k]
    n,m=len(dw),len(st)
    for i,w in enumerate(dw):
        if m: t=float(np.interp(i*m/n,list(range(m))+[m],st+[en]))
        else: t=S[k]+(E[k]-S[k])*i/n
        disp.append([w,t,k])
# ---- chunks
chunks=[];cur=[]
for idx,(w,t,k) in enumerate(disp):
    cur.append(idx)
    last=idx==len(disp)-1 or disp[idx+1][2]!=k
    if last or re.search(r"[.,:;!?]$",w) or len(cur)>=4:
        chunks.append(cur);cur=[]
# merge orphan one-word chunks into the previous chunk of the same scene
mer=[]
for c in chunks:
    if mer and len(c)==1 and disp[c[0]][2]==disp[mer[-1][0]][2] and len(mer[-1])<5:
        mer[-1]=mer[-1]+c
    else: mer.append(c)
chunks=mer
chunk_t=[]
for ci,c in enumerate(chunks):
    t0=disp[c[0]][1]
    t1=disp[chunks[ci+1][0]][1] if ci+1<len(chunks) else TOTAL
    k=disp[c[0]][2]; t1=min(t1,E[k]+0.35)
    chunk_t.append((t0,max(t1,t0+0.4)))
cap_cache={}
def caption_layer(ci,active):
    key=(ci,active)
    if key in cap_cache: return cap_cache[key]
    c=chunks[ci]; f=mont(80,800); maxw=900
    toks=[disp[i][0] for i in c]
    # wrap
    lines=[[]];wd=0
    for j,t in enumerate(toks):
        tw=f.getlength(t+" ")
        if wd+tw>maxw and lines[-1]: lines.append([]);wd=0
        lines[-1].append(j);wd+=tw
    lh=108; pad=14
    img=Image.new("RGBA",(W,lh*len(lines)+2*pad),(0,0,0,0)); d=ImageDraw.Draw(img)
    y=pad
    for ln in lines:
        x=80
        for j in ln:
            t=toks[j]; col=ORANGE if j==active else CREAM
            d.text((x,y),t,font=f,fill=col,stroke_width=9,stroke_fill=NAVY)
            x+=f.getlength(t+" ")
        y+=lh
    cap_cache[key]=img; return img
# ---- stats blocks
def stat_layer(big,small):
    fb=mont(150,800); fs=mont(34,700)
    wb=fb.getlength(big); ws=fs.getlength(small)+len(small)*2
    w=int(max(wb,ws)+64); h=150+36+34+40
    img=Image.new("RGBA",(w,h),ORANGE+(255,)); d=ImageDraw.Draw(img)
    d.text((32,18),big,font=fb,fill=CREAM)
    x=32
    for ch in small:
        d.text((x,h-34-30),ch,font=fs,fill=NAVY); x+=fs.getlength(ch)+2
    return img
DOWN=("FAILLITE","PERD","PERTE","PERDU","FERMETURE","ÉCHEC","FIN ","DÉFICIT","DETTE")
def auto_trend(small): return "down" if any(w in small.upper() for w in DOWN) else "up"
def auto_style(big):
    return "E" if ("%" in big or re.fullmatch(r"\d{4}",big.strip()) or re.fullmatch(r"\d{1,2}",big.strip())) else "D"
stats=[]
for k,(_,_,sl) in enumerate(SCENES):
    dur=bounds[k+1]-bounds[k]
    for sl_i in sl:
        big,small,a,b=sl_i[:4]
        stats.append((bounds[k]+dur*a,bounds[k]+dur*b,((big,small,(sl_i[4] if len(sl_i)>4 else auto_trend(small)),(sl_i[5] if len(sl_i)>5 else auto_style(big))) if STAT_STYLE else stat_layer(big,small))))
# ---- images / ken burns
imgs=[]
Z0,Z1=1.06,1.26
for k in range(N):
    im=recolor(Image.open(IMG(k+1)).convert("RGB"))
    sc=max(W*1.3/im.width,H*1.3/im.height)
    imgs.append(im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS))
def scene_frame(k,u):
    u=min(max(u,0),1); e=u*u*(3-2*u)*0.6+u*0.4
    z=(Z0+(Z1-Z0)*e) if k%2==0 else (Z1-(Z1-Z0)*e)
    B=imgs[k]; vw=B.width/ z*(W*1.3/B.width)*1.0
    vw=B.width/z; vh=vw*H/W
    if vh>B.height: vh=B.height; vw=vh*W/H
    dx=(0.5-0.5)*0
    drift=(u-0.5)*0.025*B.width*(1 if k%3==0 else -1 if k%3==1 else 0)
    cx=B.width/2+drift; cy=B.height/2+(u-0.5)*0.02*B.height*(1 if k%2 else -1)
    x0=min(max(cx-vw/2,0),B.width-vw); y0=min(max(cy-vh/2,0),B.height-vh)
    return B.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+vw,y0+vh))
# gradient
grad=np.zeros((H,1,4),dtype=np.uint8); 
for y in range(H):
    a=0 if y<980 else min(165,int(165*((y-980)/520)**1.3)) if y<1500 else 165
    grad[y,0]=(NAVY[0],NAVY[1],NAVY[2],a)
gradimg=Image.fromarray(np.repeat(grad,W,axis=1),"RGBA")
XF=0.3
def render(path,start=0,end=None,fps=FPS):
    n0=int(start*fps); n1=int((end if end else NARR+ENDD)*fps)
    cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-"]
    if end is None:
        cmd+=["-i",str(BUILD/"narration.wav"),"-af",os.environ.get("VOICE_EQ","highpass=f=90,equalizer=f=220:t=q:w=1.2:g=-4,equalizer=f=3500:t=q:w=1.0:g=4,equalizer=f=7500:t=q:w=1.0:g=2.5,aresample=48000")+",apad,loudnorm=I=-16:TP=-1.5","-ar","48000","-ac","2","-t",f"{NARR+ENDD:.2f}"]
    cmd+=["-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p"]
    if end is None: cmd+=["-c:a","aac","-b:a","160k"]
    cmd+=["-movflags","+faststart",path]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for n in range(n0,n1):
        t=n/fps
        if t>=NARR:
            a=min(1,(t-NARR)/0.4); last=scene_frame(N-1,1.0).convert("RGBA"); last.alpha_composite(gradimg); last.alpha_composite(LOGO_OV)
            fr=Image.blend(last,ENDIMG,a); p.stdin.write(fr.convert("RGB").tobytes()); continue
        k=max(i for i in range(N) if bounds[i]<=t+1e-9)
        dur=bounds[k+1]-bounds[k]
        fr=scene_frame(k,(t-bounds[k])/(dur+XF))
        if k<N-1 and t>bounds[k+1]-XF:
            a=(t-(bounds[k+1]-XF))/XF
            nx=scene_frame(k+1,0)
            fr=Image.blend(fr,nx,a)
        fr=fr.convert("RGBA"); fr.alpha_composite(gradimg); bg=fr; fr=Image.new("RGBA",(W,H),(0,0,0,0))
        # stats
        for s0,s1,lay in stats:
            if s0<=t<s1:
                fi=min(1,(t-s0)/0.35); fo=min(1,(s1-t)/0.25) if s1<TOTAL-0.1 else 1
                if STAT_STYLE:
                    big,small,tr,stl=lay; lay2=stat_anim.layer(stl if STAT_STYLE=='auto' else STAT_STYLE,big,small,t-s0,mont,ORANGE,NAVY,CREAM,trend=tr); fi2=min(1,(t-s0)/0.3); lay=lay2
                al=max(0,min(fi,fo)); L=lay.copy(); L.putalpha(L.getchannel("A").point(lambda v:int(v*al)))
                yoff=int((1-fi)*30); fr.alpha_composite(L,(80,260+yoff))
        # caption
        for ci,(t0,t1) in enumerate(chunk_t):
            if t0<=t<t1:
                c=chunks[ci]; act=0
                for j,i in enumerate(c):
                    if disp[i][1]<=t: act=j
                L=caption_layer(ci,act)
                fr.alpha_composite(L,(0,1240))
                break
        fr.alpha_composite(LOGO,(80,150))
        # progress bar
        bg.alpha_composite(shrink(fr)); fr=bg
        d=ImageDraw.Draw(fr); d.rectangle((0,1896,W,1906),fill=(244,232,208,60)); d.rectangle((0,1896,int(W*t/TOTAL),1906),fill=ORANGE+(255,))
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
if __name__=="__main__":
    if len(sys.argv)>2 and sys.argv[2]=="test":
        render(str(BUILD/"test.mp4"),start=float(sys.argv[3]),end=float(sys.argv[4]),fps=10)
    else:
        render(OUT)
