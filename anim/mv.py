import sys, json, math, random, subprocess, os, time, shutil
ANIM_DIR=os.path.dirname(os.path.abspath(__file__))
BASE_DIR=os.path.dirname(ANIM_DIR)
sys.path.insert(0,ANIM_DIR)
from props import *
FPS=30; DUR=248.832; NF=int(DUR*FPS)
# ---------------- lyrics ----------------
def load_lines():
    with open(os.path.join(BASE_DIR,'data','lyrics_timed.json'),encoding='utf-8') as fh: d=json.load(fh)
    out=[]
    for i,L in enumerate(d):
        if i in (21,38): continue
        chs=[]
        for u in L['chars']:
            txt=''.join(ch for ch in u['c'] if ch not in ' ()（）')
            if not txt: continue
            n=len(txt)
            for k,ch in enumerate(txt): chs.append((ch,u['s']+(u['e']-u['s'])*k/n))
        if chs: out.append([chs,chs[0][1],L['end']])
    for i in range(len(out)-1):
        out[i][2]=min(out[i][2]+0.7,out[i+1][1]-0.05)
    out[-1][2]+=1.2
    return out
LINES=load_lines()
_glyph={}
def glyph(ch,size,style):
    k=(ch,size,style)
    if k in _glyph: return _glyph[k]
    # 'Noto Serif SC' is the family name Cairo resolves on Windows (NotoSerifSC-VF.ttf); the CJK names render as tofu
    fam='Noto Serif SC'
    wt={'lyric':cairo.FONT_WEIGHT_BOLD,'title':cairo.FONT_WEIGHT_BOLD,'seal':cairo.FONT_WEIGHT_BOLD,'cap':cairo.FONT_WEIGHT_NORMAL,'ink':cairo.FONT_WEIGHT_NORMAL}[style]
    def f(c):
        c.select_font_face(fam,cairo.FONT_SLANT_NORMAL,wt)
        c.set_font_size(size); xb,yb,w,h,xa,ya=c.text_extents(ch)
        c.move_to(size*0.6-xb-w/2,size*0.6-yb-h/2); c.text_path(ch)
        if style=='lyric':
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*rgb('#3A2216'),0.85); c.set_line_width(size*0.13); c.stroke_preserve()
            c.set_source_rgb(*rgb('#FFF4DE')); c.fill()
        elif style=='title':
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*rgb('#FFF4DE'),1); c.set_line_width(size*0.08); c.stroke_preserve()
            c.set_source_rgb(*rgb('#3A2216')); c.fill()
        elif style=='ink':
            c.set_source_rgba(*rgb('#3A2418'),0.92); c.fill()
        elif style=='cap':
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*rgb('#2A1A12'),0.6); c.set_line_width(size*0.12); c.stroke_preserve()
            c.set_source_rgb(*rgb('#FFF1D8')); c.fill()
        else:
            c.set_source_rgb(*rgb('#FFF1E0')); c.fill()
    b=bake(size*1.2,size*1.2,f,sh=(2,4,4,0.45) if style not in ('seal','ink') else None,pad=20)
    _glyph[k]=b; return b
def text_at(c,txt,x,y,size,style,a=1.0,sp=1.05,anim=None):
    n=len(txt); x0=x-(n-1)*size*sp/2
    for k,ch in enumerate(txt):
        b=glyph(ch,size,style); put(c,b,x0+k*size*sp-size*0.6,y-size*0.6,op=a)
def lyrics(c,t):
    for chs,s,e in LINES:
        if t<s-0.2 or t>e+0.5: continue
        la=clamp((e+0.5-t)/0.5); size=60; sp=1.12; n=len(chs); x0=W/2-(n-1)*size*sp/2; y=978
        for k,(ch,cs) in enumerate(chs):
            p=seg(t,cs-0.12,cs+0.28)
            if p<=0: continue
            sc=lerp(1.45,1.0,eob(p)); a=clamp(p*2)*la
            b=glyph(ch,size,'lyric'); px=x0+k*size*sp
            # golden glow on currently sung char
            hl=clamp(1-(t-cs)/0.9) if t>=cs else p
            if hl>0: glow(c,px,y,size*0.9,rgb('#FFC24A'),0.32*hl*la)
            put(c,b,px-size*0.6,y-size*0.6,sc=sc,ax=size*0.6,ay=size*0.6,op=a)
