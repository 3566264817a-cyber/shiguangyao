from chars import *
GOLD=rgb('#F6B72E'); GOLD2=rgb('#FFD45E'); ORANGE=rgb('#F08A2E'); LEAF=rgb('#4E7A4A'); LEAF2=rgb('#6E9A5A'); LEAF3=rgb('#3B5F3C')
WOOD=rgb('#8A5A34'); WOOD_D=rgb('#6A4226'); TILE=rgb('#6E7380'); TILE_D=rgb('#545866'); PLASTER=rgb('#F2E8D8'); STONE=rgb('#B9AFA2')

def sky(c,cols,y0=0,y1=H,x0=-600,x1=W+600):
    g=cairo.LinearGradient(0,y0,0,y1)
    for i,col in enumerate(cols): g.add_color_stop_rgb(i/(len(cols)-1),*col[:3])
    c.set_source(g); c.rectangle(x0,-600,x1-x0,H+1200); c.fill()
def sun(c,x,y,r,col=rgb('#FFE7A0'),ring=rgb('#FFC86A'),a=1.0):
    glow(c,x,y,r*3.2,rgb('#FFB050'),0.35*a)
    for k,(rr,cc) in enumerate([(1.45,mix(ring,(1,1,1),0.1)),(1.2,mix(ring,col,0.5)),(1.0,col)]):
        circle(c,x,y,r*rr); paper(c,cc,a*(0.5 if k==0 else 0.8 if k==1 else 1))
def moon(c,x,y,r,a=1.0):
    glow(c,x,y,r*3,rgb('#FFE9B0'),0.3*a); circle(c,x,y,r); paper(c,rgb('#FBEFC8'),a)
    rr=random.Random(4)
    for k in range(7):
        an=rr.uniform(0,6.28); d=rr.uniform(0,r*0.6); circle(c,x+math.cos(an)*d,y+math.sin(an)*d,rr.uniform(r*0.08,r*0.2)); fill(c,rgb('#E8D7A8'),0.6*a)
