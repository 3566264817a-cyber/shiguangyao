from props import *
import __main__
def _reg():
    import sys
    m=sys.modules.get('mv') or sys.modules['__main__']
    return m
_M=_reg(); shot=_M.shot; CAPS=_M.CAPS
def overlay_extra(c,t): _title(c,t)
_M.overlay_extra=overlay_extra
# ---------- extra props ----------
def goose(c,x,y,s,t,ph=0,col=rgb('#4A3A48')):
    f=math.sin(t*5+ph)
    c.save(); c.translate(x,y); c.scale(s,s)
    ellipse(c,0,0,16,5); fill(c,col)
    c.move_to(14,-2); c.line_to(26,-6); stroke(c,col,3)
    for sd in (-1,):
        c.move_to(-6,0); c.line_to(2,-26*f); c.line_to(8,0); c.close_path(); fill(c,col)
    c.restore()
def geese(c,t,x,y,s=1.0,n=7,v=40,ph=0):
    for k in range(n):
        i=(k+1)//2*(1 if k%2 else -1) if k else 0
        goose(c,x+v*t-abs(i)*34*s,y+abs(i)*20*s+math.sin(t*1.2+k)*3,s,t,ph+k*0.7)
def birds(c,t,x,y,n=4,s=1,col=rgb('#4A3A48')):
    for k in range(n):
        xx=x+t*30+k*50; yy=y+math.sin(t*0.9+k*2)*10+k*12; f=math.sin(t*6+k)*8*s
        c.move_to(xx-12*s,yy-f); qto(c,xx-5*s,yy-4*s,xx,yy); qto(c,xx+5*s,yy-4*s,xx+12*s,yy-f); stroke(c,col,2.5*s)
