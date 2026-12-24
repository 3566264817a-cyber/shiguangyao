import cairo, numpy as np, cv2, math, random
W,H=1920,1080
def rgb(h,a=None):
    h=h.lstrip('#'); c=tuple(int(h[i:i+2],16)/255 for i in (0,2,4)); return c if a is None else c+(a,)
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def eio(x): x=clamp(x); return 0.5-0.5*math.cos(math.pi*x)
def eout(x): x=clamp(x); return 1-(1-x)**3
def eob(x):
    x=clamp(x); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def lerp(a,b,t): return a+(b-a)*t
def seg(t,a,b): return clamp((t-a)/(b-a)) if b>a else float(t>=a)

class Noise1:
    def __init__(s,seed,n=6):
        r=random.Random(seed); s.p=[(r.uniform(0.5,1.0)/(k+1)**0.9, r.uniform(0.6,1.4)*(1.7**k), r.uniform(0,6.28)) for k in range(n)]
    def __call__(s,x): return sum(a*math.sin(f*x+ph) for a,f,ph in s.p)

# ---------- path helpers ----------
def smooth(c,pts,closed=True,tension=0.5):
    n=len(pts)
    if n<3: c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; return
    P=pts+pts[:2] if closed else [pts[0]]+pts+[pts[-1]]
    if closed: P=[pts[-1]]+pts+pts[:2]
    c.move_to(*P[1])
    rng=range(1,n+1) if closed else range(1,len(P)-2)
    for i in rng:
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        c1=(p1[0]+(p2[0]-p0[0])*tension/3,p1[1]+(p2[1]-p0[1])*tension/3)
        c2=(p2[0]-(p3[0]-p1[0])*tension/3,p2[1]-(p3[1]-p1[1])*tension/3)
        c.curve_to(*c1,*c2,*p2)
    if closed: c.close_path()