SEALS=[(15.6,'庭院','壹'),(29.6,'旧照','贰'),(44.6,'拾光','叁'),(73.2,'山野','间'),(103.3,'老街','肆'),(117.4,'远方','伍'),(152.9,'相认','陆'),(203.6,'归来','柒')]
def seals(c,t):
    for t0,word,num in SEALS:
        u=t-t0
        if u<0 or u>4.2: continue
        a=clamp(u/0.25)*clamp((4.2-u)/0.6); sc=lerp(1.6,1.0,eob(seg(u,0,0.35)))
        txt=num+word; sz=34; x=W-120; y=110
        c.save(); c.translate(x,y+len(txt)*sz*0.55); c.scale(sc,sc); c.rotate(-0.04)
        rrect(c,-30,-len(txt)*sz*0.6-14,60,len(txt)*sz*1.2+28,8); fill(c,rgb('#B8322A'),0.92*a)
        rrect(c,-24,-len(txt)*sz*0.6-8,48,len(txt)*sz*1.2+16,5); stroke(c,rgb('#FFE9D6'),2,0.8*a)
        for k,ch in enumerate(txt): put(c,glyph(ch,sz,'seal'),-sz*0.6,-len(txt)*sz*0.6+k*sz*1.2+sz*0.6-sz*0.6,op=a)
        c.restore()
CAPS=[]  # (t0,t1,text,x,y,size)
def captions(c,t):
    for t0,t1,txt,x,y,size in CAPS:
        if t0-0.1<t<t1+0.1:
            a=clamp((t-t0)/0.9)*clamp((t1-t)/0.9)
            text_at(c,txt,x,y-8*eout(clamp((t-t0)/1.2)),size,'cap',a=a)
# ---------------- shots ----------------
SHOTS=[]
def shot(t0,t1,xf=0.5):
    def d(fn): SHOTS.append((t0,t1,fn,xf)); return fn
    return d
from scenes import *
SHOTS.sort(key=lambda s:s[0])
# ---------------- post ----------------
def _post():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=((xx-W/2)/(W*0.62))**2+((yy-H/2)/(H*0.7))**2
    vig=1-0.32*np.clip(d,0,1.6)**1.6/1.6**1.6*1.6
    R=np.random.RandomState(3); g=R.normal(0,1,(H//2,W//2)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),0.8); g=cv2.resize(g,(W,H))
    fib=cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),6)
    m=np.clip(vig*(0.975+0.018*g+0.02*fib),0,1)
    return (m*255).astype(np.uint8)
POST=None
CV=[None,None]
def render_shot(i,t):
    t0,t1,fn,xf=SHOTS[i]
    cv=CV[i%2]; cv.clear(); cv.cam=(0,0,1.0); fn(cv,t,t-t0); return cv.array()[:,:,:3].copy()
def frame(t):
    global POST
    if POST is None:
        POST=cv2.merge([_post()]*3); CV[0]=Canvas(); CV[1]=Canvas()
    idx=[i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]]
    i=idx[-1] if idx else len(SHOTS)-1
    img=render_shot(i,t)
    # crossfade into next shot
    if i+1<len(SHOTS):
        nt0,nt1,nfn,nxf=SHOTS[i+1]; t1=SHOTS[i][1]
        if nxf>0 and t>=t1-nxf:
            a=eio((t-(t1-nxf))/nxf); img2=render_shot(i+1,t)
            img=cv2.addWeighted(img,1-a,img2,a,0)
    # overlays
    ov=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(ov)
    lyrics(c,t); seals(c,t); captions(c,t); overlay_extra(c,t); ov.flush()
    o=np.ndarray((H,W,4),np.uint8,ov.get_data())
    al=o[:,:,3:4].astype(np.uint16)
    img=(img.astype(np.uint16)*(255-al)//255+o[:,:,:3]).astype(np.uint8)
    img=cv2.multiply(img,POST,scale=1/255)
    # global fade in/out
    f=clamp(t/0.8)*clamp((DUR-t)/2.4)
    if f<1: img=(img*f).astype(np.uint8)
    return img
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='png':
        prev_dir=os.path.join(ANIM_DIR,'prev'); os.makedirs(prev_dir,exist_ok=True)
        for s in sys.argv[2:]:
            t=float(s); t0=time.time(); im=frame(t); cv2.imwrite(os.path.join(prev_dir,f'f_{t:07.2f}.png'),im); print(s,round(time.time()-t0,2),flush=True)
    elif mode=='sheet':
        ts=[float(x) for x in sys.argv[3:]]; ims=[]
        for t in ts:
            t0=time.time(); im=frame(t); print(t,round(time.time()-t0,2),flush=True)
            im=cv2.resize(im,(640,360)); cv2.putText(im,f'{t:.1f}',(8,24),0,0.7,(255,255,255),2); ims.append(im)
        while len(ims)%3: ims.append(np.zeros_like(ims[0]))
        rows=[np.hstack(ims[k:k+3]) for k in range(0,len(ims),3)]; cv2.imwrite(sys.argv[2],np.vstack(rows))
    elif mode=='video':
        f0,f1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        ffmpeg=shutil.which('ffmpeg')
        if ffmpeg is None:
            import imageio_ffmpeg; ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
        p=subprocess.Popen([ffmpeg,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        st=time.time()
        for fi in range(f0,f1):
            p.stdin.write(frame(fi/FPS).tobytes())
            if fi%60==0: print(fi,round((time.time()-st)/(fi-f0+1),3),flush=True)
        p.stdin.close(); p.wait(); print('done',time.time()-st)