def curtain(c,x,y,w,h,t,gust=0.0,col=rgb('#3E5596')):
    """door curtain hanging from (x,y) top-left; blown by gust (0..1) towards +x and up"""
    n=8; pts_top=[(x+w*k/n,y) for k in range(n+1)]
    bot=[]
    for k in range(n+1):
        u=k/n; sw=math.sin(t*2.3+u*3)*6*(0.3+gust)
        lift=gust*h*0.55*(0.4+0.6*u); dx=gust*w*0.35*u+sw
        bot.append((x+w*u+dx,y+h-lift+math.sin(t*3+u*5)*4*gust))
    c.move_to(*pts_top[0]); 
    for p in pts_top[1:]: c.line_to(*p)
    for p in reversed(bot): c.line_to(*p)
    c.close_path(); paper(c,col)
    # pattern: white band + flower medallion following
    mx,my=(pts_top[n//2][0]+bot[n//2][0])/2,(y+bot[n//2][1])/2
    c.save(); c.translate(mx,my-h*0.08); c.scale(1,1-gust*0.4)
    circle(c,0,0,w*0.16); paper(c,rgb('#F2E8D8'))
    for k in range(5): an=k*1.2566; circle(c,math.cos(an)*w*0.07,math.sin(an)*w*0.07,w*0.05); fill(c,rgb('#3E5596'))
    circle(c,0,0,w*0.03); fill(c,rgb('#C8402F')); c.restore()
    c.move_to(x,y+h*0.12); 
    for k in range(n+1):
        u=k/n; c.line_to(x+w*u+(bot[k][0]-x-w*u)*0.12,y+h*0.12-(y+h-bot[k][1])*0.0)
    stroke(c,rgb('#F2E8D8'),5,0.85)
    rrect(c,x-10,y-8,w+20,12,4); paper(c,WOOD_D)
def stool(c,x,y,s=1.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    for xx in (-24,24): c.move_to(xx*0.7,-40); c.line_to(xx,0); stroke(c,WOOD,7)
    rrect(c,-32,-48,64,12,5); paper(c,rgb('#B07A46')); c.restore()
def facade(c,x0,x1,eave,base,lit=0.0,doorx=None,doorw=180,doorh=300):
    """house front: wall, columns, lattice windows; roof above eave"""
    c.rectangle(x0,eave,x1-x0,base-eave); paper(c,rgb('#E9DCC4'))
    c.rectangle(x0,base-28,x1-x0,28); paper(c,rgb('#A79C90'))
    for xx in range(int(x0)+40,int(x1),int((x1-x0-80)/4)): rrect(c,xx-14,eave,28,base-eave-28,4); paper(c,rgb('#9A3B2C'))
    roof(c,x0,x1,eave,140,overhang=60,curl=26)
    rrect(c,x0-40,eave-6,x1-x0+80,26,4); paper(c,rgb('#7E3326'))
def osm_cluster(c,x,y,s=1.0,seed=1):
    R=random.Random(seed)
    for p in range(int(12*s)+4):
        a2=R.uniform(0,6.28); dd=R.uniform(0,13*s); px,py=x+math.cos(a2)*dd,y+math.sin(a2)*dd
        for z in range(4): circle(c,px+math.cos(z*1.57+0.4)*2.6,py+math.sin(z*1.57+0.4)*2.6,2.4)
        fill(c,R.choice([GOLD,GOLD2,ORANGE]))
_cache={}
def cached(key,fn):
    if key not in _cache: _cache[key]=fn()
    return _cache[key]
def _title(c,t):
    if not (1.5<t<13.2): return
    a=clamp((12.8-t)/0.9)
    txt='拾光谣'; sz=150
    for k,ch in enumerate(txt):
        p=seg(t,2.4+k*0.55,3.0+k*0.55)
        if p<=0: continue
        x=W/2+(k-1)*sz*1.12; y=210
        glow(c,x,y,sz*1.1,rgb('#FFE2A0'),0.25*p*a)
        put(c,_M.glyph(ch,sz,'title'),x-sz*0.6,y-sz*0.6,sc=lerp(1.5,1,eob(p)),ax=sz*0.6,ay=sz*0.6,op=clamp(p*1.6)*a)
    p=seg(t,4.6,5.4)
    if p>0:
        c.save(); c.translate(W/2+sz*1.75,255); c.rotate(-0.05); s2=lerp(1.8,1,eob(p)); c.scale(s2,s2)
        rrect(c,-24,-24,48,48,6); fill(c,rgb('#B8322A'),0.92*clamp(p*2)*a)
        put(c,_M.glyph('谣',30,'seal'),-18,-18,op=clamp(p*2)*a); c.restore()
    p=seg(t,5.8,7.2)
    if p>0: _M.text_at(c,'秋日拾忆·写给外婆的歌',W/2,330,38,'cap',a=p*a)

# =============== SHOT 0 : dusk outside the courtyard gate (0 - 15.3) ===============
T0=Tree(seed=3,scale=1.0); T0b=Tree(seed=8,scale=0.85)
DUSK=[rgb('#5E5C8E'),rgb('#B97A93'),rgb('#F2A77A'),rgb('#FBD49A')]
@shot(0,15.35,xf=0.7)
def s_gate(cv,t,u):
    op=eio(seg(u,12.2,14.6))
    cy=lerp(-300,0,eio(seg(u,0,7)))
    z=lerp(1.0,1.1,eio(seg(u,6,12.2)))*lerp(1,2.9,eio(seg(u,12.6,15.4))**1.6)
    cv.cam=(0,cy+lerp(0,170,eio(seg(u,12.6,15.4))),z)
    def bg(c):
        sky(c,DUSK,-700,700); sun(c,1450,470,62)
        for k,(x,y,s) in enumerate([(200,120,1.2),(900,40,0.9),(1500,180,1.1),(600,-200,1.3),(1250,-320,1.0)]):
            cloud(c,(x+u*(9+k*2))%2600-300,y,s,col=mix(rgb('#FFE6CC'),rgb('#F6B79A'),0.3),a=0.9)
    cv.draw(bg,0.15)
    cv.draw(lambda c:geese(c,u,-200,-60,1.1,v=70),0.25)
    cv.layer(lambda c:(ridge(c,470,90,4,rgb('#9A6C8C'),freq=0.003,a=1),ridge(c,520,60,9,rgb('#7E5B7E'),freq=0.005)),0.35,sh=(0,4,8,0.25))
    def town(c):
        R=random.Random(5)
        for k in range(16):
            x=-500+k*190+R.uniform(-30,30); w=R.uniform(150,230); h=R.uniform(80,170)
            h*=0.6; c.rectangle(x,560-h,w,h+300); paper(c,rgb('#6A4E66'))
            roof(c,x+20,x+w-20,560-h,40,col=rgb('#4E3A50'),overhang=20,curl=10)
            if R.random()<0.7: lattice(c,x+w*0.35,560-h+18,w*0.3,26,lit=clamp((u-2-k*0.25)/1.5),col=rgb('#4E3A50'))
    cv.layer(town,0.55,sh=(0,6,10,0.3))
    def trees(c):
        T0.draw(c,520,860,u,wind=1.2); T0b.draw(c,1450,860,u+2,wind=1.2)
    cv.layer(trees,0.8)
    def front(c):
        wall(c,-900,W+900,520,920)
        def inside(c,x,y,w,h):
            sky(c,[rgb('#FFE7B0'),rgb('#FFC870'),rgb('#E8964E')],y,y+h,x,x+w)
            glow(c,x+w/2,y+h*0.6,w*0.9,rgb('#FFF1C0'),0.8)
            T0.draw(c,x+w*0.3,y+h,u,wind=1) if False else None
        gate(c,W/2,920,300,370,op=op,inside=inside)
        for k,xx in enumerate((W/2-230,W/2+230)): lantern(c,xx,600,1.05,u,ph=k,lit=clamp((u-1.5)/2))
        # couplets
        for xx in (W/2-205,W/2+175):
            rrect(c,xx,580,30,280,3); paper(c,rgb('#C23A2C'))
    cv.layer(front,1.0,sh=(6,10,12,0.4))
    def fg(c):
        ground(c,930,rgb('#8C7E70'))
        for k in range(-6,12):
            rrect(c,W/2-150+k*20-k*k*2,950+abs(k)*0,120,30,8); 
        R=random.Random(2)
        for k in range(30): 
            x=R.uniform(-600,W+600); y=R.uniform(950,1100)
            ellipse(c,x,y,R.uniform(40,90),R.uniform(12,20)); paper(c,R.choice([rgb('#9A8C7C'),rgb('#A99A88'),rgb('#857868')]),edge=0.25)
    cv.layer(fg,1.15,sh=(0,4,6,0.25))
    cv.draw(lambda c:petals(c,u,n=22,seed=3,wind=25,a=0.95),1.3)
    if op>0: cv.draw(lambda c:glow(c,W/2,800,500*op,rgb('#FFD890'),0.35*op),1.0)

# =============== SHOT 1 : courtyard, grandma rocking & humming (15.3 - 29.45) ===============
T1=Tree(seed=11,scale=1.35,nclus=20)
def gust(t):  # wind gusts
    return 0.25+0.75*math.exp(-((t-17.0)/1.3)**2)+0.35*math.exp(-((t-20.0)/1.0)**2)
@shot(15.35,29.45,xf=0.6)
def s_court(cv,t,u):
    g=gust(t)
    cx=lerp(-260,170,eio(seg(u,0,11))); z=lerp(1.12,1.32,eio(seg(u,6.5,12.5)))
    cv.cam=(cx,lerp(-30,40,eio(seg(u,6.5,12.5))),z)
    def bg(c):
        sky(c,[rgb('#E7A27A'),rgb('#F6C98E'),rgb('#FCE2B0')],-400,500)
        for k,(x,y) in enumerate([(300,60),(1300,0)]): cloud(c,x+u*12,y,1.0,a=0.85)
        c.rectangle(-900,620,W+1800,600); paper(c,rgb('#CDB79A'))
        for row in range(10):
            yy=640+row*34+row*row*3
            c.move_to(-900,yy); c.line_to(W+900,yy); stroke(c,rgb('#B9A285'),2,0.7)
    cv.draw(bg,0.6)
    def house(c):
        facade(c,-120,W+120,190,690)
        # door with curtain
        dx=W/2-110; rrect(c,dx-18,330,256,370,6); paper(c,rgb('#7A3A2A'))
        c.rectangle(dx,350,220,340); fill(c,rgb('#3A2418'))
        glow(c,dx+110,560,200,rgb('#FFC870'),0.35*g)
        curtain(c,dx+6,352,208,320,t,gust=g*0.85)
        lattice(c,170,350,240,200,lit=0.25); lattice(c,W-410,350,240,200,lit=0.25)
        # potted plants & steps
        rrect(c,dx-60,684,340,20,5); paper(c,STONE)
        for xx in (dx-110,dx+330):
            c.move_to(xx-40,690); c.line_to(xx+40,690); c.line_to(xx+30,620); c.line_to(xx-30,620); c.close_path(); paper(c,rgb('#5E7C9A'))
            for q in range(7): an=-math.pi/2+(q-3)*0.35+math.sin(t*1.5+q)*0.05*g; c.move_to(xx,622); c.line_to(xx+math.cos(an)*70,622+math.sin(an)*70); stroke(c,LEAF,8)
    cv.layer(house,0.75,sh=(6,10,12,0.38))
    def tree(c): T1.draw(c,330,880,t*1.2,wind=0.6+g*1.6)
    cv.layer(tree,0.9,sh=(10,14,14,0.4))
    def people(c):
        sing='sing' if (u>9.9 and math.sin(u*5)>-0.3) else 'smile'
        gma_rock(c,1120,905,1.5,u,t,mouth=sing,eyes='happy' if u>6 else 'open')
        # kid on stool
        kx,ky=1420,925; stool(c,kx,ky,1.6)
        sw=math.sin(u*3.2)
        laugh=(math.sin(u*0.9)>0.3)
        char(c,'kid',kx,ky-74,s=1.6,t=t+1,sit=True,feet=[(-16+sw*6,44-max(0,sw)*14),(16-sw*6,44-max(0,-sw)*14)],
             hands=[(-24+math.sin(u*2.4)*2,-6),(24-math.sin(u*2.4)*2,-6)],look=-0.9,tilt=-6+math.sin(u*1.6)*3,mouth='laugh' if laugh else 'smile',eyes='happy' if laugh else 'open',face=1)
    cv.layer(people,1.0,sh=(8,12,10,0.4))
    cv.draw(lambda c:notes(c,u,1190,600,n=6,a=clamp((u-9.6)/1.0)),1.0)
    cv.draw(lambda c:petals(c,t,n=int(18+30*g),seed=4,wind=40+60*g,a=1),1.2)
    cv.draw(lambda c:petals(c,t*1.1,n=6,seed=9,wind=80*g,big=4,a=0.9),1.5)

def gma_rock(c,px,py,s,u,t,mouth='smile',eyes='open',fan=True,rate=1.25,amp=0.07,look=0.4,tilt0=0,hands=None,sitter=True,ang=None,fan_on_seat=False,fanang=None):
    if ang is None: ang=math.sin(u*rate)*amp
    B=rgb('#D8B26A'); BD=rgb('#B48C48')
    c.save(); c.translate(px,py); c.rotate(ang); c.scale(s,s)
    c.move_to(-130,4); c.curve_to(-60,30,60,30,130,0); stroke(c,BD,10)
    rrect(c,-70,-236,140,196,30); paper(c,B)
    for k in range(5): c.move_to(-60,-214+k*34); c.line_to(60,-214+k*34); stroke(c,BD,3,0.7)
    for xx in (-74,74): c.move_to(xx,-52); c.line_to(xx+(-10 if xx<0 else 10),10); stroke(c,BD,8)
    rrect(c,-86,-64,172,20,8); paper(c,B)
    if fan_on_seat: fan_prop(c,56,-64,-100,1.0)
    if fanang is None: fanang=-25+math.sin(u*2.6)*22
    if sitter: char(c,'gma',0,-56,s=1.0,t=t,sit=True,eyes=eyes,mouth=mouth,fan=fanang if fan else None,feet=[(-17,52),(17,52)],
         hands=hands or ([(-34,-20),(46+math.sin(u*2.6)*5,-84+math.cos(u*2.6)*3)] if fan else [(-30,-12),(30,-12)]),tilt=tilt0+math.sin(u*rate)*3,look=look)
    for xx in (-96,96): c.move_to(xx,-122); c.line_to(xx,-58); stroke(c,BD,8)
    c.move_to(-100,-122); c.line_to(-40,-122); stroke(c,BD,8); c.move_to(40,-122); c.line_to(100,-122); stroke(c,BD,8)
    c.restore()
def tint(cv,col,a=1.0):
    c=cv.ctx; c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*col[:3],a); c.paint(); c.restore()
def screen_glow(cv,x,y,r,col,a):
    glow(cv.ctx,x,y,r,col,a)
def line_chars(txt):
    for chs,s0,e0 in _M.LINES:
        if ''.join(ch for ch,_ in chs)==txt: return chs
    raise KeyError(txt)
def sepia_group_end(c,a=1.0,tone=rgb('#E8C9A0')):
    c.set_operator(cairo.OPERATOR_HSL_SATURATION); c.set_source_rgb(0.5,0.5,0.5); c.paint()
    c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgb(*tone[:3]); c.paint()
    c.set_operator(cairo.OPERATOR_OVER)
def sprig(c,x,y,s=1.0,rot=0.0,seed=2):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.move_to(0,0); c.curve_to(10,-40,-6,-80,6,-120); stroke(c,WOOD_D,4)
    R=random.Random(seed)
    for k in range(5):
        yy=-20-k*22; sd=1 if k%2 else -1
        ellipse(c,sd*22,yy,24,9,sd*0.5); paper(c,[LEAF,LEAF2][k%2])
    for k in range(4): osm_cluster(c,R.uniform(-8,8),-30-k*26,0.8,seed+k)
    c.restore()

# =============== SHOT 2 : old album, top-down (29.45 - 44.5) ===============
def _photo_front(c):
    w,h=560,400
    rrect(c,0,0,w+40,h+40,4); paper(c,rgb('#FBF6EC'),edge=0)
    c.save(); c.rectangle(20,20,w,h); c.clip(); c.push_group()
    sky(c,[rgb('#F6C98E'),rgb('#FCE2B0')],20,300,0,w+40)
    c.rectangle(20,300,w,200); fill(c,rgb('#CDB79A'))
    c.save(); c.translate(20,20); c.scale(0.42,0.42); facade(c,-100,1500,190,690); c.restore()
    Tree(seed=11,scale=0.5,nclus=12).draw(c,120,400,0)
    char(c,'gma',330,395,s=0.85,t=0,eyes='happy',fan=-20,hands=[(-45,-80),(40,-150)])
    char(c,'kid',450,395,s=0.85,t=0,eyes='happy',mouth='laugh',hands=[(-40,-120),(40,-120)])
    sepia_group_end(c); c.pop_group_to_source(); c.paint(); c.restore()
    c.rectangle(20,20,w,h); stroke(c,rgb('#D9CBB3'),2)
PHOTO=None
def get_photo():
    global PHOTO
    if PHOTO is None: PHOTO=bake(600,440,_photo_front,sh=(6,10,10,0.45),pad=40)
    return PHOTO

# ---------- album pages: different photos, time moving forward ----------
def _snap(c,scene,w=400,h=300):
    c.save(); c.rectangle(0,0,w,h); c.clip(); c.push_group(); scene(c,w,h)
    sepia_group_end(c); c.pop_group_to_source(); c.paint(); c.restore()
    c.rectangle(0,0,w,h); stroke(c,rgb('#D9CBB3'),2)
def _sc_baby(c,w,h):
    sky(c,[rgb('#F6D7A0'),rgb('#FCECC8')],0,h*0.75,0,w); c.rectangle(0,h*0.75,w,h); fill(c,rgb('#CDB79A'))
    Tree(seed=5,scale=0.42,nclus=10).draw(c,90,h*0.9,0)
    char(c,'gma',250,h*0.93,s=0.62,t=0,eyes='happy',mouth='smile',tilt=-8,look=-0.3,hands=[(-22,-84),(26,-92)])
    by=h*0.93-0.62*88
    ellipse(c,252,by,32,17,-0.25); paper(c,rgb('#F2E6D0')); circle(c,230,by-8,12); paper(c,SKIN)
    for dx in (-4,3): circle(c,229+dx,by-9,1.3); fill(c,INK)
    for hx,hy in ((-22,-84),(26,-92)): circle(c,250+hx*0.62,h*0.93+hy*0.62,17*0.48*0.62); paper(c,SKIN)
def _sc_snow(c,w,h):
    sky(c,[rgb('#B9C4D2'),rgb('#E6EAF0')],0,h*0.7,0,w); c.rectangle(0,h*0.7,w,h); fill(c,rgb('#F6F6F4'))
    circle(c,110,h*0.82,42); paper(c,(1,1,1)); circle(c,110,h*0.62,28); paper(c,(1,1,1))
    for dx in (-8,8): circle(c,110+dx,h*0.6,3); fill(c,INK)
    poly(c,[(110,h*0.63),(126,h*0.645),(110,h*0.655)]); fill(c,ORANGE)
    char(c,'gma',290,h*0.95,s=0.58,t=0,eyes='happy',hands=[(-40,-60),(30,-70)])
    char(c,'kid',200,h*0.95,s=0.58,t=0,eyes='happy',mouth='laugh',hands=[(-40,-110),(40,-70)])
    R=random.Random(3)
    for k in range(60): circle(c,R.uniform(0,w),R.uniform(0,h),R.uniform(1.5,3.5)); fill(c,(1,1,1),0.9)
def _sc_kite(c,w,h):
    sky(c,[rgb('#AFCFE6'),rgb('#EAF2F4')],0,h*0.7,0,w)
    c.move_to(0,h); c.line_to(0,h*0.72); c.curve_to(w*0.3,h*0.6,w*0.7,h*0.66,w,h*0.74); c.line_to(w,h); c.close_path(); fill(c,rgb('#A6B87A'))
    kite(c,320,70,0.3,0.45)
    char(c,'kid',170,h*0.95,s=0.62,t=0,eyes='happy',mouth='laugh',hands=[(-40,-60),(40,-130)])
    c.move_to(170+40*0.62,h*0.95-130*0.62); c.line_to(320,100); stroke(c,rgb('#6A3A22'),1.2)
    char(c,'gma',80,h*0.95,s=0.6,t=0,eyes='happy',look=0.5,hands=[(-30,-60),(36,-90)])
def _sc_melon(c,w,h):
    c.rectangle(0,0,w,h*0.62); fill(c,rgb('#E9DCC4')); lattice(c,250,30,110,90,lit=0)
    c.rectangle(0,h*0.62,w,h); fill(c,rgb('#CDB79A'))
    stool(c,120,h*0.93,0.8); char(c,'gma',120,h*0.93-38,s=0.62,t=0,sit=True,eyes='happy',fan=-30,hands=[(-30,-10),(50,-90)])
    char(c,'kid',260,h*0.95,s=0.66,t=0,eyes='happy',mouth='laugh',hands=[(-34,-60),(48,-108)])
    cx,cy=260+48*0.66,h*0.95-0.66*112
    c.save(); c.translate(cx,cy); c.rotate(0.5)
    c.move_to(-18,0); c.arc_negative(0,0,18,math.pi,0); c.close_path(); paper(c,rgb('#5E8E3A'))
    c.move_to(-15,0); c.arc_negative(0,0,15,math.pi,0); c.close_path(); fill(c,rgb('#E0473A'))
    for k in range(3): circle(c,-7+k*7,-6,1.4); fill(c,INK)
    c.restore(); circle(c,cx-2,cy+6,17*0.48*0.66); paper(c,SKIN)
def _sc_lantern(c,w,h):
    sky(c,[rgb('#2A2850'),rgb('#5A4A70')],0,h,0,w)
    c.move_to(0,40); c.curve_to(w*0.3,70,w*0.7,70,w,40); stroke(c,rgb('#3A2A22'),1.5)
    for k in range(6): lantern(c,30+k*70,62+math.sin(k*1.3)*6,0.4,0,ph=k,string=10)
    c.rectangle(0,h*0.8,w,h); fill(c,rgb('#4A3E52'))
    char(c,'gma',140,h*0.95,s=0.6,t=0,eyes='happy',hands=[(-30,-60),(44,-80)])
    char(c,'kid',250,h*0.95,s=0.68,t=0,eyes='happy',mouth='laugh',hands=[(-30,-60),(50,-100)])
    lantern(c,250+50*0.68,h*0.95-100*0.68+30,0.55,0,string=30); glow(c,250+34,h*0.95-38,60,rgb('#FF9A50'),0.5)
def _sc_school(c,w,h):
    sky(c,[rgb('#F2D7A8'),rgb('#FBEAD0')],0,h*0.7,0,w); c.rectangle(0,h*0.72,w,h); fill(c,rgb('#BFAF98'))
    c.rectangle(0,90,w,h*0.72-90); fill(c,rgb('#E6D8C0')); c.rectangle(260,120,110,h*0.72-120); fill(c,rgb('#7A4A2E'))
    _M.text_at(c,'小学',315,110,20,'lyric',a=0.9)
    char(c,'gma',110,h*0.95,s=0.6,t=0,eyes='happy',hands=[(-30,-60),(40,-140)])
    kx=200; rrect(c,kx-22,h*0.95-0.72*140,44,50,8); paper(c,rgb('#C8402F'))
    char(c,'kid',kx,h*0.95,s=0.72,t=0,eyes='happy',mouth='laugh',hands=[(-40,-60),(44,-130)])
PAGE_SCENES=[('一九九二·夏',_sc_baby,-0.05),('一九九三·冬',_sc_snow,0.04),('一九九五·春',_sc_kite,0.03),('一九九六·夏',_sc_melon,-0.04),
             ('一九九七·秋',_sc_lantern,-0.03),('一九九八·春',_sc_school,0.05)]
def _page_base(c):
    rrect(c,0,0,600,750,6); paper(c,rgb('#F4EAD6'),edge=0)
def _page_photo(c,idx):
    _page_base(c)
    date,scene,rot=PAGE_SCENES[idx]
    c.save(); c.translate(300,330); c.rotate(rot)
    rrect(c,-226,-180,452,380,4); paper(c,rgb('#FBF6EC'),edge=0)
    c.save(); c.translate(-200,-155); _snap(c,scene); c.restore()
    for (tx,ty,tr) in ((-210,-176,-0.6),(210,-176,0.6)):
        c.save(); c.translate(tx,ty); c.rotate(tr); c.rectangle(-36,-12,72,24); fill(c,rgb('#E8D9B4'),0.85); c.restore()
    c.restore()
    for k,ch in enumerate(date):
        put(c,_M.glyph(ch,40,'ink'),300-(len(date)-1)*23+k*46-24,590-24+math.sin(k*1.9)*3,rot=math.sin(k*2.1)*0.06)
    sprig(c,520,700,0.7,-0.4,seed=idx+3) if idx%2 else None
def _page_ticket(c):
    _page_base(c)
    sprig(c,210,595,1.6,-0.35)
    c.save(); c.translate(370,195); c.rotate(0.08); rrect(c,-80,-46,160,92,6); paper(c,rgb('#E9D3B0'))
    _M.text_at(c,'一九九八·秋',0,0,24,'lyric',a=0.9); c.restore()
def _page_blank(c):
    _page_base(c)
    for (x,y) in ((300-264,355-194),(300+264,355-194),(300-264,355+194),(300+264,355+194)):
        poly(c,[(x-14,y-14),(x+14,y-14),(x,y)] if False else [(x,y),(x+(18 if x<300 else -18),y),(x,y+(18 if y<355 else -18))]); fill(c,rgb('#5A2E26'),0.8)
def page_surf(side,k):
    def mk():
        if side=='L': fn=(lambda c:_page_photo(c,2*k)) if k<3 else _page_ticket
        else: fn=(lambda c:_page_photo(c,2*k+1)) if k<3 else _page_blank
        return bake(600,750,fn,sh=None,pad=0)
    return cached(('pg',side,k),mk)
FLIPS=((0.4,1.6),(1.7,2.7),(2.8,3.6))
@shot(29.45,44.5,xf=0.8)
def s_album(cv,t,u):
    global PHOTO
    if PHOTO is None: PHOTO=bake(600,440,_photo_front,sh=(6,10,10,0.45),pad=40)
    z=lerp(1.0,1.08,eio(seg(u,0,3.5)))*lerp(1,1.55,eio(seg(u,3.6,6.4)))*lerp(1,1.12,eio(seg(u,7,12)))*lerp(1,2.4,eio(seg(u,13.3,15.1))**2)
    cv.cam=(lerp(0,60,eio(seg(u,3.6,6.4))),lerp(0,-20,eio(seg(u,3.6,6.4))),z)
    def table(c):
        c.rectangle(-500,-400,W+1000,H+800); fill(c,rgb('#8E5E3A'))
        for k in range(-20,70):
            y=-300+k*26; c.move_to(-500,y)
            for x in range(-500,W+520,40): c.line_to(x,y+math.sin(x*0.004+k*0.7)*8+math.sin(x*0.013+k)*3)
            stroke(c,rgb('#7A4E2E') if k%3 else rgb('#A06C44'),2.5,0.55)
        # tea cup with steam
        circle(c,1700,220,78); paper(c,rgb('#F2EEE4')); circle(c,1700,220,60); fill(c,rgb('#B98A3A')); circle(c,1700,220,50); fill(c,rgb('#C99A4A'))
        for k in range(3):
            c.move_to(1680+k*20,200)
            for q in range(1,12): c.line_to(1680+k*20+math.sin(u*2+q*0.6+k)*10,200-q*14)
            stroke(c,(1,1,1),5,0.18)
        # glasses
        for xx in (180,290): circle(c,xx,900,52); stroke(c,rgb('#3A2A22'),6)
        c.move_to(232,900); c.curve_to(240,885,250,885,238,900); stroke(c,rgb('#3A2A22'),5)
    cv.draw(table,0.9)
    def album(c):
        rrect(c,330,150,1260,780,14); paper(c,rgb('#5A2E26'))
        rrect(c,350,165,600,750,6); paper(c,rgb('#F4EAD6'),edge=0)
        rrect(c,970,165,600,750,6); paper(c,rgb('#F4EAD6'),edge=0)
        lingrad(c,920,0,1000,0,[(0,(0,0,0,0)),(0.5,(0.3,0.15,0.05,0.35)),(1,(0,0,0,0))]); c.rectangle(920,165,80,750); c.fill()
        done=sum(1 for a0,a1 in FLIPS if u>=a1); act=any(a0<u<a1 for a0,a1 in FLIPS)
        put(c,page_surf('L',done),350,165)
        put(c,page_surf('R',done+1 if act else done),970,165)
        lingrad(c,920,0,1000,0,[(0,(0,0,0,0)),(0.5,(0.3,0.15,0.05,0.35)),(1,(0,0,0,0))]); c.rectangle(920,165,80,750); c.fill()
    # flipping pages (0.6-1.8, 1.9-2.9)
    cv.layer(album,1.0,sh=(10,16,16,0.45))
    def flips(c):
        for j,(a0,a1) in enumerate(FLIPS):
            p=seg(u,a0,a1)
            if 0<p<1:
                th=eio(p)*math.pi; cs=math.cos(th); lift=math.sin(th)
                c.save()
                c.translate(0,540); c.scale(1,1+0.035*lift); c.translate(0,-540)
                if cs>0:
                    c.translate(970,165); c.scale(max(cs,0.01),1); put(c,page_surf('R',j),0,0)
                else:
                    c.translate(950-600*abs(cs),165); c.scale(max(abs(cs),0.01),1); put(c,page_surf('L',j+1),0,0)
                rrect(c,0,0,600,750,6); fill(c,(0.25,0.15,0.05),0.35*(1-abs(cs)))
                c.restore()
    # photo: lift + flip
    lift=eio(seg(u,3.6,4.6)); fl=eio(seg(u,4.4,5.6))
    def photo(c):
        x=lerp(1270,1150,lift); y=lerp(520,500,lift); sc=lerp(0.88,1.12,lift); rot=lerp(-0.04,0.02,lift)
        cs=math.cos(fl*math.pi)
        c.save(); c.translate(x,y); c.rotate(rot); c.scale(sc*max(abs(cs),0.02),sc)
        if cs>=0:
            put(c,PHOTO,-300,-220)
        else:
            rrect(c,-300,-220,600,440,4); paper(c,rgb('#F1E6D0'),edge=0)
            for k in range(6): c.move_to(-260,-120+k*58); c.line_to(260,-120+k*58); stroke(c,rgb('#D8C4A4'),1.5,0.7)
            # handwriting synced with lyrics
            rows=[('孩子',line_chars('孩子走累了别怕')[:2],-130),('走累了别怕',line_chars('孩子走累了别怕')[2:],-40),('等桂花开了',line_chars('等桂花开了就回家')[:5],50),('就回家',line_chars('等桂花开了就回家')[5:],140)]
            for ri,(txt,chs,yy) in enumerate(rows):
                x0=-230 if ri==0 else -190
                for k,(ch,ts) in enumerate(chs):
                    p=seg(t,ts-0.1,ts+0.35)
                    if p<=0: continue
                    b=_M.glyph(ch,58,'ink')
                    put(c,b,x0+k*66-35,yy-35+math.sin(k*1.7+ri)*4,rot=math.sin(k*2.3+ri)*0.06,op=p,sc=lerp(1.3,1,eout(p)),ax=35,ay=35)
            if t>40.5:
                p=seg(t,41.6,42.2); c.save(); c.translate(200,165); c.rotate(-0.1); c.scale(lerp(1.8,1,eob(p)),lerp(1.8,1,eob(p)))
                rrect(c,-26,-26,52,52,6); fill(c,rgb('#B8322A'),0.85*p); put(c,_M.glyph('婆',34,'seal'),-20,-20,op=p); c.restore()
        c.restore()
    if u<3.7:
        if u>=FLIPS[2][0]: cv.layer(photo,1.0,sh=(8,12,10,0.45))
        cv.layer(flips,1.0,sh=(8,10,12,0.35))
    else: cv.layer(photo,1.0,sh=(int(8+20*lift),int(12+26*lift),int(10+18*lift),0.45))
    if 4.3<u<6: screen_glow(cv,1150,500,500,rgb('#FFE4A0'),0.35*math.sin(seg(u,4.3,6)*math.pi))
    cv.draw(lambda c:petals(c,t,n=10,seed=21,wind=15,vy=(20,40),a=0.9),1.2)
    if u>13: screen_glow(cv,W/2,H/2,1100,rgb('#FFE9B8'),0.9*eio(seg(u,13.2,15.1)))

# =============== SHOT 3 : catching light under the tree (44.5 - 52.0) ===============
JUMPS=[(45.0,700,-330),(46.2,1000,-360),(47.3,1260,-320)]
def kid_x(t): return lerp(250,1250,eio(seg(t,44.6,48.0)))
def jar(c,x,y,n,t,s=1.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    glow(c,0,0,60+n*30,rgb('#FFD27A'),0.25+0.18*n)
    rrect(c,-24,-30,48,58,14); fill(c,rgb('#DDEFF2'),0.45); rrect(c,-24,-30,48,58,14); stroke(c,(1,1,1),2.5,0.8)
    rrect(c,-18,-40,36,12,4); paper(c,rgb('#B07A46'))
    R=random.Random(1)
    for k in range(n*3):
        ph=R.uniform(0,6.28); circle(c,R.uniform(-14,14)+math.sin(t*2+ph)*4,R.uniform(-18,18)+math.cos(t*1.7+ph)*4,4); fill(c,rgb('#FFF0B0'),0.95)
    c.restore()
T3=Tree(seed=11,scale=1.5,nclus=22)
@shot(52.0-7.5,52.0,xf=0.6)
def s_catch(cv,t,u):
    kx=kid_x(t); gy=900
    cv.cam=(clamp(kx-900,-200,420)*0.9,0,lerp(1.0,1.18,eio(seg(t,48.4,52))))
    def bg(c):
        sky(c,[rgb('#F7C27E'),rgb('#FBDDA2'),rgb('#FCEBC8')],-400,600)
        sun(c,500,180,80,a=0.9)
        c.rectangle(-900,640,W+2000,600); paper(c,rgb('#D4BE9C'))
    cv.draw(bg,0.4)
    cv.layer(lambda c:facade(c,-300,W+800,230,700),0.65,sh=(6,10,12,0.3))
    cv.layer(lambda c:T3.draw(c,820,930,t,wind=1.4),0.85,sh=(10,14,14,0.4))
    # god rays
    def rays(c):
        for k in range(6):
            a0=0.3+k*0.17+math.sin(t*0.3+k)*0.02
            c.move_to(500,180); c.line_to(500+math.cos(a0)*2400,180+math.sin(a0)*2400); c.line_to(500+math.cos(a0+0.05)*2400,180+math.sin(a0+0.05)*2400); c.close_path()
            c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(1,0.85,0.5,0.06); c.fill(); c.restore()
    cv.draw(rays,0.5)
    def people(c):
        # bench + grandma
        gx=1560
        rrect(c,gx-120,gy-100,240,24,8); paper(c,STONE); 
        for xx in (gx-90,gx+70): rrect(c,xx,gy-80,22,80,4); paper(c,rgb('#9C9286'))
        lean=-14*eio(seg(t,48.8,49.8))*(1-eio(seg(t,51.0,51.8)))
        char(c,'gma',gx,gy-96,s=1.45,t=t,sit=True,eyes='happy' if t>49.5 else 'open',mouth='laugh' if t>50.3 else 'smile',
             tilt=lean,look=-0.8,hands=[(-34,-10),(34,-10)])
        # kid
        jh=0; reach=0
        for tj,ox,oy in JUMPS:
            q=seg(t,tj,tj+0.62)
            if 0<q<1: jh=max(jh,125*4*q*(1-q)); reach=max(reach,math.sin(q*math.pi))
        running=t<48.05
        ph=kx/34.0
        n_in=sum(1 for tj,_,_ in JUMPS if t>tj+0.75)
        give=seg(t,48.6,49.8)*(1-seg(t,50.4,51.2))
        if running:
            # hold the jar clearly in front of the chest, lifting it up-forward on each jump
            hands=[(-12+8*reach,-62-44*reach),(22+10*reach,-62-44*reach)]
            char(c,'kid',kx,gy,s=1.5,t=t,dist=kx if jh==0 else None,feet=None if jh==0 else [(-14,-18),(16,-24)],bob=-jh,mouth='laugh',eyes='happy' if jh>0 else 'open',hands=hands,
                 hold=lambda c,x,y:jar(c,x,y-14,n_in,t,0.9),wind=1.0,look=0.3)
        else:
            hx=lerp(20,62,give); hy=lerp(-60,-142,give)
            char(c,'kid',kx,gy,s=1.5,t=t,mouth='laugh' if t>50.2 else 'smile',eyes='happy' if t>50.2 else 'open',
                 hands=[(-26,-58),(hx,hy)],look=0.6,tilt=4*give,bob=-8*give)
            jar(c,kx-26*1.5,gy-58*1.5-8*give-10,3,t,0.9)
            if t<50.3: sprig(c,kx+hx*1.5,gy+hy*1.5,0.45,0.5+0.2*give,seed=5)
        if t>50.1:
            # flower in grandma hair (approx head-left)
            hxw=gx-1.45*30+lean*1.2; hyw=gy-96-1.45*120
            sprig(c,hxw,hyw,0.42,-0.9,seed=5)
    cv.layer(people,1.0,sh=(8,12,10,0.42))
    def orbs(c):
        for tj,ox,oy in JUMPS:
            q=seg(t,tj+0.3,tj+0.75)
            if q>=1: continue
            bx,by=ox+math.sin(t*1.3+ox)*20,gy+oy+math.sin(t*2+ox)*14
            jx,jy=kx,gy-100
            x,y=lerp(bx,jx,eio(q)),lerp(by,jy,eio(q)); r=lerp(26,8,q)
            glow(c,x,y,r*7,rgb('#FFC24A'),0.75); glow(c,x,y,r*2.5,rgb('#FFF0C0'),0.8); circle(c,x,y,r); fill(c,rgb('#FFF8E0'))
            for k in range(4): an=t*2+k*1.57; circle(c,x+math.cos(an)*r*1.8,y+math.sin(an)*r*1.8,3); fill(c,rgb('#FFF0B0'),0.9)
        motes(c,t,n=26,seed=31,region=(0,W+600,200,900),a=0.9)
    cv.draw(orbs,1.0)
    cv.draw(lambda c:petals(c,t,n=26,seed=12,wind=30),1.25)
    if t>49.9: cv.draw(lambda c:[glow(c,1560-40+math.cos(t*3+k)*60*seg(t,50,51),900-96-170+math.sin(t*3+k)*60*seg(t,50,51),40,rgb('#FFE08A'),0.6*(1-seg(t,50.4,51.6))) for k in range(5)],1.0)

# =============== SHOT 4 : old alley at dusk, hand in hand (52.0 - 58.6) ===============
ALLEY=[]
_R=random.Random(77)
xx=-300
while xx<4200:
    w=_R.uniform(380,520); ALLEY.append((xx,w,_R.uniform(280,420),_R.random())); xx+=w+_R.uniform(-10,20)
def alley_houses(c,t,lightx,lit_all=0.0,night=0.0):
    for k,(x,w,h,r) in enumerate(ALLEY):
        base=820; top=base-h
        c.rectangle(x,top,w,h); paper(c,mix(rgb('#E8D9C0'),rgb('#D6C3A6'),r))
        c.rectangle(x,base-50,w,50); paper(c,rgb('#9A9088'))
        roof(c,x+30,x+w-30,top,70,overhang=34,curl=16)
        # windows
        nwin=2 if w>430 else 1
        for j in range(nwin):
            wx=x+w*(0.18+j*0.42) if nwin==2 else x+w*0.25; ww=w*0.24 if nwin==2 else w*0.3
            wxc=wx+ww/2; lit=max(lit_all,clamp((lightx-wxc+60)/160))
            lattice(c,wx,top+70,ww,120,lit=lit)
        if r>0.5:
            dx=x+w*0.72; rrect(c,dx,base-230,90,180,4); paper(c,rgb('#7A3A2A'))
        if k%2==0: lantern(c,x+w-20,top+30,0.85,t,ph=k,lit=max(lit_all,clamp((lightx-x-w)/200)))
@shot(58.6-6.6,58.6,xf=0.7)
def s_alley(cv,t,u):
    p=u/6.6; mx=lerp(500,1700,p)
    cv.cam=(mx-900,0,1.08)
    def bg(c):
        sky(c,[rgb('#4E4A7E'),rgb('#A2708E'),rgb('#F0A070'),rgb('#FBCB8C')],-300,700)
        sun(c,1300,560,90,a=0.9)
        ridge(c,520,70,13,rgb('#8A6A8A'),freq=0.004)
    cv.draw(bg,0.2)
    def far(c):
        R=random.Random(9)
        for k in range(20):
            x=-600+k*200; h=R.uniform(150,260); c.rectangle(x,700-h,190,h+300); paper(c,rgb('#7A5A72'))
            roof(c,x+20,x+170,700-h,36,col=rgb('#5A4060'),overhang=16,curl=8)
            lattice(c,x+70,700-h+26,50,36,lit=clamp((u-k*0.25)/1.2),col=rgb('#5A4060'))
    cv.layer(far,0.5,sh=(0,6,8,0.3))
    cv.layer(lambda c:alley_houses(c,t,mx+160),0.85,sh=(6,10,12,0.4))
    def road(c):
        c.rectangle(-900,820,6000,400); paper(c,rgb('#A79A8A'))
        for row in range(5):
            y=830+row*40+row*row*6
            for x in range(-900+(row%2)*60,5200,120): rrect(c,x,y,112,34+row*6,6); paper(c,mix(rgb('#B6A896'),rgb('#9A8C7C'),((x//120+row)%3)/3),edge=0.25)
    cv.layer(road,1.0,sh=(0,3,4,0.2))
    def people(c):
        ph=mx/42; s1=1.55; s2=1.25
        gxp=mx+70; kxp=mx-70; gy=960
        # joined hand point
        P=(mx+0,gy-150)
        gl=((P[0]-gxp)/s1,(P[1]-gy)/s1); kl=((P[0]-kxp)/s2,(P[1]-gy)/s2)
        char(c,'gma',gxp,gy,s=s1,t=t,dist=mx,hands=[gl,(36+math.sin(ph)*10,-56-abs(math.sin(ph))*4)],look=-0.5,mouth='smile',bob=0)
        char(c,'kid',kxp,gy,s=s2,t=t+2,dist=mx,hands=[(-28+math.sin(ph*1.4)*8,-42-abs(math.sin(ph*1.4))*4),kl],look=0.8,mouth='laugh' if math.sin(u*0.8)>0.2 else 'smile',bob=0,wind=0.6)
    cv.layer(people,1.0,sh=(8,12,10,0.4))
    # cat on wall
    def cat(c):
        x,y=2350,ALLEY and 820-ALLEY[5][2]-60
        c.save(); c.translate(x,y)
        ellipse(c,0,0,40,26); fill(c,rgb('#2E2630')); circle(c,34,-24,20); fill(c,rgb('#2E2630'))
        for sx in (24,44): c.move_to(sx-8,-36); c.line_to(sx,-56); c.line_to(sx+8,-36); c.close_path(); fill(c,rgb('#2E2630'))
        c.move_to(-36,6); c.curve_to(-80,10,-90,-30+math.sin(t*2)*18,-70,-60+math.sin(t*2)*20); stroke(c,rgb('#2E2630'),9)
        for ex in (28,42): circle(c,ex,-26,3.5); fill(c,rgb('#F6D36A'))
        c.restore()
    cv.layer(cat,0.85,sh=(4,6,6,0.3))
    cv.draw(lambda c:leaves(c,t,n=10,seed=5,wind=40),1.3)

# =============== SHOT 5 : night courtyard lullaby (58.6 - 72.6) ===============
@shot(58.6,72.6,xf=1.0)
def s_lullaby(cv,t,u):
    zin=eio(seg(u,0,7)); zout=eio(seg(u,9.6,14))
    cv.cam=(lerp(lerp(120,200,zin),0,zout),lerp(lerp(40,120,zin),-420,zout),lerp(lerp(1.1,1.55,zin),1.0,zout))
    def bg(c):
        sky(c,[rgb('#0E1230'),rgb('#232A5A'),rgb('#3E3E74')],-900,600)
        starfield(c,t,n=140,seed=3,y1=500,a=1,x0=-800,x1=W+800)
        moon(c,1500,lerp(330,-120,eio(seg(u,0,14))),70)
    cv.draw(bg,0.3)
    def house(c):
        facade(c,-300,W+300,190,690)
        dx=W/2-110; rrect(c,dx-18,330,256,370,6); paper(c,rgb('#7A3A2A'))
        c.rectangle(dx,350,220,340); fill(c,rgb('#FFB860'))
        curtain(c,dx+6,352,208,320,t,gust=0.15)
        lattice(c,170,350,240,200,lit=1); lattice(c,W-410,350,240,200,lit=1)
        c.rectangle(-900,690,W+1800,700); paper(c,rgb('#CDB79A'))
    cv.layer(house,0.75,sh=(6,10,12,0.38))
    cv.layer(lambda c:T1.draw(c,330,880,t,wind=0.6),0.9,sh=(10,14,14,0.4))
    def people(c):
        sing='sing' if math.sin(u*4.5)>-0.5 else 'smile'
        gma_rock(c,1120,905,1.5,u,t,mouth=sing,eyes='closed',fan=False,rate=0.9,amp=0.05,look=0.6,tilt0=6,hands=[(30,-10),(46,-30)])
        kx,ky=1300,925; stool(c,kx,ky,1.5)
        char(c,'kid',kx,ky-70,s=1.5,t=t,sit=True,eyes='closed',mouth='smile',tilt=-28,look=-1,hands=[(-30,-20),(-10,-30)],breath=True)
    cv.layer(people,1.0,sh=(8,12,10,0.4))
    tint(cv,rgb('#6F7DB8'))
    def lights(c):
        for x in (290,1630): glow(c,x,450,260,rgb('#FFB050'),0.35)
        glow(c,W/2,520,300,rgb('#FFB050'),0.3)
        glow(c,1200,700,420,rgb('#FFC070'),0.18)
        moon(c,1500,lerp(330,-120,eio(seg(u,0,14))),70,a=0.0)
        notes(c,u,1180,620,n=7,col=rgb('#FFE08A'),a=clamp(u/1.0))
        motes(c,t,n=34,seed=8,col=rgb('#D8FF8A'),region=(-200,W+200,300,950),vy=(-25,-5),size=(4,10))
    cv.draw(lights,1.0)
    cv.draw(lambda c:petals(c,t,n=12,seed=40,wind=10,vy=(25,45),a=0.8),1.2)

CAPS.extend([(74.2,80.0,'那年秋天　落日走得很慢',W/2,170,46),(89.5,96.0,'后来　时光走得很快',W/2,170,46)])
def kite(c,x,y,t,s=1.0):
    c.save(); c.translate(x,y); c.rotate(math.sin(t*1.3)*0.15); c.scale(s,s)
    poly(c,[(0,-70),(48,0),(0,90),(-48,0)]); paper(c,rgb('#C8402F'))
    poly(c,[(0,-70),(48,0),(0,0)]); fill(c,rgb('#F6B72E')); poly(c,[(0,0),(-48,0),(0,90)]); fill(c,rgb('#F6B72E'))
    c.move_to(0,-70); c.line_to(0,90); c.move_to(-48,0); c.line_to(48,0); stroke(c,rgb('#6A3A22'),2.5)
    c.move_to(0,90)
    for k in range(1,9): c.line_to(math.sin(t*3+k*0.8)*18*k/8,90+k*26)
    stroke(c,rgb('#6A3A22'),2)
    for k in (2,4,6,8):
        bx,by=math.sin(t*3+k*0.8)*18*k/8,90+k*26
        poly(c,[(bx-12,by-7),(bx,by),(bx-12,by+7)]); fill(c,rgb('#F08A2E')); poly(c,[(bx+12,by-7),(bx,by),(bx+12,by+7)]); fill(c,rgb('#F08A2E'))
    c.restore()
def grass(c,t,x0,x1,y,h=40,col=rgb('#7A6A3A'),seed=1,wind=1.0,step=9):
    R=random.Random(seed); x=x0
    while x<x1:
        hh=h*R.uniform(0.5,1.2); sw=math.sin(t*1.6+x*0.01)*8*wind+wind*6
        c.move_to(x-3,y); qto(c,x+sw*0.3,y-hh*0.6,x+sw,y-hh); qto(c,x+sw*0.3+2,y-hh*0.6,x+3,y); fill(c,col)
        x+=step*R.uniform(0.6,1.4)
def hill_path(x): return 860-60*math.sin(x*0.0016+0.5)-30*math.sin(x*0.004)
SUNSET=[rgb('#4A3A6E'),rgb('#B4607A'),rgb('#F08A5E'),rgb('#FFC27A'),rgb('#FFE2A6')]
# =============== SHOT 6 : kite on the autumn hills (72.6 - 80.6) ===============
@shot(72.6,80.6,xf=0.9)
def s_kite(cv,t,u):
    kx=lerp(350,1250,eio(seg(u,0.4,7.6))); gxp=lerp(80,900,eio(seg(u,0.0,8)))
    cv.cam=(lerp(-120,240,eio(seg(u,0,8))),lerp(-60,0,eio(seg(u,0,5))),1.04)
    def bg(c):
        sky(c,SUNSET,-500,760); sun(c,1350,lerp(470,520,seg(u,0,8)),95)
        for k,(x,y,s2) in enumerate([(200,160,1.3),(900,80,1.0),(1600,200,1.2)]): cloud(c,x+u*10,y,s2,col=rgb('#FFD2B0'),a=0.7)
    cv.draw(bg,0.1)
    cv.draw(lambda c:geese(c,u,-100,240,0.9,v=60),0.2)
    cols=[rgb('#C97C8A'),rgb('#A9637E'),rgb('#86506E'),rgb('#6A4060')]
    for i,cc in enumerate(cols):
        cv.layer(lambda c,i=i,cc=cc:ridge(c,560+i*60,110-i*15,20+i,cc,freq=0.003+i*0.0008,peaky=(i<2)),0.25+i*0.15,sh=(0,4,8,0.25))
        if i==1: cv.draw(lambda c:[c.rectangle(-900,600,W+2400,40),fill(c,rgb('#FFD8B0'),0.25)],0.4)
    def hill(c):
        c.move_to(-900,H+600)
        for x in range(-900,3600,20): c.line_to(x,hill_path(x))
        c.line_to(3600,H+600); c.close_path(); paper(c,rgb('#B88A3E'))
        grass(c,t,-900,3600,0,0) if False else None
        for x in range(-900,3600,9):
            pass
        # persimmon tree
        tx=1700; ty=hill_path(tx)
        c.move_to(tx-14,ty); c.curve_to(tx-10,ty-120,tx+20,ty-200,tx+10,ty-300); c.line_to(tx+30,ty-300); c.curve_to(tx+40,ty-200,tx+14,ty-110,tx+16,ty); c.close_path(); paper(c,WOOD_D)
        for k,(bx,by,ln) in enumerate([(-1,-200,170),(1,-240,150),(-1,-280,120),(1,-170,110)]):
            sw=math.sin(t*1.2+k)*4
            c.move_to(tx+15,ty+by); qto(c,tx+15+bx*ln*0.5,ty+by-40,tx+15+bx*ln,ty+by-70+sw); stroke(c,WOOD_D,7)
            for q in range(4):
                fx=tx+15+bx*ln*(0.5+q*0.15); fy=ty+by-50-q*6+sw+14
                c.move_to(fx,fy-14); c.line_to(fx,fy-6); stroke(c,WOOD_D,2)
                circle(c,fx,fy,12); paper(c,rgb('#F07A2A')); ellipse(c,fx,fy-11,7,3); fill(c,LEAF3)
    cv.layer(hill,0.9,sh=(0,6,10,0.3))
    def fgrass(c):
        R=random.Random(4)
        for x in range(-900,3600,11):
            y=hill_path(x)+6; hh=R.uniform(18,46); sw=math.sin(t*1.8+x*0.012)*7+5
            c.move_to(x-3,y); qto(c,x+sw*0.3,y-hh*0.6,x+sw,y-hh); qto(c,x+sw*0.3+2,y-hh*0.6,x+3,y); fill(c,R.choice([rgb('#9A7030'),rgb('#C89A48'),rgb('#AA7E36')]))
    def people(c):
        ph=kx/30
        ky=hill_path(kx)
        hand=(-44,-106)  # left hand raised back toward the kite trailing up-left
        char(c,'kid',kx,ky,s=1.25,t=t,dist=kx,hands=[hand,(32+math.sin(ph)*10,-48-abs(math.sin(ph))*4)],mouth='laugh',eyes='happy',look=-0.6,wind=1.2,bob=0)
        hx,hy=kx+hand[0]*1.25,ky+hand[1]*1.25
        kxk,kyk=kx-330+math.sin(t*0.9)*40,ky-560+math.sin(t*1.3)*30
        c.move_to(hx,hy); c.curve_to(hx-80,hy-60,kxk+60,kyk+160,kxk,kyk+40); stroke(c,rgb('#FFF4DE'),1.6,0.9)
        kite(c,kxk,kyk,t,0.9)
        gy=hill_path(gxp)
        char(c,'gma',gxp,gy,s=1.3,t=t,dist=gxp,look=0.6,mouth='smile',eyes='happy',fan=-30+math.sin(t*2)*10,hands=[(-34+math.sin(gxp/26)*8,-58),(44,-108)],bob=0)
    cv.layer(people,1.0,sh=(6,10,10,0.35))
    cv.draw(fgrass,1.0)
    cv.draw(lambda c:glow(c,1350,500,1100,rgb('#FF9A50'),0.18),0.1)
    cv.draw(lambda c:leaves(c,t,n=12,seed=17,wind=60),1.3)

# =============== SHOT 6b : sitting on the hill watching the sunset (80.6 - 87.8) ===============
def hill_y(x): return 880-40*math.cos((x-W/2)*0.0016)  # sunset ridge line (crest y=840 at W/2)
def _zone_dist(x,a,b): return max(a-x,0,x-b)          # 0 inside [a,b], distance outside
KITE_X=W/2+300
@shot(80.6,87.8,xf=1.0)
def s_sunset(cv,t,u):
    cv.cam=(0,lerp(40,-10,eio(seg(u,0,7.2))),lerp(1.0,1.12,eio(seg(u,0,7.2))))
    sy=lerp(470,560,seg(u,0,7.2))
    def bg(c):
        sky(c,SUNSET,-500,800); glow(c,W/2,sy,900,rgb('#FF9A50'),0.35); sun(c,W/2,sy,170)
        for k in range(4): c.rectangle(-900,sy-80+k*36-k*k*2,W+1800,6+k*2); fill(c,rgb('#FFC88A'),0.35)
    cv.draw(bg,0.1)
    cv.draw(lambda c:geese(c,u,-200,320,1.2,v=95),0.2)
    cols=[rgb('#B66A80'),rgb('#924F70'),rgb('#6E3A5E')]
    for i,cc in enumerate(cols):
        cv.layer(lambda c,i=i,cc=cc:ridge(c,640+i*70,90-i*10,31+i,cc,freq=0.003+i*0.001,peaky=(i==0)),0.25+i*0.2,sh=(0,4,8,0.25))
        cv.draw(lambda c,i=i:[c.rectangle(-900,670+i*70,W+1800,30),fill(c,rgb('#FFC8A0'),0.18)],0.3+i*0.2)
    def hill(c):
        c.move_to(-900,H+600)
        for x in range(-900,W+900,20): c.line_to(x,hill_y(x))
        c.line_to(W+900,H+600); c.close_path(); paper(c,rgb('#4A2A3A'))
    cv.layer(hill,1.0,sh=(0,0,0,0))
    def people(c):
        lean=eio(seg(u,2.5,4.5))
        # seated right on the ridge line (hem tucks just under the grass base); kid edges over to rest on gma's shoulder
        gx=W/2+70-6*lean; kx=W/2-52+9*lean
        char(c,'gma',gx,hill_y(gx)-4,s=1.35,t=t,sit=True,back=True,tilt=-4*lean)
        char(c,'kid',kx,hill_y(kx)-3,s=1.15,t=t,sit=True,back=True,tilt=15*lean,bob=0)
        # kite laid down on the grass, tail trailing gently downhill (static: it is resting, not flying)
        c.save(); c.translate(KITE_X,hill_y(KITE_X)-16); c.rotate(math.radians(-80)); kite(c,0,0,0.0,0.55); c.restore()
    cv.layer(people,1.0,sh=(0,0,0,0))
    tint(cv,rgb('#FFE6D0'))
    def rim(c):
        R=random.Random(6)
        for x in range(-900,W+900,10):
            y=hill_y(x)+5; hh=R.uniform(16,40); sw=math.sin(t*1.6+x*0.01)*6+4
            # only soft 6-14px tufts brush the seat/hem and the kite; full blades fade back in 60px outside
            k=min(_zone_dist(x,W/2-140,W/2+170),_zone_dist(x,KITE_X-60,KITE_X+190))
            if k<60:
                f=ease(k/60); hh=lerp(6+(hh-16)/3,hh,f); sw*=lerp(0.5,1.0,f)
            c.move_to(x-3,y); qto(c,x+sw*0.3,y-hh*0.6,x+sw,y-hh); qto(c,x+sw*0.3+2,y-hh*0.6,x+3,y); fill(c,rgb('#3A2030'))
        motes(c,t,n=20,seed=3,col=rgb('#FFD08A'),region=(0,W,400,900),a=0.6)
    cv.draw(rim,1.0)

# =============== SHOT 7 : river of time (87.8 - 103.2) ===============
def tspeed(u): return 1+4*eio(seg(u,7,14.5))**2
def tdist(u):  # integral of speed (numeric, cheap)
    n=60; s=0; d=u/n
    for k in range(n): s+=tspeed((k+0.5)*d)*d
    return s
def paper_boat(c,x,y,s,t,inner=None):
    c.save(); c.translate(x,y); c.rotate(math.sin(t*1.4)*0.04); c.scale(s,s)
    poly(c,[(-40,-120),(0,-10),(40,-120)]); paper(c,rgb('#EDE6D8'))
    poly(c,[(0,-150),(-30,-20),(30,-20)]); paper(c,rgb('#FBF8F0'))
    if inner: inner(c)
    poly(c,[(-150,-40),(150,-40),(100,20),(-100,20)]); paper(c,rgb('#F6F1E6'))
    poly(c,[(-150,-40),(-60,-40),(-100,20)]); fill(c,rgb('#E2D9C8'))
    poly(c,[(150,-40),(60,-40),(100,20)]); fill(c,rgb('#E2D9C8'))
    c.restore()
@shot(87.8,103.2,xf=0.8)
def s_river(cv,t,u):
    d=tdist(u)
    cv.cam=(lerp(-60,60,seg(u,0,15)),lerp(-40,30,eio(seg(u,0,10))),lerp(1.05,1.0,seg(u,0,15)))
    HZ=560
    def bg(c):
        sky(c,[rgb('#0A0E2A'),rgb('#1C2350'),rgb('#3A3A70')],-600,HZ)
        starfield(c,t,n=170,seed=11,y1=HZ-20,x0=-700,x1=W+700)
        moon(c,1450,180,60)
        # streaking stars when time accelerates
        sp=tspeed(u)
        if sp>1.3:
            R=random.Random(4)
            for k in range(40):
                x=(R.uniform(-800,W+800)-d*40*R.uniform(0.5,1.5))%(W+1600)-800; y=R.uniform(-400,HZ-40)
                c.move_to(x,y); c.line_to(x+sp*40,y); stroke(c,rgb('#FFF0C0'),2.5,0.55*(sp-1)/4)
    cv.draw(bg,0.2)
    cv.layer(lambda c:(ridge(c,HZ,40,51,rgb('#262A50'),freq=0.004)),0.35,sh=(0,0,0,0))
    def water(c):
        c.rectangle(-900,HZ,W+1800,H+600); fill(c,rgb('#18204A'))
        lingrad(c,0,HZ,0,H+100,[(0,rgb('#2C3468')),(1,rgb('#0E1436'))]); c.rectangle(-900,HZ,W+1800,H+700); c.fill()
        # moon path
        for k in range(26):
            y=HZ+12+k*k*0.9+k*8; w=40+k*9; x=1450+math.sin(t*1.5+k)*12
            rrect(c,x-w/2+math.sin(t*2+k*1.3)*20,y,w,4+k*0.3,3); fill(c,rgb('#FFE7A6'),0.55-k*0.015)
        # star reflections
        R=random.Random(12)
        for k in range(90):
            x=R.uniform(-800,W+800); y=R.uniform(HZ+10,H+100); tw=0.5+0.5*math.sin(t*R.uniform(1,3)+k)
            c.move_to(x-6,y); c.line_to(x+6,y); stroke(c,rgb('#FFF4D6'),2,0.4*tw)
        # ripple lines flowing
        for k in range(40):
            y=HZ+20+k*14+k*k*0.4; off=(d*60*(0.4+y/H)+k*137)%(W+1800)-900
            c.move_to(off,y); c.line_to(off+80+k*3,y); stroke(c,rgb('#6A78B8'),2,0.35)
    cv.draw(water,0.8)
    # floating photos + lanterns
    def floaters(c):
        R=random.Random(7)
        for k in range(10):
            sp=R.uniform(0.6,1.2); x=(R.uniform(0,W+900)-d*55*sp)%(W+1400)-500; y=R.uniform(HZ+60,H-60)
            fly=seg(u,6+k*0.6,9+k*0.6)*0
            sc=0.18+0.18*(y-HZ)/(H-HZ)
            if k%2==0:
                put(c,get_photo(),x-300*sc,y-220*sc-math.sin(t+k)*6,sc=sc,rot=math.sin(t*0.7+k)*0.12)
            else:
                lx,ly=x,y; glow(c,lx,ly-10,120*sc*3,rgb('#FFB050'),0.5)
                c.save(); c.translate(lx,ly); c.scale(sc*3,sc*3)
                for q in range(6): an=math.pi+q*math.pi/5; ellipse(c,math.cos(an)*24,-6+math.sin(an)*10,14,7,an); paper(c,rgb('#F28CA0'))
                rrect(c,-8,-34,16,24,4); fill(c,rgb('#FFE6A0')); glow(c,0,-24,30,rgb('#FFE6A0'),0.8)
                c.restore()
    cv.layer(floaters,0.95,sh=(0,6,8,0.3))
    def boat(c):
        bx=lerp(620,1080,eio(seg(u,0,15))); by=840+math.sin(t*1.4)*6
        m=eio(seg(u,9.5,12.0))
        def inner(c):
            if m<1:
                c.push_group(); char(c,'kid',0,-40,s=0.85,t=t,sit=True,look=-0.7 if u<6 else 0.5,mouth='smile',eyes='open',hands=[(-30,-10),(30,-10)],wind=0.6)
                c.pop_group_to_source(); c.paint_with_alpha(1-m)
            if m>0:
                c.push_group(); char(c,'adult',0,-40,s=0.72,t=t,sit=True,look=0.7,mouth='smile',eyes='open',hands=[(-30,-10),(30,-10)],wind=0.9)
                c.pop_group_to_source(); c.paint_with_alpha(m)
        paper_boat(c,bx,by,1.55,t,inner=inner)
        if 0<m<1:
            for k in range(10):
                an=t*2+k*0.63; rr=90+40*math.sin(t*3+k); glow(c,bx+math.cos(an)*rr,by-150+math.sin(an)*rr*0.8,26,rgb('#FFE08A'),0.8*math.sin(m*math.pi))
        # wake
        for k in range(5):
            c.move_to(bx-200-k*60-((d*40)%60),by+30+k*4); c.line_to(bx-140-k*60-((d*40)%60),by+30+k*4); stroke(c,rgb('#9AA8E0'),3,0.5-k*0.08)
    cv.layer(boat,1.0,sh=(4,10,10,0.35))
    cv.draw(lambda c:motes(c,t,n=30,seed=14,col=rgb('#FFE08A'),region=(-200,W+200,200,900),vy=(-30,-8)),1.1)
    if u>13: screen_glow(cv,W/2,H/2,1300,rgb('#FF9A40'),0.8*eio(seg(u,13.6,15.4)))

def wloc(X,Y,x,y,s,face=1): return ((X-x)/(s*face),(Y-y)/s)
def bokeh(c,t,n=26,seed=3,cols=(rgb('#FFB050'),rgb('#FF7A3A'),rgb('#FFD27A')),a=1.0,region=(-200,W+200,0,H)):
    R=random.Random(seed)
    for k in range(n):
        x=R.uniform(region[0],region[1])+math.sin(t*0.3+k)*20; y=R.uniform(region[2],region[3]); r=R.uniform(30,90)
        circle(c,x,y,r); fill(c,R.choice(cols),a*R.uniform(0.12,0.3)); circle(c,x,y,r); stroke(c,R.choice(cols),2,a*0.15)
def chestnuts_cone(c,x,y,s,t,steam=1.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    for k in range(7):
        circle(c,-20+k*7,-8-((k*37)%5)*3,9); paper(c,rgb('#6A3A22'))
    poly(c,[(-34,-10),(34,-10),(0,64)]); paper(c,rgb('#D9B98A')); poly(c,[(-34,-10),(34,-10),(26,8),(-26,8)]); fill(c,rgb('#C23A2C'))
    if steam>0:
        for k in range(3):
            c.move_to(-12+k*12,-24)
            for q in range(1,10): c.line_to(-12+k*12+math.sin(t*2.5+q*0.7+k)*6,-24-q*10)
            stroke(c,(1,1,1),4,0.25*steam)
    c.restore()
def stove_cart(c,x,y,t,heat=1.0):
    # cart body
    rrect(c,x-210,y-190,420,150,10); paper(c,rgb('#8E5632'))
    for k in range(5): c.move_to(x-200+k*100,y-190); c.line_to(x-200+k*100,y-40); stroke(c,WOOD_D,3,0.6)
    for wx in (x-150,x+150):
        circle(c,wx,y-30,32); paper(c,rgb('#3A2A22')); circle(c,wx,y-30,12); fill(c,rgb('#8A7A6A'))
    # stove barrel
    rrect(c,x-90,y-330,180,150,14); paper(c,rgb('#2E2A2C'))
    fl=0.75+0.25*math.sin(t*13)+0.1*math.sin(t*23)
    rrect(c,x-46,y-280,92,56,10); fill(c,mix(rgb('#FF6A2A'),rgb('#FFD060'),0.5*fl))
    glow(c,x,y-252,220*heat,rgb('#FF6A2A'),0.55*fl*heat)
    for k in range(5):
        fx=x-34+k*17; fh=18+10*math.sin(t*9+k*1.7)
        c.move_to(fx-8,y-226); qto(c,fx+math.sin(t*7+k)*4,y-226-fh*1.4,fx+8,y-226); fill(c,rgb('#FFE08A'),0.9)
    # wok
    ellipse(c,x,y-336,150,26); paper(c,rgb('#1E1A1C'))
    R=random.Random(3)
    for k in range(26):
        an=R.uniform(0,6.28); rr=R.uniform(0,120)
        jx=math.sin(t*4+k)*3; circle(c,x+math.cos(an)*rr+jx,y-342+math.sin(an)*rr*0.14,9); paper(c,rgb('#6A3A22'),edge=0.35)
    # steam
    for k in range(5):
        c.move_to(x-80+k*40,y-360)
        for q in range(1,16): c.line_to(x-80+k*40+math.sin(t*1.8+q*0.5+k)*14,y-360-q*16)
        stroke(c,(1,1,1),7,0.12)
def vendor(c,x,y,t):
    # simple paper silhouette vendor behind the cart
    an=t*3.2
    rrect(c,x-60,y-420,120,260,30); paper(c,rgb('#3A4A6A'))
    rrect(c,x-46,y-380,92,200,20); paper(c,rgb('#E8E2D6'))
    circle(c,x,y-470,44); paper(c,SKIN)
    ellipse(c,x,y-500,70,16); paper(c,rgb('#C9A25A')); ellipse(c,x,y-512,36,20); paper(c,rgb('#C9A25A'))
    c.arc(x-14,y-470,6,math.pi*1.1,math.pi*1.9); stroke(c,INK,3); c.arc(x+14,y-470,6,math.pi*1.1,math.pi*1.9); stroke(c,INK,3)
    c.arc(x,y-452,10,0.2*math.pi,0.8*math.pi); stroke(c,rgb('#7A2E2A'),3)
    circle(c,x-24,y-456,8); fill(c,CHEEK,0.6); circle(c,x+24,y-456,8); fill(c,CHEEK,0.6)
    hx,hy=x+60+math.cos(an)*50,y-360+math.sin(an)*10
    c.move_to(x+40,y-390); c.line_to(hx,hy); stroke(c,rgb('#3A4A6A'),22); circle(c,hx,hy,12); fill(c,SKIN)
    c.move_to(hx,hy); c.line_to(hx-20+math.cos(an)*20,y-330); stroke(c,WOOD,8)
def banner(c,x,y,t,txt='糖炒栗子'):
    c.move_to(x,y); c.line_to(x,y-560); stroke(c,WOOD_D,8)
    sw=math.sin(t*1.5)*0.04
    c.save(); c.translate(x,y-540); c.rotate(sw)
    smooth(c,[(0,0),(90,0),(92,330),(46,360+math.sin(t*2)*6),(0,330)],closed=True); paper(c,rgb('#C23A2C'))
    for k,ch in enumerate(txt): put(c,_M.glyph(ch,52,'seal'),46-31,24+k*76,op=0.95)
    c.restore()
# =============== SHOT 8 : chestnut stove in the alley (103.2 - 106.8) ===============
@shot(103.2,106.8,xf=0.6)
def s_stove(cv,t,u):
    cv.cam=(lerp(-80,40,eio(seg(u,0,3.6))),0,lerp(1.05,1.18,eio(seg(u,0,3.6))))
    def bg(c):
        sky(c,[rgb('#1E1C40'),rgb('#5A3A5E'),rgb('#C2645A')],-300,700)
    cv.draw(bg,0.2)
    cv.layer(lambda c:alley_houses(c,t,0,lit_all=1.0),0.8,sh=(6,10,12,0.4))
    def road(c):
        c.rectangle(-900,820,6000,400); paper(c,rgb('#8A7A6A'))
        for row in range(5):
            y=830+row*40+row*row*6
            for x in range(-900+(row%2)*60,3200,120): rrect(c,x,y,112,34+row*6,6); paper(c,mix(rgb('#9E8E7C'),rgb('#7E6E60'),((x//120+row)%3)/3),edge=0.25)
    cv.layer(road,1.0,sh=(0,3,4,0.2))
    def scene(c):
        banner(c,1380,930,t)
        vendor(c,1090,930,t)
        stove_cart(c,1050,960,t)
        char(c,'gma',600,960,s=1.55,t=t,look=0.8,mouth='smile',hands=[(-36,-60),(52,-98)])
        kp=math.sin(u*5)
        char(c,'kid',770,960,s=1.35,t=t,look=0.9,mouth='o' if u<1.6 else 'laugh',eyes='open' if u<1.6 else 'happy',hands=[(-28,-46),(50,-116-6*kp)],bob=-10*max(0,kp))
    cv.layer(scene,1.0,sh=(8,12,10,0.42))
    tint(cv,rgb('#C9A6B8'))
    def lights(c):
        fl=0.8+0.2*math.sin(t*11)
        glow(c,1050,700,900,rgb('#FF6A2A'),0.38*fl); glow(c,1050,700,380,rgb('#FFB060'),0.35*fl)
        motes(c,t,n=26,seed=5,col=rgb('#FF9A40'),region=(900,1200,300,640),vy=(-160,-80),size=(3,7))
    cv.draw(lights,1.0)
# =============== SHOT 8b : warm chestnuts into my hands (106.8 - 110.4) ===============
@shot(106.8,110.4,xf=0.5)
def s_handoff(cv,t,u):
    cv.cam=(0,0,lerp(1.0,1.06,seg(u,0,3.6)))
    def bg(c):
        sky(c,[rgb('#2A1A26'),rgb('#5A2E2A'),rgb('#8A4A30')],-300,H+300)
        bokeh(c,t,n=30,seed=8)
    cv.draw(bg,0.3)
    def scene(c):
        p=eio(seg(u,0.2,1.8))
        cx_,cy_=lerp(1150,880,p),lerp(720,790,p)
        gx,gy,gs=1300,1130,2.5; kx,ky,ks=640,1090,2.6
        gh=wloc(cx_+20,cy_+40,gx,gy,gs,1)
        char(c,'gma',gx,gy,s=gs,t=t,look=-0.8,eyes='happy',mouth='smile',hands=[(-40,-70),gh] if p<0.95 else [(-40,-70),(40,-70)],tilt=-4)
        reach=eio(seg(u,1.0,1.8))
        kh1=wloc(cx_-30,cy_+40,kx,ky,ks); kh2=wloc(cx_+30,cy_+40,kx,ky,ks)
        dflt=[(-34,-60),(34,-60)]
        hands=[(lerp(dflt[0][0],kh1[0],reach),lerp(dflt[0][1],kh1[1],reach)),(lerp(dflt[1][0],kh2[0],reach),lerp(dflt[1][1],kh2[1],reach))]
        blow=2.4<u<3.3
        char(c,'kid',kx,ky,s=ks,t=t,look=0.8,mouth='o' if (u<1.0 or blow) else 'laugh',eyes='happy' if u>1.8 and not blow else 'open',hands=hands,tilt=6*reach)
        chestnuts_cone(c,cx_,cy_,2.2,t)
    cv.layer(scene,1.0,sh=(10,14,14,0.45))
    cv.draw(lambda c:[glow(c,880,720,520,rgb('#FFB060'),0.25),motes(c,t,n=14,seed=2,col=rgb('#FFC870'),region=(500,1300,300,900),vy=(-40,-15))],1.0)
# =============== SHOT 9 : bicycle bell (110.4 - 113.8) ===============
def bicycle(c,bx,by,t,d,s=1.0):
    c.save(); c.translate(bx,by); c.scale(s,s)
    G=rgb('#2E5E58'); r=62
    F=(95,-62); Rr=(-95,-62); C=(0,-58); S=(-22,-135); Hh=(70,-150)
    for (wx,wy) in (F,Rr):
        circle(c,wx,wy,r); stroke(c,rgb('#2A2426'),9); circle(c,wx,wy,r-7); stroke(c,rgb('#8A8A92'),2)
        for k in range(10):
            an=d/r+k*math.pi/5; c.move_to(wx,wy); c.line_to(wx+math.cos(an)*(r-6),wy+math.sin(an)*(r-6)); stroke(c,rgb('#B8B8C0'),1.4)
        circle(c,wx,wy,6); fill(c,rgb('#B8B8C0'))
    for a_,b_ in ((C,S),(S,Hh),(Hh,C),(C,Rr),(S,Rr)): c.move_to(*a_); c.line_to(*b_); stroke(c,G,7)
    c.move_to(*Hh); c.line_to(*F); stroke(c,G,7)
    c.move_to(Hh[0],Hh[1]); c.line_to(Hh[0]-6,Hh[1]-30); c.line_to(Hh[0]-30,Hh[1]-34); stroke(c,rgb('#3A3A40'),5)
    rrect(c,S[0]-22,S[1]-8,44,10,4); fill(c,rgb('#3A2A22'))
    rrect(c,-150,-120,90,8,3); fill(c,rgb('#3A3A40'))  # rear carrier
    # basket
    rrect(c,Hh[0]+8,Hh[1]-6,58,44,6); paper(c,rgb('#C9A25A'))
    for k in range(4): c.move_to(Hh[0]+12+k*14,Hh[1]-6); c.line_to(Hh[0]+12+k*14,Hh[1]+38); stroke(c,rgb('#A8823E'),2)
    osm_cluster(c,Hh[0]+30,Hh[1]-14,1.2,seed=4); osm_cluster(c,Hh[0]+48,Hh[1]-10,1.0,seed=6)
    # bell
    circle(c,Hh[0]-24,Hh[1]-36,7); paper(c,rgb('#D8C060'))
    # crank & pedals
    ca=d/24.0
    p1=(C[0]+math.cos(ca)*20,C[1]+math.sin(ca)*20); p2=(C[0]-math.cos(ca)*20,C[1]-math.sin(ca)*20)
    c.move_to(*p2); c.line_to(*p1); stroke(c,rgb('#3A3A40'),5); circle(c,C[0],C[1],12); stroke(c,rgb('#3A3A40'),3)
    c.restore()
    return [(bx+p1[0]*s,by+p1[1]*s),(bx+p2[0]*s,by+p2[1]*s)],(bx+(Hh[0]-28)*s,by+(Hh[1]-32)*s),(bx+S[0]*s,by+S[1]*s),(bx-105*s,by-122*s)
BELLS=[110.7,112.4]
@shot(110.4,113.8,xf=0.5)
def s_bike(cv,t,u):
    d=u*230; bs=1.5
    bx=960+d; by=930
    cv.cam=(d,0,1.0)
    def bg(c):
        sky(c,[rgb('#1E2048'),rgb('#4A3A66'),rgb('#B8667A')],-300,700)
    cv.draw(bg,0.1)
    cv.layer(lambda c:alley_houses(c,t,0,lit_all=1.0),0.6,sh=(6,10,12,0.35))
    def strings(c):
        for k in range(-2,14):
            x0=k*420; x1=x0+420; yb=330
            c.move_to(x0,yb); c.curve_to(x0+140,yb+90,x1-140,yb+90,x1,yb); stroke(c,rgb('#2A2026'),2)
            for q in range(1,10):
                tt=q/10; x=lerp(x0,x1,tt); y=yb+90*0.75*4*tt*(1-tt)
                glow(c,x,y+8,34,rgb('#FFC860'),0.5); circle(c,x,y+8,6); fill(c,rgb('#FFE8A0'))
    cv.draw(strings,0.8)
    def road(c):
        c.rectangle(-900,900,8000,400); paper(c,rgb('#5E5660'))
        for x in range(-900,8000,160): rrect(c,x,960,90,8,3); fill(c,rgb('#8A8290'),0.6)
    cv.layer(road,1.0,sh=(0,0,0,0))
    def scene(c):
        pedals,bell,seat,carrier=bicycle(c,bx,by,t,d/bs,bs)
        gs=1.35; hx,hy=seat[0]+8,seat[1]+4
        feet=[wloc(px,py-6,hx,hy,gs) for px,py in pedals]
        hand=wloc(bell[0]+20,bell[1]+10,hx,hy,gs)
        char(c,'gma',hx,hy,s=gs,t=t,sit=True,feet=feet,hands=[(hand[0]-6,hand[1]+4),hand],look=0.6,mouth='laugh' if any(0<t-b<0.8 for b in BELLS) else 'smile',eyes='happy',wind=0.8)
        ks=1.05; kx,ky=carrier[0],carrier[1]-2
        sw=math.sin(u*4)
        char(c,'kid',kx,ky,s=ks,t=t,sit=True,feet=[(-16+sw*8,40-max(0,sw)*10),(16-sw*8,40-max(0,-sw)*10)],hold=lambda c,x,y:chestnuts_cone(c,x,y-10,0.9,t,0.6),
             hands=[(-12,-46),(12,-46)],look=0.7,mouth='laugh',eyes='happy',wind=1.2,bob=-abs(math.sin(u*9))*2)
        for b in BELLS:
            q=seg(t,b,b+0.9)
            if 0<q<1:
                for k in range(3):
                    rr=20+q*120+k*26; c.arc(bell[0],bell[1],rr,-2.4,-0.7); stroke(c,rgb('#FFE08A'),4,(1-q)*(1-k*0.25))
                put(c,_M.glyph('叮',44,'lyric'),bell[0]+60*q-26,bell[1]-90-50*q-26,op=1-q)
    cv.layer(scene,1.0,sh=(8,12,10,0.42))
    tint(cv,rgb('#D0B8D0'))
    def fg(c):
        for k in range(-1,8):
            x=k*700+300
            c.rectangle(x,300,16,800); fill(c,rgb('#2A2026')); glow(c,x+8,300,160,rgb('#FFC060'),0.35); circle(c,x+8,300,14); fill(c,rgb('#FFE8A0'))
    cv.draw(fg,1.35)
    cv.draw(lambda c:petals(c,t,n=14,seed=50,wind=-140,a=0.9),1.2)
# =============== SHOT 10 : the whole town lights up into stars (113.8 - 117.5) ===============
TOWN=[]
_R=random.Random(19)
for row in range(6):
    y=470+row*118; sc=0.6+row*0.22; x=-700+_R.uniform(-60,0)
    while x<W+700:
        w=_R.uniform(170,260)*sc; TOWN.append((row,x,y,w,sc)); x+=w+_R.uniform(4,20)*sc
@shot(113.8,117.5,xf=0.9)
def s_town(cv,t,u):
    up=eio(seg(u,1.4,3.7))
    cv.cam=(0,lerp(0,-700,up),lerp(1.0,1.05,up))
    def bg(c):
        sky(c,[rgb('#070A22'),rgb('#141A44'),rgb('#2A2A5E')],-1200,700)
        starfield(c,t,n=200,seed=21,y1=650,a=0.5+0.5*up,x0=-800,x1=W+800)
        c.save(); c.translate(0,-700); starfield(c,t,n=200,seed=22,y1=700,a=up,x0=-800,x1=W+800); c.restore()
    cv.draw(bg,0.5)
    def town(c):
        for (row,x,y,w,sc) in TOWN:
            h=80*sc; col=mix(rgb('#3E4272'),rgb('#2A2648'),row/5)
            c.rectangle(x,y-h,w,h+400); paper(c,col)
            poly(c,[(x-16*sc,y-h),(x+w+16*sc,y-h),(x+w-22*sc,y-h-46*sc),(x+22*sc,y-h-46*sc)]); paper(c,mix(col,(0,0,0),0.35))
            c.move_to(x-16*sc,y-h); c.line_to(x+w+16*sc,y-h); stroke(c,mix(col,(1,1,1),0.2),3)
            dist=abs(x+w/2-W/2)+abs(y-900)*0.6
            lit=seg(t,113.9+dist*0.0011,114.3+dist*0.0011)
            for j in (0,1):
                ww=w*0.22; wx=x+w*(0.18+j*0.42); wy=y-h*0.78
                rrect(c,wx,wy,ww,h*0.5,3); fill(c,mix(rgb('#1A1A30'),rgb('#FFD27A'),lit))
                if lit>0: glow(c,wx+ww/2,wy+h*0.25,ww*2.4,rgb('#FFB050'),0.4*lit)
    cv.layer(town,1.0,sh=(0,4,6,0.3))
    def rising(c):
        for k,(row,x,y,w,sc) in enumerate(TOWN):
            R=random.Random(k); st=114.9+R.uniform(0,1.6)
            q=seg(t,st,st+2.6)
            if q<=0: continue
            h=80*sc; x0=x+w*(0.29 if k%2 else 0.71); y0=y-h*0.55
            yy=lerp(y0,y0-900-R.uniform(0,400),eio(q)); xx=x0+math.sin(t*1.5+k)*30*q
            r=lerp(7,3,q)*sc*1.6
            glow(c,xx,yy,r*8,rgb('#FFC860'),0.5); circle(c,xx,yy,r); fill(c,rgb('#FFF4D0'))
    cv.draw(rising,1.0)

# =============== city skyline (baked) ===============
def _skyline(c,seed,n,hmin,hmax,col,wincol,density,base):
    R=random.Random(seed); x=0
    while x<4200:
        w=R.uniform(120,240); h=R.uniform(hmin,hmax)
        c.rectangle(x,base-h,w,h+10); paper(c,mix(col,(1,1,1),R.uniform(0,0.06)),edge=0.15)
        if R.random()<0.3: c.rectangle(x+w*0.4,base-h-40,w*0.1,40); fill(c,col)
        for yy in range(int(base-h+20),int(base-20),30):
            for xx in range(int(x+12),int(x+w-20),24):
                if R.random()<density: c.rectangle(xx,yy,12,16); fill(c,R.choice(wincol),R.uniform(0.5,1))
        x+=w+R.uniform(6,40)
SKY={}
def skyline(k):
    if k not in SKY:
        if k==0: SKY[k]=bake(4200,1100,lambda c:_skyline(c,5,40,380,820,rgb('#1E2A50'),[rgb('#8FA8D8'),rgb('#C8D8F0')],0.18,1100),sh=None,pad=0)
        else: SKY[k]=bake(4200,1100,lambda c:_skyline(c,9,30,250,560,rgb('#2A3866'),[rgb('#FFE2A0'),rgb('#BFD2F2'),rgb('#FFF4D6')],0.28,1100),sh=(0,6,10,0.35),pad=0)
    return SKY[k]
CITYSKY=[rgb('#0A1030'),rgb('#1A2650'),rgb('#3A4A7A')]
def bare_tree(c,x,y,s=1.0,t=0):
    def br(x,y,ang,ln,w,d):
        if d==0 or ln<8: return
        x2,y2=x+math.cos(ang)*ln,y+math.sin(ang)*ln
        c.move_to(x,y); c.line_to(x2,y2); stroke(c,rgb('#2A2436'),w)
        sw=math.sin(t*1.3+d)*0.03
        br(x2,y2,ang-0.42+sw,ln*0.72,w*0.68,d-1); br(x2,y2,ang+0.38+sw,ln*0.7,w*0.68,d-1)
    c.save(); c.translate(x,y); c.scale(s,s)
    rrect(c,-60,-30,120,30,6); paper(c,rgb('#5A6070'))
    br(0,-30,-math.pi/2,110,12,6); c.restore()
def city_street(c,t,x0,x1,lampcol=rgb('#CFE0FF')):
    c.rectangle(x0-900,850,x1-x0+1800,400); paper(c,rgb('#3A4466'))
    c.rectangle(x0-900,850,x1-x0+1800,14); fill(c,rgb('#5A6690'))
    for x in range(int(x0)//150*150-900,int(x1)+900,150): c.move_to(x,870); c.line_to(x-40,1100); stroke(c,rgb('#2E3756'),3)
def car_trails(c,t,y=820,a=1.0):
    R=random.Random(3)
    for k in range(10):
        sp=R.uniform(500,900)*(1 if k%2 else -1); L=R.uniform(120,300); x=(R.uniform(0,6000)+sp*t)%6000-2000
        col=rgb('#FF5A4A') if sp>0 else rgb('#FFF0C8')
        c.move_to(x,y+(k%2)*10); c.line_to(x-L*(1 if sp>0 else -1),y+(k%2)*10); stroke(c,col,4,0.7*a)
        glow(c,x,y+(k%2)*10,24,col,0.6*a)
# =============== SHOT 11 : alone in the city night (117.5 - 124.6) ===============
@shot(117.5,124.6,xf=0.6)
def s_city(cv,t,u):
    wx=lerp(500,1500,u/7.1); cv.cam=(wx-860,0,1.05)
    def bg(c):
        sky(c,CITYSKY,-600,800); moon(c,1500,200,46,a=0.6)
        starfield(c,t,n=40,seed=4,y1=400,a=0.35)
    cv.draw(bg,0.1)
    cv.draw(lambda c:put(c,skyline(0),-1200,-200),0.3)
    cv.draw(lambda c:put(c,skyline(1),-1200,-120),0.55)
    cv.draw(lambda c:car_trails(c,t,860),0.8)
    def street(c):
        city_street(c,t,0,3000)
        for k in range(-2,10):
            x=k*520+100
            c.rectangle(x,420,12,440); fill(c,rgb('#1C2240')); c.move_to(x+6,424); c.line_to(x+60,420); stroke(c,rgb('#1C2240'),8)
            rrect(c,x+46,416,40,14,5); fill(c,rgb('#E0ECFF'))
        bare_tree(c,1650,860,1.2,t)
    cv.layer(street,1.0,sh=(4,8,8,0.35))
    def her(c):
        ph=wx/32
        lh=(-34+math.sin(ph)*10,-68-abs(math.sin(ph))*4)
        rh=(34-math.sin(ph)*5,-70)
        char(c,'adult',wx,990,s=1.9,t=t,dist=wx,tilt=6,look=-0.2,mouth='smile',eyes='open',wind=0.5,
             hands=[lh,rh],bob=0,hold=None)
        # handbag hangs from the right hand; its strap loops over the wrist
        bx,by=wx+rh[0]*1.9,990+rh[1]*1.9
        rrect(c,bx-20,by+12,40,44,8); paper(c,rgb('#7A4A2E'))
        c.move_to(bx-12,by+14); c.curve_to(bx-13,by-10,bx+13,by-10,bx+12,by+14); stroke(c,rgb('#5E3820'),3.5)
    cv.layer(her,1.0,sh=(8,12,10,0.4))
    tint(cv,rgb('#AFC0E8'))
    def lamps(c):
        for k in range(-2,10):
            x=k*520+100+66; glow(c,x,430,240,rgb('#BFD4FF'),0.25)
            poly(c,[(x-20,430),(x+20,430),(x+150,860),(x-150,860)]); lingrad(c,0,430,0,860,[(0,(0.75,0.83,1,0.16)),(1,(0.75,0.83,1,0))]); c.fill()
    cv.draw(lamps,1.0)
# =============== SHOT 12 : the autumn wind blows the window open (124.6 - 131.4) ===============
def apt_gust(u): return eio(seg(u,0.2,1.4))*(0.75+0.25*math.sin(u*2.2))
@shot(124.6,131.4,xf=0.5)
def s_window(cv,t,u):
    cv.cam=(lerp(0,-60,eio(seg(u,3,6.8))),lerp(0,30,eio(seg(u,3,6.8))),lerp(1.0,1.22,eio(seg(u,2.6,6.8))))
    g=apt_gust(u)
    def room(c):
        c.rectangle(-600,-400,W+1200,H+800); fill(c,rgb('#2A3050'))
        lingrad(c,0,0,0,H,[(0,rgb('#323A60')),(1,rgb('#1E2238'))]); c.rectangle(-600,-400,W+1200,H+800); c.fill()
        # window opening (outside city)
        X,Y,Ww,Hh=1060,140,640,560
        c.save(); c.rectangle(X,Y,Ww,Hh); c.clip()
        sky(c,CITYSKY,Y,Y+Hh,X,X+Ww); moon(c,X+470,Y+120,40)
        put(c,skyline(1),X-700,Y-560,sc=1.0)
        c.restore()
        rrect(c,X-24,Y-24,Ww+48,Hh+48,6); c.rectangle(X,Y,Ww,Hh); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); paper(c,rgb('#D8D2C4')); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        rrect(c,X-50,Y+Hh+10,Ww+100,26,6); paper(c,rgb('#E6E0D2'))
        # casements swing open (inward toward viewer)
        op=eio(seg(u,0.0,1.0))
        for sd in (-1,1):
            hx=X if sd<0 else X+Ww; w2=Ww/2*(1-0.75*op)*(1+0.35*op)
            x0=hx if sd<0 else hx-w2
            pts=[(x0,Y-(14*op if sd<0 else 0)),(x0+w2,Y+(0 if sd<0 else -14*op)),(x0+w2,Y+Hh+(0 if sd<0 else 14*op)),(x0,Y+Hh+(14*op if sd<0 else 0))]
            if sd<0: pts=[(hx,Y),(hx-w2*op*0.9+(1-op)*w2,Y-18*op),(hx-w2*op*0.9+(1-op)*w2,Y+Hh+18*op),(hx,Y+Hh)]
            else: pts=[(hx,Y),(hx+w2*op*0.9-(1-op)*w2,Y-18*op),(hx+w2*op*0.9-(1-op)*w2,Y+Hh+18*op),(hx,Y+Hh)]
            poly(c,pts); fill(c,rgb('#9FB8E0'),0.25); poly(c,pts); stroke(c,rgb('#D8D2C4'),14)
        # curtains
        curtain(c,X-110,Y-40,150,Hh+120,t,gust=0.15+g*0.9,col=rgb('#C9B8A0'))
        # desk & lamp
        rrect(c,200,760,900,30,6); paper(c,rgb('#7A5A3E'))
        for xx in (230,1040): c.rectangle(xx,790,24,300); fill(c,rgb('#5A4030'))
        c.move_to(300,760); c.line_to(330,620); c.line_to(420,580); stroke(c,rgb('#3A3A40'),8)
        poly(c,[(390,560),(470,600),(440,640),(370,590)]); fill(c,rgb('#3A3A40'))
        rrect(c,560,640,260,120,8); paper(c,rgb('#2A2E3A')); rrect(c,572,652,236,96,4); fill(c,rgb('#AFC8FF'),0.9)
        poly(c,[(530,760),(850,760),(870,772),(510,772)]); fill(c,rgb('#3A3E4A'))
        # mug
        rrect(c,900,700,50,60,8); paper(c,rgb('#E8E2D6'))
    cv.draw(room,0.9)
    def her(c):
        look=lerp(-0.2,1.0,eio(seg(u,0.6,1.6)))
        reach=eio(seg(u,1.6,2.8))
        hx,hy=lerp(28,66,reach),lerp(-16,-96,reach)
        tear=seg(u,3.3,5.0) if u<5.6 else -1
        eyes='happy' if u>5.6 else ('closed' if 5.0<u<5.6 else 'open')
        char(c,'adult',820,850,s=1.7,t=t,sit=True,look=look,tilt=lerp(8,-4,reach),hands=[(-30,-16),(hx,hy)],tear=tear,eyes=eyes,mouth='smile' if u>5.4 else 'o' if 1<u<2.5 else 'smile',wind=0.4+g)
        if u>2.6:
            # petal resting in her palm
            px,py=820+hx*1.7,850+hy*1.7-7
            c.save(); c.translate(px,py); c.scale(2.4,2.4)
            for z in range(4): circle(c,math.cos(z*1.57)*3.2,math.sin(z*1.57)*3.2,3.0)
            fill(c,GOLD2); c.restore(); glow(c,px,py,90,rgb('#FFD27A'),0.6)
        c.rectangle(560,760,0,0)
    cv.layer(her,1.0,sh=(8,12,10,0.42))
    def fx(c):
        glow(c,420,640,300,rgb('#FFC070'),0.3)
        c.save(); c.translate(0,0)
        petals(c,t*1.6,n=int(40*g),seed=60,wind=-340,vy=(10,40),region=(500,2000),a=g)
        c.restore()
        if u>5.2: glow(c,820,600,600,rgb('#FFC870'),0.25*seg(u,5.2,6.6))
    cv.draw(fx,1.0)

def suitcase(c,x,y,s=1.0,col=rgb('#C8402F')):
    c.save(); c.translate(x,y); c.scale(s,s)
    rrect(c,-40,-100,80,96,10); paper(c,col)
    for xx in (-20,0,20): c.move_to(xx,-94); c.line_to(xx,-10); stroke(c,mix(col,(0,0,0),0.25),3)
    rrect(c,-30,-70,20,14,3); fill(c,rgb('#F2E8D8'))
    for xx in (-26,26): circle(c,xx,-2,7); fill(c,rgb('#2A2426'))
    c.restore()
def ribbon(c,t,x0,y0,x1,y1,n=70,amp=60,a=1.0,seed=3):
    R=random.Random(seed)
    for k in range(n):
        q=(k/n+t*0.25)%1.0
        x=lerp(x0,x1,q); y=lerp(y0,y1,q)+math.sin(q*9-t*3)*amp+R.uniform(-14,14)
        al=a*math.sin(q*math.pi)
        glow(c,x,y,26,rgb('#FFC24A'),0.5*al)
        c.save(); c.translate(x,y); c.rotate(t*2+k)
        for z in range(4): circle(c,math.cos(z*1.57)*3.6,math.sin(z*1.57)*3.6,3.3)
        fill(c,[GOLD,GOLD2,ORANGE][k%3],al); c.restore()
# =============== SHOT 13 : running after the golden ribbon (131.4 - 139.0) ===============
@shot(131.4,139.0,xf=0.8)
def s_run(cv,t,u):
    wx=lerp(300,2900,u/7.6); cv.cam=(wx-760,0,1.04)
    def bg(c):
        sky(c,CITYSKY,-600,800); moon(c,1500,200,46,a=0.8); starfield(c,t,n=40,seed=4,y1=400,a=0.4)
    cv.draw(bg,0.1)
    cv.draw(lambda c:put(c,skyline(0),-1200,-200),0.3)
    cv.draw(lambda c:put(c,skyline(1),-1200,-120),0.55)
    cv.draw(lambda c:car_trails(c,t,860),0.8)
    def street(c):
        city_street(c,t,0,4200)
        for k in range(-2,12):
            x=k*520+100
            c.rectangle(x,420,12,440); fill(c,rgb('#1C2240')); c.move_to(x+6,424); c.line_to(x+60,420); stroke(c,rgb('#1C2240'),8)
            rrect(c,x+46,416,40,14,5); fill(c,rgb('#E0ECFF'))
    cv.layer(street,1.0,sh=(4,8,8,0.35))
    def her(c):
        ph=wx/26; s2=1.9
        hand=(-46,-64)  # left hand pulls the suitcase behind
        char(c,'adult',wx,990,s=s2,t=t,dist=wx,look=0.5,mouth='laugh' if u>3.5 else 'smile',eyes='happy' if u>3.6 else 'open',wind=1.3,
             hands=[hand,(38+math.sin(ph)*14,-76-max(0,math.sin(ph))*10)],bob=0,tilt=-4)
        hx,hy=wx+hand[0]*s2,990+hand[1]*s2
        sx,sy=hx-110,990-2
        c.move_to(hx,hy); c.line_to(sx+8,sy-100*1.3); stroke(c,rgb('#3A3A40'),5)
        suitcase(c,sx,sy,1.3)
    cv.layer(her,1.0,sh=(8,12,10,0.4))
    tint(cv,rgb('#B8C6EA'))
    def fx(c):
        for k in range(-2,12):
            x=k*520+100+66; glow(c,x,430,240,rgb('#BFD4FF'),0.25)
        ribbon(c,t,wx-200,700,wx+1400,560,n=80,amp=70,a=clamp(u/0.8))
        # warm glow spills around her
        glow(c,wx,800,500,rgb('#FFB050'),0.18+0.15*seg(u,3.6,7))
        if u>3.7:
            q=seg(u,3.7,5.0)
            for k in range(18):
                an=k*0.35+t*2.4; rr=lerp(260,90,q)
                glow(c,wx+math.cos(an)*rr,700+math.sin(an)*rr*0.5,22,rgb('#FFD27A'),0.7*(1-seg(u,5.5,6.5)))
    cv.draw(fx,1.0)
    if u>6.6: screen_glow(cv,W/2,H/2,1300,rgb('#FFC870'),0.8*eio(seg(u,6.6,7.7)))
# =============== autumn landscape (for train shots) ===============
def gold_tree(c,x,y,s,seed,t):
    R=random.Random(seed)
    c.save(); c.translate(x,y); c.scale(s,s)
    c.move_to(-6,0); c.line_to(-4,-90); c.line_to(4,-90); c.line_to(6,0); c.close_path(); fill(c,WOOD_D)
    for k in range(6):
        circle(c,R.uniform(-40,40),-110+R.uniform(-40,30),R.uniform(34,52)); paper(c,R.choice([rgb('#F2B23A'),rgb('#E8862E'),rgb('#F6CC5A'),rgb('#D2602E')]),edge=0.3)
    c.restore()
def land_layers(c_draw,t,d,warm=1.0):
    pass
TRAIN_SKY=[rgb('#5A4A7E'),rgb('#D07A7A'),rgb('#F6A86A'),rgb('#FFD49A')]
def train_car(c,x,y,w,t,lit=1.0,her=False,d=0):
    G=rgb('#2E6A4A'); Y=rgb('#F2C04A')
    rrect(c,x,y-190,w,170,18); paper(c,G)
    c.rectangle(x,y-80,w,14); fill(c,Y)
    rrect(c,x+6,y-200,w-12,18,8); paper(c,rgb('#9AA4A0'))
    for k in range(int((w-40)//90)):
        wx=x+30+k*90; rrect(c,wx,y-165,64,62,6); fill(c,mix(rgb('#3A4A4A'),rgb('#FFE2A0'),lit))
        if her and k==2:
            c.save(); rrect(c,wx,y-165,64,62,6); c.clip(); char(c,'adult',wx+32,y-60,s=0.5,t=t,look=-0.6,sit=True); c.restore()
    for k,xx in enumerate((x+50,x+110,x+w-110,x+w-50)):
        circle(c,xx,y-14,20); fill(c,rgb('#2A2426')); 
        an=d/20; c.move_to(xx,y-14); c.line_to(xx+math.cos(an)*16,y-14+math.sin(an)*16); stroke(c,rgb('#8A8A92'),3)
# =============== SHOT 14 : train through autumn (139.0 - 145.6) ===============
@shot(139.0,145.6,xf=0.6)
def s_train(cv,t,u):
    d=u*420
    cv.cam=(d*0.0,lerp(-30,0,eio(seg(u,0,6.6))),lerp(1.0,1.06,seg(u,0,6.6)))
    def bg(c):
        sky(c,TRAIN_SKY,-400,700); sun(c,1450,430,80)
        for k,(x,y,s2) in enumerate([(200,140,1.2),(900,60,0.9),(1600,180,1.0)]): cloud(c,x-u*14,y,s2,col=rgb('#FFD8B8'),a=0.75)
    cv.draw(bg,0.1)
    def far(c):
        c.save(); c.translate(-d*0.15,0); ridge(c,560,100,61,rgb('#B87A8E'),x0=-900,x1=W+2400,peaky=True); c.restore()
    cv.layer(far,1.0,sh=(0,4,8,0.25))
    def mid(c):
        c.save(); c.translate(-d*0.4,0); ridge(c,660,60,62,rgb('#C88A5A'),x0=-900,x1=W+4000,freq=0.003)
        R=random.Random(5)
        for k in range(40): gold_tree(c,-600+k*140+R.uniform(-30,30),680+R.uniform(0,30),R.uniform(0.6,0.9),k,t)
        c.restore()
    cv.layer(mid,1.0,sh=(0,6,8,0.3))
    def field(c):
        c.rectangle(-900,760,W+1800,500); paper(c,rgb('#E0A848'))
        off=(d*0.8)%60
        for k in range(10):
            y=780+k*12+k*k*1.2
            c.move_to(-900,y); c.line_to(W+900,y); stroke(c,rgb('#C88A30'),2,0.5)
        # track
        c.rectangle(-900,868,W+1800,40); fill(c,rgb('#6A5A50'))
        for x in range(-900,W+900,40): rrect(c,x-off*0+(-(d*1.0)%40),872,24,30,3); fill(c,rgb('#4A3A30'))
        c.rectangle(-900,866,W+1800,6); fill(c,rgb('#B8B8C0'))
    cv.layer(field,1.0,sh=(0,0,0,0))
    def train(c):
        x0=-300+u*30
        for k in range(4):
            train_car(c,x0+k*560,868,540,t,lit=0.85,her=(k==2),d=d)
        # locomotive nose
        lx=x0+4*560; rrect(c,lx,868-200,300,180,40); paper(c,rgb('#2E6A4A')); c.rectangle(lx,868-80,280,14); fill(c,rgb('#F2C04A'))
        rrect(c,lx+150,868-170,110,60,10); fill(c,rgb('#3A4A4A')); glow(c,lx+290,868-60,120,rgb('#FFE6A0'),0.5)
    cv.layer(train,1.0,sh=(6,10,10,0.38))
    def fg(c):
        for k in range(12):
            x=((k*520-d*1.6)%(W+1600))-600
            c.rectangle(x,200,18,900); fill(c,rgb('#3A2A2A')); c.rectangle(x-60,240,140,10); fill(c,rgb('#3A2A2A'))
        c.move_to(-900,250); c.line_to(W+900,262); stroke(c,rgb('#3A2A2A'),2)
        R=random.Random(9)
        for k in range(30):
            x=((R.uniform(0,W+1600)-d*2.0)%(W+1600))-600; y=1040+R.uniform(0,40)
            gold_tree(c,x,y+60,1.6,k+100,t) if k%5==0 else None
    cv.draw(fg,1.0)
    cv.draw(lambda c:leaves(c,t,n=14,seed=71,wind=-200),1.2)
# =============== SHOT 15 : inside the train, the reflection (145.6 - 152.8) ===============
@shot(145.6,152.8,xf=0.9)
def s_reflect(cv,t,u):
    d=u*380
    cv.cam=(lerp(0,90,eio(seg(u,0,7))),0,lerp(1.0,1.15,eio(seg(u,0,7))))
    X,Y,Ww,Hh=640,170,1080,560
    def inside(c):
        c.rectangle(-500,-400,W+1000,H+800); fill(c,rgb('#5A4A44'))
        lingrad(c,0,0,0,H,[(0,rgb('#6A5650')),(1,rgb('#3E302C'))]); c.rectangle(-500,-400,W+1000,H+800); c.fill()
        c.save(); rrect(c,X,Y,Ww,Hh,40); c.clip()
        sky(c,TRAIN_SKY,Y-100,Y+Hh,X,X+Ww); sun(c,X+760,Y+260,70)
        c.save(); c.translate(-d*0.1,0); ridge(c,Y+330,60,61,rgb('#B87A8E'),x0=X-200,x1=X+Ww+1200,peaky=True); c.restore()
        c.save(); c.translate(-d*0.5,0)
        R=random.Random(5)
        ridge(c,Y+400,40,62,rgb('#C88A5A'),x0=X-200,x1=X+Ww+3000,freq=0.004)
        for k in range(30): gold_tree(c,X-200+k*130+R.uniform(-30,30),Y+430+R.uniform(0,20),R.uniform(0.5,0.8),k,t)
        c.restore()
        c.rectangle(X,Y+450,Ww,200); fill(c,rgb('#E0A848'))
        for k in range(8):
            x=((k*300-d*2.2)%(Ww+600))+X-300; c.rectangle(x,Y,14,Hh); fill(c,rgb('#3A2A2A'),0.9)
        # reflections on the glass
        ref=eio(seg(u,0.8,2.6))
        c.push_group()
        char(c,'adult',X+330,Y+560,s=1.6,t=t,sit=True,face=-1,look=0.8,hands=[(-30,-20),(30,-20)])
        c.pop_group_to_source(); c.paint_with_alpha(0.16)
        if ref>0:
            c.push_group()
            reach=eio(seg(u,3.4,4.6))
            char(c,'gma',X+430,Y+600,s=1.6,t=t,sit=True,look=-0.8,eyes='happy',mouth='smile',hands=[(lerp(-30,-95,reach),lerp(-20,-130,reach)),(30,-20)])
            c.pop_group_to_source(); c.paint_with_alpha(0.42*ref)
            glow(c,X+430,Y+330,300,rgb('#FFD890'),0.25*ref)
        lingrad(c,X,Y,X+Ww,Y+Hh,[(0,(1,1,1,0.0)),(0.45,(1,1,1,0.08)),(0.5,(1,1,1,0.0)),(1,(1,1,1,0))]); c.rectangle(X,Y,Ww,Hh); c.fill()
        c.restore()
        rrect(c,X-30,Y-30,Ww+60,Hh+60,56); rrect(c,X,Y,Ww,Hh,40); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); paper(c,rgb('#D8CFC0')); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        rrect(c,X-60,Y+Hh+30,Ww+120,30,8); paper(c,rgb('#B8AE9E'))
        # small table with cup and the jar of light
        rrect(c,X+300,Y+Hh+30,420,24,6); paper(c,rgb('#8A6A4A'))
    cv.draw(inside,0.9)
    def her(c):
        reach=eio(seg(u,3.4,4.6))
        hx,hy=lerp(30,120,reach),lerp(-20,-150,reach)
        char(c,'adult',600,900,s=2.1,t=t,sit=True,look=0.9,tilt=-4,hands=[(-34,-20),(hx,hy)],eyes='happy' if u>4.8 else 'open',mouth='smile',tear=seg(u,2.2,4.4) if u<4.8 else -1)
        # seat back
    def seat(c):
        rrect(c,380,420,170,700,40); paper(c,rgb('#3A6A5A'))
    cv.layer(seat,1.0,sh=(6,8,10,0.35))
    cv.layer(her,1.0,sh=(8,12,10,0.42))
    def fx(c):
        reach=eio(seg(u,3.4,4.6))
        if reach>0.8:
            q=seg(u,4.5,7)
            hx,hy=600+120*2.1,900-150*2.1
            glow(c,hx,hy,180+60*q,rgb('#FFE08A'),0.6*(1-q*0.5))
            for k in range(12):
                an=k*0.52+t*1.5; rr=40+q*220
                glow(c,hx+math.cos(an)*rr,hy+math.sin(an)*rr,18,rgb('#FFE08A'),0.7*(1-q))
        glow(c,X+760,Y+260,700,rgb('#FFB060'),0.15)
    cv.draw(fx,1.0)

# =============== rice field ===============
RICE_SKY=[rgb('#6A4A7A'),rgb('#E07A6A'),rgb('#FFAA5A'),rgb('#FFD890')]
def rice_row(c,t,y,sc,seed,col,head,wind=1.0,x0=-900,x1=W+900,step=13):
    R=random.Random(seed); x=x0
    c.rectangle(x0,y,x1-x0,1400); fill(c,mix(col,(0,0,0),0.12))
    while x<x1:
        hh=(70+R.uniform(-12,12))*sc; wv=math.sin(x*0.004-t*1.6)*0.5+math.sin(x*0.011-t*2.3)*0.25
        sw=(wv*26+14)*sc*wind
        c.move_to(x-2.5*sc,y+4); qto(c,x+sw*0.2,y-hh*0.55,x+sw,y-hh); qto(c,x+sw*0.2+2*sc,y-hh*0.55,x+2.5*sc,y+4); fill(c,col)
        ellipse(c,x+sw*1.05,y-hh-6*sc,4*sc,11*sc,0.3+sw*0.01); fill(c,head)
        x+=step*sc*R.uniform(0.6,1.3)
def rice_field(c,t,y0=700,rows=7,wind=1.0,upto=None,front=False):
    for k in range(rows):
        if upto is not None and (k>=upto if not front else k<upto): continue
        y=y0+k*(26+k*9); sc=0.45+k*0.22
        col=mix(rgb('#C8902E'),rgb('#E8B040'),k/rows); head=mix(rgb('#F6CC5A'),rgb('#FFE08A'),k/rows)
        rice_row(c,t,y,sc,k+3,col,head,wind)
def turn(c,x,y,p,draw_back,draw_front):
    """p 0..1 : back->front via squash"""
    sx=abs(math.cos(p*math.pi)); c.save(); c.translate(x,y); c.scale(max(sx,0.03),1)
    (draw_back if p<0.5 else draw_front)(c); c.restore()
# =============== SHOT 16 : sunset spreads across the field (152.8 - 159.6) ===============
@shot(152.8,159.6,xf=0.9)
def s_field(cv,t,u):
    cv.cam=(lerp(-100,60,eio(seg(u,0,6.8))),0,lerp(1.0,1.08,eio(seg(u,0,6.8))))
    sy=lerp(560,590,seg(u,0,7))
    def bg(c):
        sky(c,RICE_SKY,-500,720); glow(c,W/2+200,sy,800,rgb('#FF9A50'),0.22); sun(c,W/2+200,sy,150)
        for k,(x,y,s2) in enumerate([(300,180,1.3),(1500,120,1.1)]): cloud(c,x+u*10,y,s2,col=rgb('#FFC8A8'),a=0.8)
    cv.draw(bg,0.1)
    cv.draw(lambda c:geese(c,u,200,300,1.0,v=70),0.2)
    cv.layer(lambda c:(ridge(c,640,80,71,rgb('#B86A7E'),peaky=True),ridge(c,690,50,72,rgb('#9A5A72'))),0.3,sh=(0,4,8,0.25))
    cv.draw(lambda c:rice_field(c,t,700,7,1.2,upto=4),0.8)
    def her(c):
        wx=lerp(300,860,eio(seg(u,0.3,4.8))); walking=u<4.8
        ph=wx/30
        char(c,'adult',wx,905,s=1.45,t=t,dist=wx if walking else None,look=lerp(0.4,0.9,seg(u,4,5.5)),mouth='o' if u>5.2 else 'smile',wind=1.5,
             hands=None if walking else [(-40,-70),(40,-70)],bob=0)
        suitcase(c,180,905,1.0)
    cv.layer(her,1.0,sh=(6,10,10,0.38))
    cv.draw(lambda c:rice_field(c,t,700,7,1.2,upto=4,front=True),1.0)
    cv.draw(lambda c:[glow(c,W/2+200,sy,1400,rgb('#FFB060'),0.04),motes(c,t,n=30,seed=40,col=rgb('#FFE6A0'),region=(-200,W+200,300,900),vy=(-20,-5),size=(4,10))],1.0)
# =============== SHOT 17 : a young girl in the rice waves turns & smiles (159.6 - 170.6) ===============
@shot(159.6,170.6,xf=0.8)
def s_young(cv,t,u):
    push=eio(seg(u,0,6.5)); push2=eio(seg(u,7.0,9.5))
    cv.cam=(lerp(0,160,push2),lerp(0,-60,push2)+lerp(0,40,push),lerp(1.0,1.15,push)*lerp(1,1.45,push2))
    sy=600
    def bg(c):
        sky(c,RICE_SKY,-500,720); glow(c,W/2+160,sy,800,rgb('#FF9A50'),0.24); sun(c,W/2+160,sy,150)
    cv.draw(bg,0.1)
    cv.layer(lambda c:(ridge(c,650,70,73,rgb('#B86A7E'),peaky=True),ridge(c,700,40,74,rgb('#9A5A72'))),0.3,sh=(0,4,8,0.25))
    cv.draw(lambda c:rice_field(c,t,710,7,1.4,upto=3),0.85)
    def young(c):
        p=seg(u,6.6,7.3)
        def back(c): char(c,'young',0,0,s=1.25,t=t,back=True,wind=1.6)
        def front(c): char(c,'young',0,0,s=1.25,t=t,wind=1.6,eyes='happy',mouth='laugh' if u>7.6 else 'smile',look=-0.5,tilt=-5)
        turn(c,W/2+160,820,p,back,front)
    cv.layer(young,0.95,sh=(4,8,8,0.3))
    cv.draw(lambda c:rice_field(c,t,710,7,1.4,upto=3,front=True),1.0)
    def her(c):
        # adult in foreground left, back view, looking toward her
        a=1-push2
        if a<=0.01: return
        c.push_group(); char(c,'adult',430,1150,s=1.8,t=t,back=True,wind=1.4); c.pop_group_to_source(); c.paint_with_alpha(a)
    cv.layer(her,1.2,sh=(6,10,10,0.35))
    def fx(c):
        glow(c,W/2+160,sy,1400,rgb('#FFB060'),0.04)
        glow(c,W/2+160,640,260,rgb('#FFE6B0'),0.25+0.25*seg(u,6.6,8))
        motes(c,t,n=36,seed=41,col=rgb('#FFE6A0'),region=(-200,W+200,300,950),vy=(-20,-5),size=(4,10))
        petals(c,t,n=14,seed=42,wind=-60,a=0.9)
    cv.draw(fx,1.0)
# =============== SHOT 18 : across decades of autumn, we recognise each other (170.6 - 177.7) ===============
@shot(170.6,177.7,xf=0.9)
def s_meet(cv,t,u):
    cv.cam=(0,lerp(20,-30,eio(seg(u,0,7))),lerp(1.0,1.2,eio(seg(u,0,7))))
    def bg(c):
        sky(c,RICE_SKY,-500,720); glow(c,W/2,610,800,rgb('#FF9A50'),0.26); sun(c,W/2,610,160)
    cv.draw(bg,0.1)
    cv.layer(lambda c:(ridge(c,650,70,75,rgb('#B86A7E'),peaky=True),ridge(c,700,40,76,rgb('#9A5A72'))),0.3,sh=(0,4,8,0.25))
    cv.draw(lambda c:rice_field(c,t,720,7,1.2,upto=4),0.8)
    def people(c):
        m=eio(seg(u,0,2.6)); ax=lerp(520,840,m); yx=lerp(1400,1080,m); walking=u<2.6
        P=(W/2-0,905-150)
        hold=seg(u,2.4,3.0)
        s1=1.5
        ah=wloc(P[0]-8,P[1],ax,905,s1); yh=wloc(P[0]+8,P[1],yx,905,s1)
        def L(a,b,q): return (lerp(a[0],b[0],q),lerp(a[1],b[1],q))
        # outer arms swing gently while walking and settle at the sides once they stop
        amp=1-seg(u,2.0,2.6); pa=ax/30; py_=yx/30
        a_out=(-34+math.sin(pa)*10*amp,-66-abs(math.sin(pa))*4*amp)
        y_out=(34+math.sin(py_)*10*amp,-66-abs(math.sin(py_))*4*amp)
        char(c,'adult',ax,905,s=s1,t=t,dist=ax if walking else None,look=0.8,eyes='happy' if u>3 else 'open',mouth='smile',wind=1.4,
             hands=[a_out,L((34,-66),ah,hold)],tear=seg(u,3,5.5) if u<5.6 else -1,bob=0)
        char(c,'young',yx,905,s=s1,t=t,dist=yx if walking else None,face=1,look=-0.8,eyes='happy',mouth='laugh' if u>3.2 else 'smile',wind=1.4,
             hands=[L((-34,-66),yh,hold),y_out],bob=0)
    cv.layer(people,1.0,sh=(6,10,10,0.38))
    cv.draw(lambda c:rice_field(c,t,720,7,1.2,upto=4,front=True),1.0)
    def fx(c):
        q=seg(u,2.6,7.1)
        if q>0:
            for k in range(60):
                an=k*0.41+t*(1.2+0.4*(k%3)); rr=120+k*5*(0.6+0.4*math.sin(q*3)); y0=760
                x=W/2+math.cos(an)*rr*1.3; y=y0+math.sin(an)*rr*0.45-q*120*(k%4)/3
                al=clamp(q*3)*(0.8 if math.sin(an)<0 else 0.5)
                glow(c,x,y,20,rgb('#FFD27A'),0.6*al)
                c.save(); c.translate(x,y); c.rotate(an)
                for z in range(4): circle(c,math.cos(z*1.57)*3.4,math.sin(z*1.57)*3.4,3.1)
                fill(c,[GOLD,GOLD2,ORANGE][k%3],al); c.restore()
        b=math.exp(-((u-4.4)/0.7)**2)
        glow(c,W/2,700,900,rgb('#FFE6B0'),0.45*b+0.03)
    cv.draw(fx,1.0)

NIGHT=[rgb('#0A0C2A'),rgb('#1E2456'),rgb('#3A3A78'),rgb('#5A4A86')]
T19=Tree(seed=23,scale=1.25,nclus=20)
def grow_tree(c,T,x,y,t,g,wind=1.0):
    """g: 0..1 growth"""
    if g<=0: return
    c.save(); c.translate(x,y); c.scale(0.25+0.75*eout(seg(g,0,0.6)),eout(seg(g,0,0.55))); c.translate(-x,-y)
    T.draw(c,x,y,t,wind=wind,bloom=max(0.01,eob(seg(g,0.35,1.0))))
    c.restore()
# =============== SHOT 19 : releasing the jar of light, the tree grows (177.7 - 185.5) ===============
@shot(177.7,185.5,xf=0.8)
def s_release(cv,t,u):
    cv.cam=(lerp(-60,80,eio(seg(u,0,7.8))),lerp(40,-80,eio(seg(u,0,7.8))),lerp(1.05,1.0,seg(u,0,7.8)))
    g=seg(u,3.6,7.4)
    def bg(c):
        sky(c,NIGHT,-700,800); starfield(c,t,n=180,seed=31,y1=700,x0=-800,x1=W+800)
        moon(c,1620,160,56)
    cv.draw(bg,0.2)
    cv.layer(lambda c:(ridge(c,760,70,81,rgb('#2A2A5A'),peaky=True),ridge(c,800,40,82,rgb('#22224A'))),0.4,sh=(0,4,8,0.3))
    def hill(c):
        c.move_to(-900,H+600)
        for x in range(-900,W+900,20): c.line_to(x,900-50*math.cos((x-1000)*0.0014))
        c.line_to(W+900,H+600); c.close_path(); paper(c,rgb('#2E2A4A'))
    cv.layer(hill,1.0,sh=(0,0,0,0))
    cv.layer(lambda c:grow_tree(c,T19,1280,880,t,g,wind=0.8),1.0,sh=(8,12,12,0.35))
    def her(c):
        op=eio(seg(u,0.5,1.3))
        lift=eio(seg(u,0.4,1.2))
        jx,jy=-6,lerp(-76,-126,lift)
        char(c,'adult',720,900,s=1.6,t=t,look=lerp(0,0.4,seg(u,3,5)),eyes='happy' if u>1.4 else 'open',mouth='smile',hands=[(jx-20,jy+10),(jx+20,jy+10)],tilt=-3,wind=0.8)
        X,Y=720+jx*1.6,900+jy*1.6
        jar(c,X,Y,max(0,int(3*(1-seg(u,1.0,3.0)))),t,1.4)
        if op>0:  # lid off
            rrect(c,X-30+op*60,Y-70-op*40,50,16,4); paper(c,rgb('#B07A46'),a=1-seg(u,1.6,2.4))
    cv.layer(her,1.0,sh=(6,10,10,0.38))
    def orbs(c):
        X,Y=720-6*1.6,900-126*1.6
        R=random.Random(5)
        for k in range(46):
            st=1.0+k*0.04; q=seg(u,st,st+3.2)
            if q<=0: continue
            # target: blossoms in the tree canopy or stars
            if k%2==0: tx,ty=1280+R.uniform(-330,330),880-R.uniform(330,640)
            else: tx,ty=R.uniform(200,1800),R.uniform(-60,300)
            e=eio(q); sw=math.sin(q*math.pi)*R.uniform(-220,220)
            x=lerp(X,tx,e)+sw; y=lerp(Y,ty,e)-math.sin(q*math.pi)*200
            r=lerp(10,5,q); a=1.0 if q<1 else (0.6+0.4*math.sin(t*2+k))
            glow(c,x,y,r*6,rgb('#FFD27A'),0.6*a); circle(c,x,y,r); fill(c,rgb('#FFF6D0'),a)
        motes(c,t,n=20,seed=6,col=rgb('#FFE08A'),region=(0,W,300,900),a=0.6)
    cv.draw(orbs,1.0)
    if g>0.5: cv.draw(lambda c:petals(c,t,n=int(20*seg(g,0.5,1)),seed=19,wind=20,a=0.9),1.2)
# =============== SHOT 20 : the old alley again, with memories walking ahead (185.5 - 192.3) ===============
@shot(185.5,192.3,xf=0.7)
def s_alley2(cv,t,u):
    p=u/6.8; mx=lerp(500,1600,p)
    cv.cam=(mx-760,0,1.08)
    def bg(c):
        sky(c,[rgb('#4E4A7E'),rgb('#A2708E'),rgb('#F0A070'),rgb('#FBCB8C')],-300,700)
        sun(c,1300,560,90,a=0.9); ridge(c,520,70,13,rgb('#8A6A8A'),freq=0.004)
    cv.draw(bg,0.2)
    cv.layer(lambda c:alley_houses(c,t,mx+520),0.85,sh=(6,10,12,0.4))
    def road(c):
        c.rectangle(-900,820,6000,400); paper(c,rgb('#A79A8A'))
        for row in range(5):
            y=830+row*40+row*row*6
            for x in range(-900+(row%2)*60,5200,120): rrect(c,x,y,112,34+row*6,6); paper(c,mix(rgb('#B6A896'),rgb('#9A8C7C'),((x//120+row)%3)/3),edge=0.25)
    cv.layer(road,1.0,sh=(0,3,4,0.2))
    def ghosts(c):
        gx=mx+420; ph=gx/42
        c.push_group()
        P=(gx-70+70,960-150); s1,s2=1.55,1.25
        gl=wloc(P[0],P[1],gx+70,960,s1); kl=wloc(P[0],P[1],gx-70,960,s2)
        char(c,'gma',gx+70,960,s=s1,t=t,dist=gx,hands=[gl,(36+math.sin(ph)*10,-56-abs(math.sin(ph))*4)],look=-0.5,bob=0)
        char(c,'kid',gx-70,960,s=s2,t=t+2,dist=gx,hands=[(-28+math.sin(ph*1.4)*8,-42-abs(math.sin(ph*1.4))*4),kl],look=0.8,mouth='laugh',bob=0)
        c.pop_group_to_source(); c.paint_with_alpha(0.0)
        # golden silhouette version
        c.push_group()
        char(c,'gma',gx+70,960,s=s1,t=t,dist=gx,hands=[gl,(36+math.sin(ph)*10,-56-abs(math.sin(ph))*4)],look=-0.5,bob=0)
        char(c,'kid',gx-70,960,s=s2,t=t+2,dist=gx,hands=[(-28+math.sin(ph*1.4)*8,-42-abs(math.sin(ph*1.4))*4),kl],look=0.8,mouth='laugh',bob=0)
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(1,0.8,0.4,0.55); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source(); c.paint_with_alpha(0.55*clamp(u/1.0)*clamp((6.8-u)/1.0))
        glow(c,gx,800,260,rgb('#FFD27A'),0.3*clamp(u/1.0))
    cv.draw(ghosts,1.0)
    def her(c):
        ph=mx/34
        char(c,'adult',mx,975,s=1.6,t=t,dist=mx,look=0.6,mouth='smile',eyes='open' if u<3 else 'happy',wind=0.7,bob=0,
             hands=[(-46,-64),(34+math.sin(ph)*10,-64-abs(math.sin(ph))*4)])
        hx,hy=mx-46*1.6,975-64*1.6  # suitcase handle sits in the left hand
        suitcase(c,hx-80,975,1.15)
        c.move_to(hx,hy); c.line_to(hx-72,975-100*1.15); stroke(c,rgb('#3A3A40'),5)
    cv.layer(her,1.0,sh=(8,12,10,0.4))
    cv.draw(lambda c:leaves(c,t,n=10,seed=25,wind=40),1.3)
# =============== SHOT 21 : now I sing it for you, walking home (192.3 - 203.6) ===============
@shot(192.3,203.6,xf=0.9)
def s_singhome(cv,t,u):
    rise=eio(seg(u,7.6,11.3))
    cv.cam=(lerp(0,80,seg(u,0,11.3)),lerp(0,-90,rise),lerp(1.12,0.96,rise))
    def bg(c):
        sky(c,[rgb('#2A2456'),rgb('#7A4A7A'),rgb('#E07A6A'),rgb('#FFB070')],-600,740)
        starfield(c,t,n=90,seed=51,y1=380,a=0.8,x0=-800,x1=W+800); moon(c,400,140,50)
    cv.draw(bg,0.15)
    def far(c):
        ridge(c,700,80,91,rgb('#7A4A6E'),peaky=True)
        # distant village with the gate & glowing tree
        vx=1500; vy=740
        for k in range(7):
            x=vx-260+k*80; h=40+(k%3)*14; c.rectangle(x,vy-h,70,h+60); fill(c,rgb('#5A3A5A'))
            poly(c,[(x-8,vy-h),(x+78,vy-h),(x+62,vy-h-20),(x+8,vy-h-20)]); fill(c,rgb('#3E2A44'))
            rrect(c,x+26,vy-h+12,18,14,2); fill(c,rgb('#FFD27A'))
        glow(c,vx,vy-60,200,rgb('#FFC860'),0.45+0.1*math.sin(t*2))
        osm=[(vx-40,vy-110),(vx,vy-130),(vx+40,vy-108),(vx-10,vy-90),(vx+20,vy-150)]
        for (ox,oy) in osm: circle(c,ox,oy,30); fill(c,rgb('#E8A040'),0.9)
    cv.layer(far,0.35,sh=(0,4,8,0.25))
    def path(c):
        c.move_to(-900,H+600)
        for x in range(-900,W+900,20): c.line_to(x,880-30*math.sin(x*0.002))
        c.line_to(W+900,H+600); c.close_path(); paper(c,rgb('#6A4A5A'))
        R=random.Random(8)
        for x in range(-900,W+900,10):
            y=880-30*math.sin(x*0.002)+4; hh=R.uniform(14,36); sw=math.sin(t*1.6+x*0.01)*6+4
            c.move_to(x-3,y); qto(c,x+sw*0.3,y-hh*0.6,x+sw,y-hh); qto(c,x+sw*0.3+2,y-hh*0.6,x+3,y); fill(c,rgb('#4A3044'))
    cv.layer(path,0.8,sh=(0,0,0,0))
    def her(c):
        wx=lerp(560,1120,seg(u,0,11.3)); ph=wx/30
        sing='sing' if (math.sin(u*4.2)>-0.4) else 'smile'
        sy=905-30*math.sin(wx*0.002)
        char(c,'adult',wx,sy,s=1.55,t=t,dist=wx,look=0.4,mouth=sing,eyes='happy' if u>3.6 else 'open',wind=0.8,bob=0,
             hands=[(-46,-64),(34+math.sin(ph)*10,-68-abs(math.sin(ph))*4)])
        hx,hy=wx-46*1.55,sy-64*1.55
        suitcase(c,hx-80,sy,1.1); c.move_to(hx,hy); c.line_to(hx-72,sy-100*1.1); stroke(c,rgb('#3A3A40'),5)
        # young-grandma ghost walking beside her (195.96 ~)
        a=clamp((u-3.6)/1.2)*clamp((10.6-u)/1.2)
        if a>0:
            gx=wx+150; c.push_group()
            char(c,'young',gx,sy,s=1.5,t=t,dist=gx,look=-0.7,eyes='happy',mouth='sing' if sing=='sing' else 'smile',wind=1.0,bob=0)
            c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(1,0.85,0.5,0.45); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
            c.pop_group_to_source(); c.paint_with_alpha(0.55*a); glow(c,gx,sy-200,240,rgb('#FFD27A'),0.3*a)
        notes(c,u,wx+60,sy-330,n=7,col=rgb('#FFE08A'),rise=110)
    cv.layer(her,1.0,sh=(6,10,10,0.38))
    tint(cv,rgb('#E8D0D8'))
    def fx(c):
        motes(c,t,n=40,seed=52,col=rgb('#D8FF8A'),region=(-200,W+200,500,950),vy=(-20,-5),size=(4,10))
        glow(c,W/2,700,1000,rgb('#FF9A60'),0.08)
    cv.draw(fx,1.0)

# ======================= OUTRO =======================
EVE=[rgb('#2E2F62'),rgb('#6A4E86'),rgb('#C27A92'),rgb('#F2A980')]
T21=Tree(seed=3,scale=1.15,nclus=20); T21b=Tree(seed=8,scale=1.0,nclus=18)
def drag(c,wx,sy,s,face=1):
    hx=wx-46*s*face; hy=sy-64*s
    suitcase(c,hx-80*face,sy,1.1); c.move_to(hx,hy); c.line_to(hx-72*face,sy-110); stroke(c,rgb('#3A3A40'),5)
# ---- 203.6-210.7 arrive at the gate, trees in full bloom
@shot(203.6,210.7,xf=0.7)
def s_arrive(cv,t,u):
    z=lerp(1.0,1.06,eio(seg(u,0,5)))*lerp(1,1.35,eio(seg(u,5.4,7.2)))
    cv.cam=(lerp(-60,0,eio(seg(u,0,5))),lerp(-40,60,eio(seg(u,0,7.2))),z)
    def bg(c):
        sky(c,EVE,-700,640); starfield(c,t,n=70,seed=12,y1=260,a=0.6,x0=-700,x1=W+700)
        moon(c,1560,170,46)
    cv.draw(bg,0.15)
    cv.draw(lambda c:birds(c,u,200,120,n=3,s=0.9),0.25)
    cv.layer(lambda c:(ridge(c,480,80,4,rgb('#7A5A86'),freq=0.003),ridge(c,530,50,9,rgb('#5E4A72'),freq=0.005)),0.35,sh=(0,4,8,0.25))
    def trees(c):
        T21.draw(c,560,900,t,wind=1.0,bloom=1.0); T21b.draw(c,1380,900,t+2,wind=1.0,bloom=1.0)
        for x,y in ((560,560),(1380,580)): glow(c,x,y,380,rgb('#FFC860'),0.22)
    cv.layer(trees,0.8,sh=(8,12,12,0.35))
    def front(c):
        wall(c,-900,W+900,560,920,col=rgb('#E6D2C4'))
        def inside(c,x,y,w,h):
            sky(c,[rgb('#FFE7B0'),rgb('#FFC870'),rgb('#E8964E')],y,y+h,x,x+w); glow(c,x+w/2,y+h*0.6,w*0.9,rgb('#FFF1C0'),0.6)
        gate(c,W/2,920,300,370,op=0.0,inside=inside)
        for k,xx in enumerate((W/2-230,W/2+230)): lantern(c,xx,620,1.05,t,ph=k,lit=1)
        for xx in (W/2-205,W/2+175): rrect(c,xx,600,30,280,3); paper(c,rgb('#C23A2C'))
    cv.layer(front,1.0,sh=(6,10,12,0.4))
    def her(c):
        m=seg(u,0,5.0); wx=lerp(-120,W/2-210,1-(1-m)**1.6); walking=m<1
        ph=wx/30; sw_amp=1-seg(u,4.2,5.0)  # swing settles as she slows to a stop
        char(c,'adult',wx,935,s=1.5,t=t,dist=wx if walking else None,look=0.6 if walking else 0.9,eyes='open' if u<5.3 else 'happy',mouth='smile',wind=0.9,
             bob=0,tilt=0 if walking else -6*seg(u,5.0,5.8),hands=[(-46,-64),(34+math.sin(ph)*10*sw_amp,-68-abs(math.sin(ph))*4*sw_amp)])
        drag(c,wx,935,1.5)
    cv.layer(her,1.05,sh=(6,10,10,0.38))
    tint(cv,rgb('#E4CCE0'))
    def fx(c):
        for k,xx in enumerate((W/2-230,W/2+230)): glow(c,xx,620,160,rgb('#FF9A50'),0.3)
        petals(c,t,n=34,seed=61,wind=30,a=0.95); petals(c,t*1.1,n=4,seed=62,wind=50,big=3,a=0.9)
    cv.draw(fx,1.25)

def envelope(c,x,y,s=1.0,rot=0.0,flap=0.0,a=1.0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    rrect(c,-90,-56,180,112,5); paper(c,rgb('#F2E4C8'),a)
    if flap<0.5:
        k=1-flap*2; poly(c,[(-90,-56),(90,-56),(0,-56+60*k)]); paper(c,rgb('#E6D2AE'),a)
    else:
        k=(flap-0.5)*2; poly(c,[(-90,-56),(90,-56),(0,-56-60*k)]); paper(c,rgb('#E6D2AE'),a)
        rrect(c,-74,-56-50*k,148,60*k+20,3); paper(c,rgb('#FBF4E4'),a)
    c.move_to(-90,56); c.line_to(0,0); c.line_to(90,56); stroke(c,rgb('#D6BE96'),2,a)
    if flap<0.5: circle(c,0,-56+60*(1-flap*2),14); fill(c,rgb('#B8322A'),a*0.95)
    sprig(c,50,30,0.35,rot=0.6,seed=4)
    c.restore()
# ---- 210.7-214.2 a letter drifts down from the tree, she catches it
@shot(210.7,214.2,xf=0.6)
def s_letter(cv,t,u):
    cv.cam=(0,lerp(-30,10,eio(seg(u,0,3.5))),lerp(1.0,1.08,eio(seg(u,0,3.5))))
    S=2.1; X=820; Y=1130
    def bg(c):
        sky(c,EVE,-500,700); moon(c,1600,150,40)
        wall(c,-900,W+900,520,1300,col=rgb('#E6D2C4'))
        lantern(c,1460,560,1.3,t,ph=1,lit=1)
    cv.draw(bg,0.4)
    cv.layer(lambda c:T21.draw(c,1180,1000,t,wind=1.4,bloom=1.0),0.6,sh=(8,12,12,0.35))
    cv.draw(lambda c:glow(c,1460,560,300,rgb('#FF9A50'),0.35),0.6)
    cv.draw(lambda c:petals(c,t,n=20,seed=71,wind=40,a=0.9),0.7)
    catch=seg(u,1.55,2.05)
    hand=( (40,-150) , (70,-140) )
    def her(c):
        up=eio(seg(u,1.2,1.8))*(1-eio(seg(u,2.1,2.7)))
        e=eio(seg(u,1.2,2.0))
        hl=(lerp(-34,22,e),lerp(-66,-168+30*(1-up),e)); hr=(lerp(34,74,e),lerp(-68,-162+30*(1-up),e))
        if u>2.0:
            e2=eio(seg(u,2.0,2.6)); q2=seg(u,2.0,2.6)
            hl=(22,lerp(-168,-132,e2)); hr=(lerp(74,86,q2),lerp(-162,-132,e2))
        lk=lerp(0.3,0.9,seg(u,0,1.5))
        char(c,'adult',X,Y,s=S,t=t,look=lk,eyes='open' if u<2.4 else 'happy',mouth='o' if 1.0<u<2.2 else 'smile',wind=1.2,hands=[hl,hr],tilt=-4+6*seg(u,2.2,3))
        # envelope
        if u<2.0:
            p=seg(u,0,2.0); ex=lerp(1350,X+48*S,eio(p))+math.sin(u*3.2)*60*(1-p); ey=lerp(-120,Y-165*S,1-(1-p)**1.4)
            envelope(c,ex,ey,1.0,rot=math.sin(u*2.6)*0.5*(1-p),flap=0)
        else:
            ex=X+lerp(48,54,seg(u,2,2.6))*S; ey=Y-lerp(165,132,eio(seg(u,2,2.6)))*S  # centred between both hands
            envelope(c,ex,ey,1.0,rot=0,flap=eio(seg(u,2.6,3.3)))
            g=seg(u,2.6,3.5); glow(c,ex,ey-40,260,rgb('#FFE3A0'),0.5*g)
    cv.layer(her,1.0,sh=(8,12,12,0.4))
    tint(cv,rgb('#EBD6E2'))
    if u>3.0: screen_glow(cv,W/2,H/2,1100,rgb('#FFF0C8'),0.5*eio(seg(u,3.0,3.5)))

# ---- 214.2-218.3 the letter: 等桂花开了 就回家 ——外婆
@shot(214.2,218.3,xf=0.6)
def s_note(cv,t,u):
    cv.cam=(0,0,lerp(1.0,1.07,eio(seg(u,0,4.1))))
    def bg(c):
        c.rectangle(-400,-400,W+800,H+800); fill(c,rgb('#3A2A44'))
        R=random.Random(5)
        for k in range(26):
            x=R.uniform(-100,W+100); y=R.uniform(-50,H+50); r=R.uniform(40,120)
            glow(c,x+math.sin(t*0.3+k)*20,y,r,R.choice([rgb('#FFB050'),rgb('#FFD27A'),rgb('#E87A5A')]),0.35)
    cv.draw(bg,0.3)
    def paperf(c):
        c.save(); c.translate(W/2,500); c.rotate(-0.025)
        rrect(c,-560,-400,1120,760,6); paper(c,rgb('#F6ECD6'),edge=0)
        for k in range(7): c.move_to(-500,-250+k*96); c.line_to(500,-250+k*96); stroke(c,rgb('#D8C4A4'),1.6,0.7)
        rows=[('等桂花开了',-380,-185,0.3),('就回家',-200,-50,1.5),]
        for txt,x0,yy,t0 in rows:
            for k,ch in enumerate(txt):
                p=seg(u,t0+k*0.22,t0+k*0.22+0.35)
                if p<=0: continue
                b=_M.glyph(ch,92,'ink')
                put(c,b,x0+k*106-55,yy-55+math.sin(k*1.7)*5,rot=math.sin(k*2.3)*0.05,op=p,sc=lerp(1.25,1,eout(p)),ax=55,ay=55)
        for k,ch in enumerate('——外婆'):
            p=seg(u,2.3+k*0.15,2.6+k*0.15)
            if p>0: put(c,_M.glyph(ch,64,'ink'),120+k*70-38,100-38,op=p,ax=38,ay=38)
        p=seg(u,2.9,3.3)
        if p>0:
            c.save(); c.translate(430,120); c.rotate(-0.12); s2=lerp(1.8,1,eob(p)); c.scale(s2,s2)
            rrect(c,-30,-30,60,60,6); fill(c,rgb('#B8322A'),0.85*p); put(c,_M.glyph('婆',40,'seal'),-24,-24,op=p); c.restore()
        sprig(c,-420,300,0.9,rot=-0.5,seed=7)
        # teardrop
        if u>2.6:
            q=seg(u,2.6,3.0)
            if q<1: ellipse(c,-120,lerp(-460,180,q**2),9,13); fill(c,rgb('#9FD3F2'),0.9)
            else:
                w=seg(u,3.0,4.1); circle(c,-120,180,16+w*22); fill(c,rgb('#D9C8A8'),0.5*(1-0.4*w))
        c.restore()
        # thumbs holding the paper
        for xx,yy in ((W/2-560,640),(W/2+555,620)):
            ellipse(c,xx,yy,46,30); paper(c,rgb('#F2C9A4'))
    cv.layer(paperf,1.0,sh=(10,16,16,0.5))
    cv.draw(lambda c:petals(c,t,n=10,seed=73,wind=20,vy=(20,40),big=2,a=0.9),1.2)

# ---- 218.3-229.6 the gate opens, grandma rises, the hug
TQ=Tree(seed=11,scale=1.35,nclus=22)
@shot(218.3,229.6,xf=0.9)
def s_reunion(cv,t,u):
    HUG=4.6; S=1.45; GX=640; GY=905; AX=990; GH=1085; CX=1500
    z=lerp(1.0,1.28,eio(seg(u,HUG-0.4,11.3)))
    cv.cam=(lerp(0,110,eio(seg(u,HUG-0.4,11.3))),lerp(0,40,eio(seg(u,HUG-0.4,11.3))),z)
    def bg(c):
        sky(c,[rgb('#1E2456'),rgb('#3E3E78'),rgb('#7A5A8E')],-600,560); starfield(c,t,n=90,seed=31,y1=420,a=0.8,x0=-700,x1=W+700)
        moon(c,1500,150,60)
    cv.draw(bg,0.2)
    op=eio(seg(u,0,1.1))
    A0=GX+30; REL=GX+150
    def ax_at(uu): return A0 if uu<1.2 else lerp(A0,AX,eio(seg(uu,1.2,HUG-0.15)))
    ax=ax_at(u); walking=1.2<u<HUG-0.2
    rel_u=1.2
    while ax_at(rel_u)<REL and rel_u<HUG: rel_u+=0.02
    dragging=u<rel_u
    def draw_case(c):
        if dragging: drag(c,ax,GY,S)
        else:
            sx=REL-50*S-80
            suitcase(c,sx,GY,1.1); c.move_to(sx+8,GY-110); c.line_to(sx+8,GY-150); stroke(c,rgb('#3A3A40'),5)
    def draw_adult_walk(c):
        lift=seg(u,2.6,HUG-0.2)
        # left hand holds the suitcase handle (matches drag()), then relaxes once she lets go
        lh=(-46,-64) if dragging else (lerp(-46,-34,lift),lerp(-64,-76,lift))
        char(c,'adult',ax,GY,s=S,t=t,dist=ax if walking else None,look=0.9,eyes='open' if u<2 else 'happy',mouth='o' if u<1.6 else 'smile',wind=0.8,
             tear=seg(u,2.4,4.4),hands=[lh,(36+22*lift,-72-36*lift)])
    def outside(c,x,y,w,h):
        sky(c,EVE,y,y+h,x,x+w); ridge(c,y+h-110,30,5,rgb('#5E4A72'),x0=x,x1=x+w)
        c.rectangle(x,y+h-60,w,60); fill(c,rgb('#6E5A6E'))
        if 0.2<u<1.2: draw_case(c); draw_adult_walk(c)
    def wallf(c):
        c.rectangle(-900,560,W+1800,600); paper(c,rgb('#E9DCC4'))
        tiles_row(c,-900,W+900,534)
        gate(c,GX,GY,300,370,op=op,inside=outside)
        for k,xx in enumerate((GX-230,GX+230)): lantern(c,xx,610,1.05,t,ph=k,lit=1)
        c.rectangle(-900,GY,W+1800,400); paper(c,rgb('#CDB79A'))
        for row in range(6):
            yy=GY+20+row*30+row*row*4; c.move_to(-900,yy); c.line_to(W+900,yy); stroke(c,rgb('#B9A285'),2,0.7)
        glow(c,GX,GY-180,320,rgb('#FFE3A0'),0.35*op*(1-seg(u,2,4)))
    cv.layer(wallf,0.85,sh=(6,10,12,0.38))
    cv.layer(lambda c:TQ.draw(c,230,980,t,wind=1.0,bloom=1.0),0.9,sh=(10,14,14,0.4))
    def mirror(c,fn):
        c.save(); c.translate(CX,0); c.scale(-1,1); c.translate(-CX,0); fn(); c.restore()
    def hug(c):
        sw=math.sin((u-HUG)*1.3)*3; a_x=AX+sw; g_x=GH+sw
        pat=-abs(math.sin(max(0,u-HUG-0.8)*4.0))*7*seg(u,HUG+0.8,HUG+1.3)*(1-seg(u,HUG+3.0,HUG+3.5))
        gfs=shoulder_w('gma',g_x,GY,S,face=-1,t=t,i=0)
        ahand=(gfs[0]+2,gfs[1]+8+pat)
        wipe=math.sin(seg(u,HUG+3.4,HUG+5.2)*math.pi)
        afar=(lerp(-32,-14,wipe),lerp(-66,-148,wipe))  # rests at her side, then lifts to wipe a tear
        ghand=(a_x-36,GY-126)  # grandma's arm around her granddaughter's back
        char_arm(c,'gma',g_x,GY,S,-1,1,ghand,t=t)
        char(c,'adult',a_x,GY,s=S,t=t,look=0.9,eyes='closed',mouth='smile',tilt=10,wind=0.8,tear=clamp((u-HUG)/3.5)*0.9,
             hands=[afar,(0,0)],skip_arms=(1,))
        char_arm(c,'adult',a_x,GY,S,1,1,ahand,t=t)
        gl=(-30,-60)
        char(c,'gma',g_x,GY,s=S,t=t,face=-1,look=0.9,eyes='closed' if u<HUG+3 else 'happy',mouth='smile',tilt=8,
             hands=[gl,(0,0)],skip_arms=(1,),tear=0.5)
        char_arm(c,'adult',a_x,GY,S,1,1,ahand,t=t,hand_only=True)
        char_arm(c,'gma',g_x,GY,S,-1,1,ghand,t=t,hand_only=True)
    def people(c):
        stop=seg(u,0.4,1.4); rise=seg(u,1.6,2.4)
        ang=math.sin(u*1.25)*0.07*(1-stop)-(0.05*math.sin(seg(u,1.9,4.5)*math.pi*3)*(1-seg(u,1.9,4.5)) if u>1.9 else 0)
        fanh=seg(u,1.0,1.5)
        if u<1.6:
            fa=lerp(-25+math.sin(u*2.6)*22*(1-stop),-100,eio(fanh))
            h2=(lerp(52,56,eio(fanh)),lerp(-92,-8,eio(fanh)))
            mirror(c,lambda:gma_rock(c,CX,GY,S,u,t,mouth='sing' if u<0.6 and math.sin(u*5)>-0.3 else 'o',eyes='closed' if u<0.5 else 'open',
                            fan=u<1.5,fanang=fa,look=0.9*stop,ang=ang,hands=[(-30,-12),h2],fan_on_seat=u>=1.5))
        else:
            mirror(c,lambda:gma_rock(c,CX,GY,S,u,t,sitter=False,ang=ang,fan_on_seat=True))
        draw_ad = u>=1.2
        if u>=1.2 and not dragging: draw_case(c)
        if u>=HUG-0.15:
            hug(c); return
        if u>=1.6:
            e=eio(rise)
            if u<2.4:
                Y0=GY+6*S*(1-e); k=1-0.07*math.sin(rise*math.pi)
                fy=(GY-4*S-Y0)/S
                c.save(); c.translate(CX,GY); c.scale(1,k); c.translate(-CX,-GY)
                char(c,'gma',CX,Y0,s=S,t=t,face=-1,feet=[(-17,fy),(17,fy)],look=0.9,eyes='open',mouth='o',hands=[(-30,lerp(-38,-58,e)),(lerp(30,36,e),lerp(-38,-64,e))],tilt=-4*math.sin(rise*math.pi))
                c.restore()
            else:
                gx=lerp(CX,GH,eio(seg(u,2.4,HUG-0.15))); gw=u<HUG-0.2
                arm=seg(u,3,HUG-0.2)
                char(c,'gma',gx,GY,s=S,t=t,face=-1,dist=gx if gw else None,look=0.9,eyes='happy' if u>3 else 'open',mouth='laugh' if u>3 else 'o',
                     hands=[(-30-6*arm,-58-18*arm),(36+22*arm,-64-30*arm)],tear=seg(u,3,4.4)*0.8)
        if u>=1.2:
            if dragging: draw_case(c)
            draw_adult_walk(c)
    cv.layer(people,1.0,sh=(8,12,10,0.4))
    tint(cv,rgb('#D8CCE8'))
    def fx(c):
        for xx in (GX-230,GX+230): glow(c,xx,610,170,rgb('#FF9A50'),0.32)
        glow(c,1300,700,420,rgb('#FFC070'),0.15)
        petals(c,t,n=26,seed=81,wind=25,a=0.9)
        q=seg(u,HUG,HUG+3.5); hx=(AX+GH)/2
        if q>0:
            R=random.Random(9)
            for k in range(90):
                an=R.uniform(0,6.28); v=R.uniform(260,820); rr=v*eout(q)
                x=hx+math.cos(an)*rr; y=GY-180+math.sin(an)*rr*0.7+q*q*160
                al=(1-q)**0.7
                c.save(); c.translate(x,y); c.rotate(an+t*3); sc=R.uniform(0.9,1.8); c.scale(sc,sc)
                for zz in range(4): circle(c,math.cos(zz*1.57)*3.4,math.sin(zz*1.57)*3.4,3.1)
                fill(c,[GOLD,GOLD2,ORANGE][k%3],al); c.restore()
        b=math.exp(-((u-HUG-0.2)/0.6)**2)
        glow(c,hx,GY-180,700,rgb('#FFE6B0'),0.55*b+0.12*seg(u,HUG,6))
        if u>HUG: motes(c,t,n=30,seed=83,col=rgb('#FFE08A'),region=(700,1400,500,950),vy=(-30,-8),size=(4,9),a=seg(u,HUG,6))
    cv.draw(fx,1.0)

# ---- 229.6-248.8 night courtyard, sitting together, crane up to the moon, end card
@shot(229.6,248.9,xf=1.0)
def s_end(cv,t,u):
    up=eio(seg(u,3.5,10.5))
    cv.cam=(lerp(60,0,up),lerp(30,-1100,up),lerp(1.18,0.95,up))
    def bg(c):
        sky(c,[rgb('#060824'),rgb('#121A48'),rgb('#2A2E66'),rgb('#4A3E7E')],-1300,640)
        starfield(c,t,n=260,seed=91,y1=560,a=1,x0=-900,x1=W+900)
        c.save(); c.translate(0,-700); starfield(c,t,n=200,seed=92,y1=700,a=1,x0=-900,x1=W+900); c.restore()
        moon(c,W/2+560,-160,90)
        # shooting star
        q=seg(u,9.5,10.6)
        if 0<q<1:
            x=lerp(300,900,q); y=lerp(-620,-420,q)
            c.move_to(x,y); c.line_to(x-160,y-55); stroke(c,(1,0.95,0.8),3,0.8*(1-q)); glow(c,x,y,30,rgb('#FFF4C8'),0.8*(1-q))
    cv.draw(bg,0.3)
    def house(c):
        facade(c,-300,W+300,190,690)
        dx=W/2-110; rrect(c,dx-18,330,256,370,6); paper(c,rgb('#7A3A2A'))
        c.rectangle(dx,350,220,340); fill(c,rgb('#FFB860'))
        curtain(c,dx+6,352,208,320,t,gust=0.12)
        lattice(c,170,350,240,200,lit=1); lattice(c,W-410,350,240,200,lit=1)
        c.rectangle(-900,690,W+1800,700); paper(c,rgb('#CDB79A'))
        for k,xx in enumerate((150,W-150)): lantern(c,xx,250,1.0,t,ph=k,lit=1)
    cv.layer(house,0.75,sh=(6,10,12,0.38))
    cv.layer(lambda c:T1.draw(c,330,880,t,wind=0.5,bloom=1.0),0.9,sh=(10,14,14,0.4))
    def people(c):
        rrect(c,560,812,900,96,10); paper(c,STONE); c.rectangle(560,812,900,14); fill(c,rgb('#BDB4AA'),0.8)
        rrect(c,520,900,980,14,5); fill(c,rgb('#8F8A86'))
        fan=-25+math.sin(u*1.6)*18
        ax,gx=900,1050
        char(c,'adult',ax,812,s=1.45,t=t,sit=True,look=0.5,eyes='closed',mouth='smile',tilt=16,hands=[(14,-16),(34,-12)],wind=0.5)
        char(c,'gma',gx,812,s=1.45,t=t,sit=True,face=-1,look=0.2,eyes='happy',mouth='sing' if 2<u<9 and math.sin(u*4)>-0.4 else 'smile',tilt=-5,
             fan=fan,hands=[(38,-16),(-52-math.sin(u*1.6)*5,-92)])
        jar(c,1250,870,3,t,s=1.3)
    cv.layer(people,1.0,sh=(8,12,10,0.4))
    tint(cv,rgb('#7480BE'))
    cv.draw(lambda c:moon(c,W/2+560,-160,90,a=0.9),0.3)
    def lights(c):
        for x in (290,1630): glow(c,x,450,260,rgb('#FFB050'),0.35)
        glow(c,W/2,520,300,rgb('#FFB050'),0.3)
        for k,xx in enumerate((150,W-150)): glow(c,xx,250,150,rgb('#FF9A50'),0.4)
        glow(c,1250,870,160,rgb('#FFE08A'),0.5)
        glow(c,980,720,380,rgb('#FFC070'),0.16)
        # orbs drifting up from the jar toward the moon
        R=random.Random(4)
        for k in range(16):
            ph=(u*0.07+k/16)%1.0
            x=1250+R.uniform(-60,60)+math.sin(u*0.8+k)*40+lerp(0,-(1250-W/2-40),ph**1.5)*0.6; y=lerp(840,-500,ph)
            glow(c,x,y,22,rgb('#FFE08A'),0.7*math.sin(ph*math.pi)); circle(c,x,y,4); fill(c,rgb('#FFF4C8'),0.9*math.sin(ph*math.pi))
        motes(c,t,n=34,seed=93,col=rgb('#D8FF8A'),region=(-200,W+200,300,950),vy=(-25,-5),size=(4,10))
        notes(c,u,1100,560,n=5,col=rgb('#FFE08A'),a=clamp((u-2)/1)*clamp((9-u)/1))
    cv.draw(lights,1.0)
    cv.draw(lambda c:petals(c,t,n=14,seed=94,wind=12,vy=(25,45),a=0.8),1.2)

def ctext(c,txt,x,y,size,a):
    c.save(); c.select_font_face('Noto Serif SC',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    xb,yb,w,h,xa,ya=c.text_extents(txt); c.move_to(x-xa/2,y+size*0.35); c.text_path(txt)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0.08,0.06,0.15,0.55*a); c.set_line_width(size*0.16); c.stroke_preserve()
    c.set_source_rgba(1,0.95,0.84,a); c.fill(); c.restore()
def _endcard(c,t):
    if t<238.0: return
    a=1.0
    sz=128
    for k,ch in enumerate('拾光谣'):
        p=seg(t,238.5+k*0.4,239.1+k*0.4)
        if p<=0: continue
        x=W/2+(k-1)*sz*1.12; y=360
        glow(c,x,y,sz*1.1,rgb('#FFE2A0'),0.22*p)
        put(c,_M.glyph(ch,sz,'title'),x-sz*0.6,y-sz*0.6,sc=lerp(1.4,1,eob(p)),ax=sz*0.6,ay=sz*0.6,op=clamp(p*1.6))
    p=seg(t,240.3,240.9)
    if p>0:
        c.save(); c.translate(W/2+sz*1.75,400); c.rotate(-0.05); s2=lerp(1.8,1,eob(p)); c.scale(s2,s2)
        rrect(c,-24,-24,48,48,6); fill(c,rgb('#B8322A'),0.92*clamp(p*2)); put(c,_M.glyph('谣',30,'seal'),-18,-18,op=clamp(p*2)); c.restore()
    p=seg(t,241.0,242.4)
    if p>0: ctext(c,'献给每一个  在桂花树下等你回家的人',W/2,500,42,p)
def overlay_extra(c,t): _title(c,t); _endcard(c,t)
_M.overlay_extra=overlay_extra