def cloud(c,x,y,s=1.0,col=rgb('#FFF3E0'),a=1.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    for (cx,cy,rr) in [(-70,0,34),(-30,-22,44),(20,-30,52),(66,-10,38),(96,4,26)]: circle(c,cx,cy,rr)
    rrect(c,-104,-6,226,34,16); paper(c,col,a,edge=0.3); c.restore()
def star(c,x,y,r,col=rgb('#FFE7A6'),a=1.0,rot=0):
    pts=[]
    for k in range(10):
        an=rot-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.45; pts.append((x+math.cos(an)*rr,y+math.sin(an)*rr))
    poly(c,pts); fill(c,col,a)
def starfield(c,t,n=90,seed=1,y1=600,a=1.0,x0=-200,x1=W+200):
    rr=random.Random(seed)
    for k in range(n):
        x,y=rr.uniform(x0,x1),rr.uniform(-100,y1); r=rr.uniform(2,6) if rr.random()<0.25 else rr.uniform(0.8,2.2)
        tw=0.55+0.45*math.sin(t*rr.uniform(1,3)+rr.uniform(0,6.28))
        if r>3: star(c,x,y,r*1.6,a=a*tw); glow(c,x,y,r*5,rgb('#FFE6A0'),0.25*a*tw)
        else: circle(c,x,y,r); fill(c,rgb('#FFF4D6'),a*tw)
def ridge(c,y,amp,seed,col,x0=-700,x1=W+700,freq=0.004,a=1.0,edge=0.25,step=14,peaky=False):
    n=Noise1(seed); c.move_to(x0,H+800)
    x=x0
    while x<=x1:
        v=n(x*freq); 
        if peaky: v=abs(v)*1.6-0.4
        c.line_to(x,y-amp*v); x+=step
    c.line_to(x1,H+800); c.close_path(); paper(c,col,a,edge=edge,lw=3)
def ground(c,y,col,x0=-800,x1=W+800,bump=6,seed=3):
    n=Noise1(seed); c.move_to(x0,H+800)
    for x in range(x0,x1+1,30): c.line_to(x,y+bump*n(x*0.01))
    c.line_to(x1,H+800); c.close_path(); paper(c,col)

# ---------- Osmanthus tree ----------
class Tree:
    def __init__(s,seed=1,scale=1.0,nclus=16,spread=1.0):
        R=random.Random(seed); s.sc=scale; s.cl=[]; s.br=[]
        s.trunk=[(-26,0),(-18,-160),(-12,-260),(12,-260),(18,-160),(30,0)]
        for k in range(nclus):
            an=-math.pi/2+R.uniform(-1.25,1.25)*spread; d=R.uniform(150,330)*(0.6+0.4*abs(math.cos(an+math.pi/2))**0.3)
            cx,cy=math.cos(an)*d*1.35,-250+math.sin(an)*d*0.75; rad=R.uniform(70,120)
            s.cl.append((cx,cy,rad,R.random()*6.28))
            s.br.append((0,-200,cx*0.75,cy+20))
        s.cl.sort(key=lambda q:-q[1]+R.uniform(-30,30))
        s.baked=[]
        for k,(cx,cy,rad,ph) in enumerate(s.cl):
            s.baked.append(bake(rad*2.6,rad*2.6,lambda c,rad=rad,k=k:s._cluster(c,rad*1.3,rad*1.3,rad,seed*100+k),sh=(4,6,6,0.35),pad=30))
    def _cluster(s,c,x,y,rad,seed):
        R=random.Random(seed)
        for q in range(26):
            an=R.uniform(0,6.28); d=R.uniform(0,rad*0.85); lx,ly=x+math.cos(an)*d,y+math.sin(an)*d*0.8
            ellipse(c,lx,ly,R.uniform(16,24),R.uniform(7,10),R.uniform(0,3.14)); paper(c,R.choice([LEAF,LEAF2,LEAF3]),edge=0.3)
        for q in range(9):
            an=R.uniform(0,6.28); d=R.uniform(0,rad*0.7); fx,fy=x+math.cos(an)*d,y+math.sin(an)*d*0.8
            for p in range(9):
                a2=R.uniform(0,6.28); dd=R.uniform(0,13); px,py=fx+math.cos(a2)*dd,fy+math.sin(a2)*dd
                for z in range(4): circle(c,px+math.cos(z*1.57+0.4)*2.6,py+math.sin(z*1.57+0.4)*2.6,2.4)
                fill(c,R.choice([GOLD,GOLD2,ORANGE]))
    def draw(s,c,x,y,t,wind=1.0,bloom=1.0,front=None):
        c.save(); c.translate(x,y); c.scale(s.sc,s.sc)
        poly(c,s.trunk); paper(c,WOOD)
        for (x0,y0,x1,y1) in s.br:
            c.move_to(x0,y0); c.curve_to(x0+(x1-x0)*0.3,y0-30,x1*0.8,y1+40,x1,y1); stroke(c,WOOD,9)
        for k,(cx,cy,rad,ph) in enumerate(s.cl):
            rot=math.sin(t*0.9+ph)*0.025*wind
            put(c,s.baked[k],cx-rad*1.3,cy-rad*1.3,sc=bloom,rot=rot,ax=rad*1.3,ay=rad*1.3)
        c.restore()

# ---------- architecture ----------
def tiles_row(c,x0,x1,y,h=26,col=TILE,step=22):
    c.move_to(x0-10,y+h); c.line_to(x0-16,y); c.line_to(x1+16,y); c.line_to(x1+10,y+h); c.close_path(); paper(c,col)
    x=x0
    while x<x1:
        c.arc(x+step/2,y+h,step/2,math.pi,0); paper(c,TILE_D,edge=0.35); x+=step
    rrect(c,x0-20,y-8,x1-x0+40,10,4); paper(c,TILE_D)
def roof(c,x0,x1,y,h,col=TILE,overhang=40,curl=18):
    """sloped tile roof (front view) from eave y up to ridge y-h"""
    L,R=x0-overhang,x1+overhang
    c.move_to(L-curl,y-curl*0.6); c.curve_to(L+20,y+4,L+60,y,L+80,y); c.line_to(R-80,y); c.curve_to(R-60,y,R-20,y+4,R+curl,y-curl*0.6)
    c.line_to(R-30,y-h); c.line_to(L+30,y-h); c.close_path(); paper(c,col)
    n=int((R-L)/26)
    for k in range(n+1):
        xx=L+40+k*(R-L-80)/n; c.move_to(xx,y-2); c.line_to(xx+(W/2-xx)*0.02,y-h+4); stroke(c,TILE_D,5,0.8)
    rrect(c,L+20,y-h-14,R-L-40,18,6); paper(c,TILE_D)
    for xx in (L+22,R-22): c.move_to(xx,y-h-6); c.curve_to(xx,y-h-26,xx+(14 if xx<W else -14),y-h-30,xx+(26 if xx<(L+R)/2 else -26),y-h-24); stroke(c,TILE_D,8)
    c.move_to(L-curl+6,y-curl*0.6+4); c.curve_to(L+20,y+8,L+60,y+4,L+80,y+4); c.line_to(R-80,y+4); c.curve_to(R-60,y+4,R-20,y+8,R+curl-6,y-curl*0.6+4); stroke(c,TILE_D,6)
def wall(c,x0,x1,ytop,ybot,col=PLASTER):
    c.rectangle(x0,ytop,x1-x0,ybot-ytop); paper(c,col)
    c.rectangle(x0,ybot-70,x1-x0,70); paper(c,rgb('#8F8A86'))
    R=random.Random(2)
    for row in range(3):
        y=ybot-70+row*23; off=(row%2)*30
        for x in range(int(x0)-off,int(x1),60): rrect(c,x+2,y+2,56,19,3); paper(c,R.choice([rgb('#9E9893'),rgb('#A8A29C'),rgb('#948E89')]),edge=0.2)
    tiles_row(c,x0,x1,ytop-26)
def door_leaf(c,x,y,w,h,col=rgb('#8E5632'),ring=True,side=1):
    rrect(c,x,y,w,h,4); paper(c,col)
    for k in range(1,5): c.move_to(x+k*w/5,y+6); c.line_to(x+k*w/5,y+h-6); stroke(c,mix(col,(0,0,0),0.25),2,0.6)
    if ring and w>12:
        rx=x+(w-14 if side>0 else 14); circle(c,rx,y+h*0.5,9); stroke(c,rgb('#D8A944'),3.5); circle(c,rx,y+h*0.5-9,4); fill(c,rgb('#D8A944'))
def gate(c,x,y,w,h,op=0.0,inside=None):
    """gate centered at x, ground y. op 0 closed..1 open"""
    c.rectangle(x-w/2-30,y-h-10,w+60,h+10); paper(c,rgb('#7A4A2E'))
    c.rectangle(x-w/2,y-h,w,h); fill(c,rgb('#3A2418'))
    if inside: c.save(); c.rectangle(x-w/2,y-h,w,h); c.clip(); inside(c,x-w/2,y-h,w,h); c.restore()
    dw=w/2*(1-0.82*eio(op))
    door_leaf(c,x-w/2,y-h,dw,h,side=1); door_leaf(c,x+w/2-dw,y-h,dw,h,side=-1)
    rrect(c,x-w/2-60,y-8,w+120,16,4); paper(c,STONE)
    rrect(c,x-w/2-44,y-h-36,w+88,34,6); paper(c,rgb('#6A3E26'))
    roof(c,x-w/2-30,x+w/2+30,y-h-36,70,overhang=30,curl=14)
def lattice(c,x,y,w,h,lit=0.0,col=WOOD):
    rrect(c,x-8,y-8,w+16,h+16,4); paper(c,col)
    c.rectangle(x,y,w,h); fill(c,mix(rgb('#F3E2C0'),rgb('#FFD47A'),lit))
    if lit>0: glow(c,x+w/2,y+h/2,max(w,h)*0.9,rgb('#FFB64A'),0.35*lit)
    n=4; m=5
    for i in range(1,n): c.move_to(x+i*w/n,y); c.line_to(x+i*w/n,y+h); stroke(c,col,4)
    for j in range(1,m): c.move_to(x,y+j*h/m); c.line_to(x+w,y+j*h/m); stroke(c,col,4)
def lantern(c,x,y,s,t,ph=0,lit=1.0,string=60):
    ang=math.sin(t*1.6+ph)*0.08
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(s,s)
    c.move_to(0,-string); c.line_to(0,-30); stroke(c,rgb('#3A2A22'),2)
    if lit>0: glow(c,0,0,90,rgb('#FF7A3A'),0.45*lit)
    rrect(c,-14,-34,28,8,3); fill(c,rgb('#3A2A22')); rrect(c,-14,26,28,8,3); fill(c,rgb('#3A2A22'))
    ellipse(c,0,0,30,30); paper(c,mix(rgb('#C9382A'),rgb('#FF6B3D'),lit*0.5))
    for k in (-18,0,18): ellipse(c,0,0,abs(k)*0.9+3,30); stroke(c,rgb('#8E2218'),1.5,0.6)
    for k in range(-3,4): c.move_to(k*2.5,34); c.line_to(k*2.8,54); stroke(c,rgb('#E5A33A'),1.6)
    c.restore()
def rocking_chair(c,x,y,ang,front=False):
    """side view bamboo rocking chair; x,y = seat front; drawn rotated by ang around rocker contact"""
    B=rgb('#D8B26A'); BD=rgb('#B48C48')
    c.save(); c.translate(x,y+70); c.rotate(ang); c.translate(0,-70)
    if not front:
        c.move_to(-90,64); c.curve_to(-40,82,40,82,90,60); stroke(c,BD,9)
        c.move_to(-56,-4); c.line_to(-80,-120); stroke(c,B,9); c.move_to(-36,-4); c.line_to(-58,-118); stroke(c,B,7)
        for k in range(4): c.move_to(-60-k*5,-20-k*24); c.line_to(-30-k*5,-22-k*24); stroke(c,BD,4)
        c.move_to(-64,0); c.line_to(48,0); stroke(c,B,10)
        for xx in (-50,36): c.move_to(xx,0); c.line_to(xx-6 if xx<0 else xx+4,68); stroke(c,B,8)
    else:
        c.move_to(-70,-40); c.line_to(40,-40); stroke(c,B,8)
        c.move_to(40,-40); c.line_to(40,0); stroke(c,B,7)
    c.restore()
def notes(c,t,x,y,n=5,col=rgb('#FFD46A'),rise=90,seed=3,a=1.0):
    R=random.Random(seed)
    for k in range(n):
        ph=(t*0.35+k/n)%1.0; xx=x+math.sin(ph*6+k)*30+R.uniform(-20,20)+ph*60; yy=y-ph*rise*3
        al=a*clamp(ph/0.15)*clamp((1-ph)/0.3); sz=R.uniform(0.8,1.2)
        c.save(); c.translate(xx,yy); c.scale(sz,sz); c.rotate(math.sin(t*2+k)*0.2)
        ellipse(c,-6,8,7,5.5,-0.4); fill(c,col,al); c.rectangle(0,-16,2.6,24); fill(c,col,al)
        if k%2: c.move_to(2,-16); c.curve_to(10,-12,12,-6,8,0); stroke(c,col,2.6,al)
        c.restore()

# ---------- particles ----------
def petals(c,t,n=30,seed=7,wind=30,vy=(40,90),sc=(0.7,1.3),region=(-100,W+100),a=1.0,big=0):
    R=random.Random(seed)
    for k in range(n+big):
        x0,ph,v,A,w,phi,rs,s=R.uniform(*region),R.random(),R.uniform(*vy),R.uniform(15,50),R.uniform(.5,1.2),R.uniform(0,6.28),R.uniform(-2,2),R.uniform(*sc)
        if k>=n: v*=2.2; s*=2.6
        y=(ph*(H+200)+v*t)%(H+200)-100; x=(x0+wind*t+A*math.sin(w*t+phi)-region[0])%(region[1]-region[0]+200)+region[0]-100
        c.save(); c.translate(x,y); c.rotate(rs*t+phi); c.scale(s,s*(0.6+0.4*abs(math.sin(t*2+phi))))
        col=[GOLD,GOLD2,ORANGE][k%3]
        for z in range(4): circle(c,math.cos(z*1.57)*3.2,math.sin(z*1.57)*3.2,3.0)
        fill(c,col,a*(0.75 if k>=n else 1)); circle(c,0,0,1.4); fill(c,rgb('#D9761E'),a)
        c.restore()
def leaves(c,t,n=14,seed=9,wind=50,a=1.0):
    R=random.Random(seed)
    for k in range(n):
        x0,ph,v,A,w,phi,rs,s=R.uniform(-100,W+100),R.random(),R.uniform(60,110),R.uniform(40,100),R.uniform(.5,1.1),R.uniform(0,6.28),R.uniform(-2.5,2.5),R.uniform(0.7,1.2)
        y=(ph*(H+200)+v*t)%(H+200)-100; x=(x0+wind*t+A*math.sin(w*t+phi))%(W+300)-150
        c.save(); c.translate(x,y); c.rotate(rs*t+phi); c.scale(s*math.cos(t*1.5+phi)*0.5+s*0.5+0.1,s)
        col=[rgb('#D2462E'),rgb('#E8792E'),rgb('#F0B23A')][k%3]
        if k%2==0:
            pts=[]
            for q in range(10):
                an=-math.pi/2+q*math.pi/5; rr=18 if q%2==0 else 8; pts.append((math.cos(an)*rr,math.sin(an)*rr))
            poly(c,pts); paper(c,col,a)
        else:
            c.move_to(0,10); c.arc(0,10,20,math.radians(225),math.radians(315)); c.close_path(); paper(c,col,a)
        c.move_to(0,0); c.line_to(0,16); stroke(c,rgb('#7A4A2A'),1.6,a)
        c.restore()
def motes(c,t,n=40,seed=5,col=rgb('#FFD27A'),region=(0,W,0,H),vy=(-40,-10),size=(6,18),a=1.0):
    R=random.Random(seed); x0r,x1r,y0r,y1r=region
    for k in range(n):
        x0,ph,v,A,w,phi,s,f=R.uniform(x0r,x1r),R.random(),R.uniform(*vy),R.uniform(10,40),R.uniform(.3,1),R.uniform(0,6.28),R.uniform(*size),R.uniform(1,3)
        span=y1r-y0r+60; y=y0r-30+((ph*span+v*t)%span); x=x0+A*math.sin(w*t+phi)
        fl=a*(0.55+0.45*math.sin(f*t+phi))
        glow(c,x,y,s*2.2,col,0.55*fl); circle(c,x,y,s*0.28); fill(c,mix(col,(1,1,1),0.6),fl)