def poly(c,pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
def circle(c,x,y,r): c.new_sub_path(); c.arc(x,y,max(r,0.01),0,2*math.pi)
def ellipse(c,x,y,rx,ry,ang=0):
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(max(rx,0.01),max(ry,0.01)); c.new_sub_path(); c.arc(0,0,1,0,2*math.pi); c.restore()
def rrect(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path()
    c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def fill(c,col,a=1.0):
    c.set_source_rgba(*col[:3],a*(col[3] if len(col)>3 else 1)); c.fill()
def paper(c,col,a=1.0,edge=0.22,lw=2.2):
    """fill with a subtle lighter cut-paper edge"""
    c.set_source_rgba(*col[:3],a); c.fill_preserve()
    if edge>0:
        c.set_source_rgba(*mix(col,(1,1,1),0.45),edge*a); c.set_line_width(lw); c.stroke()
    else: c.new_path()
def stroke(c,col,w,a=1.0,cap=cairo.LINE_CAP_ROUND):
    c.set_source_rgba(*col[:3],a); c.set_line_width(w); c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def capsule(c,x1,y1,x2,y2,w,col,a=1.0):
    c.move_to(x1,y1); c.line_to(x2,y2); stroke(c,col,w,a)
def glow(c,x,y,r,col,a=1.0,core=0.25):
    g=cairo.RadialGradient(x,y,0,x,y,r)
    g.add_color_stop_rgba(0,*col[:3],a); g.add_color_stop_rgba(core,*col[:3],a*0.45); g.add_color_stop_rgba(1,*col[:3],0)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(g); c.arc(x,y,r,0,2*math.pi); c.fill(); c.restore()
def lingrad(c,x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for o,col in stops: g.add_color_stop_rgba(o,*col[:3],col[3] if len(col)>3 else 1)
    c.set_source(g); return g
def wob(pts,seed,amp=2.0):
    r=random.Random(seed); return [(x+r.uniform(-amp,amp),y+r.uniform(-amp,amp)) for x,y in pts]
def ik(sx,sy,tx,ty,a,b,bend=1):
    dx,dy=tx-sx,ty-sy; d=math.hypot(dx,dy); d=min(max(d,1e-3),a+b-0.01); d=max(d,abs(a-b)+0.01)
    base=math.atan2(dy,dx); cosA=(a*a+d*d-b*b)/(2*a*d); A=math.acos(clamp(cosA,-1,1))
    ang=base-bend*A; return sx+a*math.cos(ang),sy+a*math.sin(ang)

# ---------- canvas with shadowed layers ----------
SHC=(14,24,48)  # B,G,R of warm shadow
class Canvas:
    def __init__(s):
        s.surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); s.ctx=cairo.Context(s.surf)
        s.ls=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); s.lc=cairo.Context(s.ls)
        s.sm=np.zeros((H//4,W//4,4),np.uint8)
        s.ss=cairo.ImageSurface.create_for_data(memoryview(s.sm),cairo.FORMAT_ARGB32,W//4,H//4)
        s.cam=(0,0,1.0)
    def clear(s,col=(0,0,0)):
        c=s.ctx; c.save(); c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgb(*col[:3]); c.paint(); c.restore()
    def apply_cam(s,c,depth):
        cx,cy,z=s.cam; zz=1+(z-1)*depth
        c.translate(W/2,H/2); c.scale(zz,zz); c.translate(-W/2-cx*depth,-H/2-cy*depth)
    def draw(s,fn,depth=1.0,op=1.0):
        c=s.ctx; c.save(); s.apply_cam(c,depth)
        if op<1: c.push_group(); fn(c); c.pop_group_to_source(); c.paint_with_alpha(op)
        else: fn(c)
        c.restore()
    def layer(s,fn,depth=1.0,sh=(5,8,9,0.38),op=1.0,blend=None):
        c=s.lc; c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore()
        c.save(); s.apply_cam(c,depth); fn(c); c.restore(); s.ls.flush()
        m=s.ctx
        if sh and sh[3]>0:
            a=np.ndarray((H,W,4),np.uint8,s.ls.get_data())[:,:,3]
            sm=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
            if sh[2]>0: sm=cv2.GaussianBlur(sm,(0,0),sh[2]/4)
            sm=(sm.astype(np.float32)*sh[3]); s.sm[:,:,3]=sm.astype(np.uint8)
            for k in range(3): s.sm[:,:,k]=(sm*SHC[k]/255).astype(np.uint8)
            s.ss.mark_dirty(); m.save(); m.translate(sh[0],sh[1]); m.scale(4,4); m.set_source_surface(s.ss,0,0)
            m.get_source().set_filter(cairo.FILTER_BILINEAR); m.paint_with_alpha(op); m.restore()
        m.save()
        if blend: m.set_operator(blend)
        m.set_source_surface(s.ls,0,0); m.paint_with_alpha(op); m.restore()
    def array(s):
        s.surf.flush(); return np.ndarray((H,W,4),np.uint8,s.surf.get_data())

def bake(w,h,fn,sh=(5,8,9,0.38),pad=40):
    """render fn into a surface of size w x h (+pad) with baked soft shadow; returns (surface,pad)"""
    ww,hh=int(w+2*pad),int(h+2*pad)
    ls=cairo.ImageSurface(cairo.FORMAT_ARGB32,ww,hh); c=cairo.Context(ls); c.translate(pad,pad); fn(c); ls.flush()
    out=cairo.ImageSurface(cairo.FORMAT_ARGB32,ww,hh); o=cairo.Context(out)
    if sh and sh[3]>0:
        a=np.ndarray((hh,ls.get_stride()//4,4),np.uint8,ls.get_data())[:,:ww,3].copy()
        a=cv2.GaussianBlur(a,(0,0),max(sh[2],0.5))*sh[3]
        arr=np.zeros((hh,ww,4),np.uint8); arr[:,:,3]=a.astype(np.uint8)
        for k in range(3): arr[:,:,k]=(a*SHC[k]/255).astype(np.uint8)
        st=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32,ww)
        buf=np.zeros((hh,st//4,4),np.uint8); buf[:,:ww]=arr
        ss=cairo.ImageSurface.create_for_data(memoryview(buf),cairo.FORMAT_ARGB32,ww,hh,st)
        o.set_source_surface(ss,sh[0],sh[1]); o.paint(); ss.finish()
    o.set_source_surface(ls,0,0); o.paint(); out.flush()
    return (out,pad)
def put(c,b,x,y,sc=1.0,rot=0.0,ax=0,ay=0,op=1.0):
    """paint baked surface so that its local origin (0,0 of fn) maps to x,y; rotate/scale about local (ax,ay)"""
    s,pad=b; c.save(); c.translate(x+ax,y+ay); c.rotate(rot); c.scale(sc,sc); c.translate(-ax-pad,-ay-pad)
    dx=c.user_to_device_distance(1,0); dy=c.user_to_device_distance(0,1)
    m=min(math.hypot(*dx),math.hypot(*dy))
    if m<0.012 or op<=0.002: c.restore(); return
    c.set_source_surface(s,0,0); c.get_source().set_filter(cairo.FILTER_GOOD if m>0.3 else cairo.FILTER_BILINEAR); c.paint_with_alpha(op); c.restore()
def qto(c,x1,y1,x2,y2):
    x0,y0=c.get_current_point()
    c.curve_to(x0+2/3*(x1-x0),y0+2/3*(y1-y0),x2+2/3*(x1-x2),y2+2/3*(y1-y2),x2,y2)
