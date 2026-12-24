from eng import *
SKIN=rgb('#FBDCC6'); SKIN_D=rgb('#E9B9A0'); CHEEK=rgb('#F28C7E'); INK=rgb('#231B1C')
HAIR=rgb('#1F1A1F'); SILVER=rgb('#E2E0E6'); SILVER_D=rgb('#B9B6C4')
SCARF=rgb('#C8402F'); SCARF_D=rgb('#9E2C22')
SPEC={
 'kid':  dict(r=40,leg=34,torso=50,sw=58,hw=66,top=rgb('#E9B43E'),top_d=rgb('#C8922A'),bottom=rgb('#7A4C2C'),leg_c=SKIN,shoe=rgb('#9A5530'),hair='bob',scarf=True,arm=(26,24),limb=15,sock=True),
 'adult':dict(r=38,leg=66,torso=74,sw=62,hw=80,top=rgb('#F2E6D0'),top_d=rgb('#D8C6A8'),bottom=rgb('#D4622C'),leg_c=rgb('#3A2F38'),shoe=rgb('#7B4A2B'),hair='long',scarf=True,arm=(36,34),limb=15,coat=True),
 'gma':  dict(r=39,leg=56,torso=70,sw=66,hw=78,top=rgb('#3D4B8E'),top_d=rgb('#2E3A72'),bottom=rgb('#5A3A2C'),leg_c=rgb('#5A3A2C'),shoe=rgb('#222026'),hair='bun',scarf=False,arm=(34,32),limb=17),
 'young':dict(r=38,leg=66,torso=72,sw=60,hw=70,top=rgb('#F6F2EA'),top_d=rgb('#D9D3C8'),bottom=rgb('#262A3C'),leg_c=rgb('#262A3C'),shoe=rgb('#1E1C22'),hair='braid',scarf=False,arm=(35,33),limb=15,floral=True),
}
# stride amplitude as a fraction of leg length, per character build
STRIDE={'kid':0.34,'gma':0.33,'adult':0.36,'young':0.36}
SOCK=rgb('#FBF7EE')

def _arm_elbow(shx,shy,hx,hy,la,lb,side,bend_mode='auto'):
    """pick an anatomically plausible elbow.
    bend_mode: 'auto' (gravity-aware), 'down' (elbow hangs low), 'out' (elbow toward `side`)."""
    e_pos=ik(shx,shy,hx,hy,la,lb,bend=1); e_neg=ik(shx,shy,hx,hy,la,lb,bend=-1)
    dx,dy=hx-shx,hy-shy
    lowest=e_pos if e_pos[1]>=e_neg[1] else e_neg
    outer=e_pos if side*e_pos[0]>=side*e_neg[0] else e_neg
    if bend_mode=='down': return lowest
    if bend_mode=='out': return outer
    # reaching sideways / across the body / upward: let the elbow hang under gravity
    if abs(dx)>0.32*max(abs(dy),1.0) or dy<0.30*(la+lb): return lowest
    # arm hanging mostly downward: soft outward bend
    return outer

def _draw_arm(c,shx,shy,hx,hy,la,lb,side,col,col_d,lw,bend_mode='auto'):
    """soft picture-book sleeve: quadratic Bezier through a softened elbow, plus a round hand"""
    ex,ey=_arm_elbow(shx,shy,hx,hy,la,lb,side,bend_mode)
    mx,my=(shx+hx)/2,(shy+hy)/2
    ox,oy=ex-mx,ey-my; om=math.hypot(ox,oy); lim=0.36*(la+lb)
    if om>lim: ox,oy=ox*lim/om,oy*lim/om
    cx,cy=mx+ox*0.78,my+oy*0.78
    c.move_to(shx,shy); qto(c,cx,cy,hx,hy); stroke(c,col,lw,cap=cairo.LINE_CAP_ROUND)
    c.move_to(shx,shy); qto(c,cx,cy,hx,hy); stroke(c,col_d,1.5,0.38)
    circle(c,hx,hy,lw*0.48); paper(c,SKIN)
    return cx,cy

def char(c,kind,x,y,s=1.0,t=0.0,walk=None,face=1,back=False,sit=False,feet=None,hands=None,
         blink=None,front_arms=False,eyes='open',mouth='smile',tilt=0.0,look=0.0,wind=0.3,tear=-1,bob=0.0,hold=None,fan=None,blush=1.0,breath=True,dist=None,skip_arms=()):
    S=SPEC[kind]; r=S['r']
    gait=False; ab=0.0
    if dist is not None and not sit:
        A=STRIDE.get(kind,0.36)*S['leg']; pd=2*A*s/math.pi; walk=dist*face/pd; gait=True
        ab=abs(math.sin(walk))*1.7*s; bob=bob-ab
    c.save(); c.translate(x,y+bob); c.scale(s*face,s)
    leg=S['leg']; hip=0 if sit else -leg-6
    br=(math.sin(t*2.2)*1.2 if breath else 0)
    sh_y=hip-S['torso']+br; sw=S['sw']; hw=S['hw']
    # auto blink
    if blink is None:
        ph=(t*0.37+hash(kind)%7*0.13)%1.0; blink=1.0 if ph<0.035 else 0.0
    # ---- feet targets
    A=STRIDE.get(kind,0.36)*leg
    if feet is None:
        # seated and seen from behind: legs stretch forward (away from camera), hidden by body and ground
        if sit and back: feet=[]
        elif sit: feet=[(-14,leg*0.15+leg*0.8),(14,leg*0.15+leg*0.8)]
        elif gait:
            feet=[]
            for i,side in enumerate((-1,1)):
                q=(walk+(0 if i==0 else math.pi))%(2*math.pi)
                if q<math.pi: fx=A*(1-2*q/math.pi); lift=0
                else:
                    v=(q-math.pi)/math.pi; fx=-A+2*A*(v*v*(3-2*v)); lift=math.sin(v*math.pi)*leg*0.16
                feet.append((side*hw*0.12+fx,-6-lift+ab/s))
        elif walk is not None:
            feet=[]
            for i,side in enumerate((-1,1)):
                p=walk+(0 if i==0 else math.pi)
                feet.append((side*hw*0.18+math.sin(p)*leg*0.34, -6-max(0,math.cos(p))*leg*0.14))
        else: feet=[(-hw*0.2,-6),(hw*0.2,-6)]
    headx=look*r*0.15
    # ---- back hair (long / braid behind)
    hcy=sh_y-r*0.92
    def head_tr():
        c.translate(0,sh_y); c.rotate(math.radians(tilt)); c.translate(0,-sh_y)
    if S['hair'] in ('long',) and not back:
        c.save(); head_tr()
        sway=math.sin(t*1.7)*wind*6
        smooth(c,[(-r*1.12,hcy-r*0.1),(-r*0.95,hcy-r*0.95),(0,hcy-r*1.13),(r*0.95,hcy-r*0.95),(r*1.12,hcy-r*0.1),(r*1.18+sway,hcy+r*1.15),(r*0.4,hcy+r*1.3),(-r*0.4,hcy+r*1.3),(-r*1.18+sway,hcy+r*1.15)])
        paper(c,HAIR); c.restore()
    # ---- legs
    lw=S['limb']+2
    for i,(fx,fy) in enumerate(feet):
        side=-1 if i==0 else 1
        hx,hy=side*hw*0.2,hip-2
        a=b=(leg*0.52 if not sit else leg*0.5)
        kx,ky=ik(hx,hy,fx,fy,a,b,bend=-side if sit else 1)
        # soften the knee into a Bezier control point: straight when standing, gentle bend mid-stride
        cx,cy=lerp((hx+fx)/2,kx,0.62),lerp((hy+fy)/2,ky,0.62)
        lc=S['leg_c']
        c.move_to(hx,hy); qto(c,cx,cy,fx,fy); stroke(c,lc,lw)
        if S.get('sock'):
            # de Casteljau split at u so the sock follows the curved shin exactly
            u=0.52
            q0x,q0y=lerp(hx,cx,u),lerp(hy,cy,u); q1x,q1y=lerp(cx,fx,u),lerp(cy,fy,u)
            pmx,pmy=lerp(q0x,q1x,u),lerp(q0y,q1y,u)
            c.move_to(pmx,pmy); qto(c,q1x,q1y,fx,fy); stroke(c,SOCK,lw)
        # shoe: flat when planted, toe up while swinging forward, heel up while pushing off
        shoe_ang=0.0
        if not sit:
            lift_amt=max(0.0,-6-fy)
            k=clamp(lift_amt/(leg*0.08))
            fwd=clamp(0.5+(fx-side*hw*0.12)/(2*max(A,1.0)))
            shoe_ang=k*lerp(0.14,-0.12,fwd)
        ellipse(c,fx+2.5,fy+1.8,lw*0.78,lw*0.48,shoe_ang); paper(c,S['shoe'])
    # ---- arm targets (resolved before the body so back views can tuck the arms behind it)
    la,lb=S['arm']; shx=sw*0.42; shy=sh_y+8
    if hands is None and walk is None:
        if back and sit: hands=[(-hw*0.5,hip-6),(hw*0.5,hip-6)]  # resting on the grass beside the hips
        elif back: hands=[(-hw*0.48,shy+(la+lb)*0.8),(hw*0.48,shy+(la+lb)*0.8)]  # hanging along the sides
        else: hands=[(-sw*0.44,shy+(la+lb)*0.86),(sw*0.44,shy+(la+lb)*0.86)]
    if walk is not None and hands=='swing':
        hands=None
    if hands is None:
        # pendulum swing in counter-phase with the legs (gait feet follow cos(walk), walk-mode feet sin(walk))
        sp=math.sin(walk+(math.pi/2 if gait else 0.0))
        hy0=shy+(la+lb)*0.84
        def _swing(v): return -(max(0.0,v)*6.0+max(0.0,-v)*3.0)  # forward swing rises a little higher
        hands=[(-sw*0.44-sp*13,hy0+_swing(-sp)),(sw*0.44+sp*13,hy0+_swing(sp))]
    def draw_arms():
        for i,(hx,hy) in enumerate(hands):
            side=-1 if i==0 else 1
            if i in skip_arms: continue
            _draw_arm(c,side*shx,shy,hx,hy,la,lb,side,S['top'],S['top_d'],S['limb'])
    # back view: arms sit under the torso so only the sleeve edges and hands peek out at the sides
    if back: draw_arms()
    # ---- body
    top=S['top']; hem=hip+(6 if not S.get('coat') else 34)
    if sit: hem=hip+6
    if sit and back:
        # seat seen from behind: hips/thighs spread slightly wider than the waist
        ellipse(c,0,hip+1,hw*0.56,7); paper(c,S['bottom'])
    if kind=='kid':
        smooth(c,[(-hw*0.36,hip-6),(hw*0.36,hip-6),(hw*0.4,hip+10),(4,hip+12),(-4,hip+12),(-hw*0.4,hip+10)]); paper(c,S['bottom'])
    if S.get('coat'):
        smooth(c,[(-hw*0.36,hip-4),(hw*0.36,hip-4),(hw*0.42,hip+(26 if not sit else 14)),(-hw*0.42,hip+(26 if not sit else 14))]); paper(c,S['bottom'])
    if kind in ('gma','young'):
        smooth(c,[(-hw*0.36,hip-8),(hw*0.36,hip-8),(hw*0.34,hip+6),(-hw*0.34,hip+6)]); paper(c,S['bottom'])
    body=[(-sw*0.38,sh_y+2),(-sw*0.2,sh_y-3),(sw*0.2,sh_y-3),(sw*0.38,sh_y+2),(hw*0.5,hem-6),(hw*0.46,hem+2),(-hw*0.46,hem+2),(-hw*0.5,hem-6)]
    smooth(c,body,tension=0.35); paper(c,top)
    if S.get('floral'):
        c.save(); smooth(c,body,tension=0.35); c.clip()
        rr=random.Random(3)
        for k in range(46):
            fx,fy=rr.uniform(-hw*0.55,hw*0.55),rr.uniform(sh_y,hem)
            for q in range(5):
                an=q*1.2566; circle(c,fx+math.cos(an)*2.6,fy+math.sin(an)*2.6,1.7)
            fill(c,rgb('#4C61AA'))
        c.restore()
    if kind=='kid':
        c.move_to(-hw*0.47,hem-6); c.line_to(hw*0.47,hem-6); stroke(c,S['top_d'],3,0.8)
    if S.get('coat') and not back:
        c.move_to(-4,sh_y+4); c.line_to(-10,sh_y+30); c.line_to(-3,hem); stroke(c,S['top_d'],2.5)
        for k in range(3): circle(c,8,sh_y+34+k*22,3.2); fill(c,rgb('#7B4A2B'))
        if not sit:
            c.move_to(-hw*0.48,hem-14); c.line_to(-hw*0.5,hem+2); stroke(c,S['top_d'],2)
    if kind=='gma' and not back:
        c.move_to(0,sh_y); c.curve_to(10,sh_y+10,14,sh_y+18,sw*0.25,sh_y+22); stroke(c,S['top_d'],2.5)
        for k in range(3):
            yy=sh_y+16+k*16; c.move_to(sw*0.05,yy); c.line_to(sw*0.28,yy); stroke(c,rgb('#E9D9B0'),2.4)
            circle(c,sw*0.29,yy,2.4); fill(c,rgb('#E9D9B0'))
    if kind=='young' and not back:
        c.move_to(0,sh_y); c.curve_to(9,sh_y+8,12,sh_y+16,sw*0.24,sh_y+20); stroke(c,rgb('#4C61AA'),2.2)
    if back and kind!='kid':
        # plain cut-paper back: only a faint shoulder yoke (plus the coat's centre-back vent)
        c.move_to(-sw*0.34,sh_y+12); qto(c,0,sh_y+20,sw*0.34,sh_y+12); stroke(c,S['top_d'],1.6,0.35)
        if S.get('coat') and not sit:
            c.move_to(0,hem-30); c.line_to(0,hem); stroke(c,S['top_d'],1.6,0.4)
    # ---- arms
    if not back: draw_arms()
    if front_arms: arms_saved=hands
    if hold and not front_arms: hold(c,(hands[0][0]+hands[1][0])/2,(hands[0][1]+hands[1][1])/2)
    # ---- scarf
    if S['scarf'] and not back:
        rrect(c,-sw*0.42,sh_y-9,sw*0.84,17,8); paper(c,SCARF)
        pts=[]
        for k in range(7):
            u=k/6; wv=math.sin(t*4.5-u*3.5)*wind*14*u
            pts.append((sw*0.18+wv+u*(6+wind*20*u),sh_y+2+u*(44 if kind=='kid' else 56)))
        L=[];R=[]
        for k in range(len(pts)):
            a=pts[max(0,k-1)]; b=pts[min(len(pts)-1,k+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy)+1e-6
            nx,ny=-dy/d,dx/d; w1=11-k*0.5
            L.append((pts[k][0]+nx*w1,pts[k][1]+ny*w1)); R.append((pts[k][0]-nx*w1,pts[k][1]-ny*w1))
        smooth(c,L+R[::-1],tension=0.3); paper(c,SCARF)
        for k in range(1,len(pts)-1,2):
            c.move_to(*L[k]); c.line_to(*R[k]); stroke(c,SCARF_D,1.3,0.5)
        ex,ey=pts[-1]
        for q in range(-3,4): c.move_to(ex+q*2.4,ey+6); c.line_to(ex+q*2.6+wind*3,ey+13); stroke(c,SCARF_D,1.6)
        c.move_to(-sw*0.35,sh_y); c.line_to(sw*0.35,sh_y); stroke(c,SCARF_D,1.4,0.6)
    if S['scarf'] and back:
        # wrapped snugly round the back of the neck: a collar band that follows the shoulder line, no hanging tail
        smooth(c,[(-sw*0.42,sh_y+3),(-sw*0.3,sh_y-8),(0,sh_y-11),(sw*0.3,sh_y-8),(sw*0.42,sh_y+3),(sw*0.28,sh_y+8),(0,sh_y+6),(-sw*0.28,sh_y+8)],tension=0.4); paper(c,SCARF)
        c.move_to(-sw*0.33,sh_y+1); qto(c,0,sh_y-5,sw*0.33,sh_y+1); stroke(c,SCARF_D,1.4,0.55)
    # ---- head
    c.save(); head_tr()
    if not (back and S['scarf']): circle(c,0,sh_y-4,9); fill(c,SKIN_D)  # the scarf covers the nape from behind
    hcx=headx*0.3
    if back:
        _hair_back(c,S,kind,r,hcx,hcy,t,wind); c.restore(); c.restore(); return
    if S['hair']=='bob':
        smooth(c,[(-r*1.14,hcy+r*0.62),(-r*1.18,hcy-r*0.2),(-r*0.85,hcy-r*1.0),(0,hcy-r*1.18),(r*0.85,hcy-r*1.0),(r*1.18,hcy-r*0.2),(r*1.14,hcy+r*0.62),(r*0.6,hcy+r*0.72),(-r*0.6,hcy+r*0.72)],tension=0.45); paper(c,HAIR)
    if S['hair']=='bun':
        circle(c,hcx,hcy-r*1.12,r*0.36); paper(c,SILVER)
        c.save(); circle(c,hcx,hcy-r*1.12,r*0.36); c.clip()
        for q in range(4): c.arc(hcx,hcy-r*1.12,r*(0.1+q*0.07),3.6,5.8); stroke(c,SILVER_D,1.4,0.7)
        c.restore()
        smooth(c,[(-r*1.08,hcy+r*0.25),(-r*1.02,hcy-r*0.55),(0,hcy-r*1.08),(r*1.02,hcy-r*0.55),(r*1.08,hcy+r*0.25),(r*0.6,hcy+r*0.15),(-r*0.6,hcy+r*0.15)]); paper(c,SILVER)
    if S['hair']=='braid':
        smooth(c,[(-r*1.08,hcy+r*0.3),(-r*1.02,hcy-r*0.6),(0,hcy-r*1.1),(r*1.02,hcy-r*0.6),(r*1.08,hcy+r*0.3),(r*0.6,hcy+r*0.2),(-r*0.6,hcy+r*0.2)]); paper(c,HAIR)
    # ears
    if S['hair'] in ('bun','braid'):
        for sd in (-1,1): ellipse(c,sd*r*0.97+hcx*0.5,hcy+r*0.12,r*0.16,r*0.21); paper(c,SKIN_D)
    # face
    circle(c,hcx*0.5,hcy,r); paper(c,SKIN,edge=0)
    fx=hcx+headx
    # wrinkles
    if kind=='gma':
        c.arc(fx,hcy-r*0.3,r*0.2,math.radians(215),math.radians(325)); stroke(c,SKIN_D,1.3,0.6)
    # eyes
    ey=hcy+r*0.12; ex=r*0.36
    for sd in (-1,1):
        X=fx+sd*ex
        if eyes=='happy':
            c.arc(X,ey+4,r*0.12,math.pi*1.1,math.pi*1.9); stroke(c,INK,3)
        elif eyes=='closed' or blink>0.5:
            c.arc(X,ey-2,r*0.12,math.pi*0.15,math.pi*0.85); stroke(c,INK,2.8)
        else:
            ellipse(c,X,ey,r*0.105,r*0.135); fill(c,INK)
            circle(c,X+r*0.035,ey-r*0.05,r*0.04); fill(c,(1,1,1))
        if kind=='gma':
            c.arc(X,ey-r*0.26,r*0.12,math.pi*1.2,math.pi*1.8); stroke(c,SILVER_D,1.8,0.8)
    # cheeks
    for sd in (-1,1): circle(c,fx+sd*r*0.58,hcy+r*0.4,r*0.18); fill(c,CHEEK,0.55*blush)
    # mouth
    my=hcy+r*0.45
    if mouth=='smile': c.arc(fx,my-r*0.08,r*0.13,math.pi*0.2,math.pi*0.8); stroke(c,rgb('#7A2E2A'),2.6)
    elif mouth=='open' or mouth=='sing':
        ellipse(c,fx,my,r*0.12,r*0.1 if mouth=='open' else r*0.08+r*0.05*abs(math.sin(t*6))); fill(c,rgb('#8A2F2E'))
        ellipse(c,fx,my+r*0.05,r*0.07,r*0.035); fill(c,rgb('#E77F7C'))
    elif mouth=='laugh':
        c.move_to(fx-r*0.17,my-r*0.04); c.curve_to(fx-r*0.15,my+r*0.2,fx+r*0.15,my+r*0.2,fx+r*0.17,my-r*0.04); c.close_path(); fill(c,rgb('#8A2F2E'))
    elif mouth=='o': circle(c,fx,my,r*0.06); fill(c,rgb('#8A2F2E'))
    if tear>=0:
        for sd in (-1,1):
            ty=ey+r*0.15+tear*r*0.45
            c.move_to(fx+sd*ex,ty-7); c.curve_to(fx+sd*ex+5,ty,fx+sd*ex+4,ty+5,fx+sd*ex,ty+5); c.curve_to(fx+sd*ex-4,ty+5,fx+sd*ex-5,ty,fx+sd*ex,ty-7)
            fill(c,rgb('#9FD3F2'),0.9*clamp(1-tear*0.6))
    # front hair
    if S['hair']=='bob':
        pts=[(-r*1.1,hcy+r*0.1),(-r*1.05,hcy-r*0.55),(-r*0.6,hcy-r*1.05),(0,hcy-r*1.16),(r*0.6,hcy-r*1.05),(r*1.05,hcy-r*0.55),(r*1.1,hcy+r*0.1)]
        smooth(c,pts,closed=False); c.line_to(r*0.92,hcy-r*0.28)
        for q in range(8,-1,-1): c.line_to(-r*0.92+q*r*0.23+headx*0.3,hcy-r*(0.3 if q%2 else 0.24))
        c.close_path(); paper(c,HAIR)
    if S['hair']=='long':
        pts=[(-r*1.12,hcy+r*0.3),(-r*1.05,hcy-r*0.55),(-r*0.6,hcy-r*1.07),(0,hcy-r*1.16),(r*0.6,hcy-r*1.07),(r*1.05,hcy-r*0.55),(r*1.12,hcy+r*0.3)]
        smooth(c,pts,closed=False); c.line_to(r*0.86,hcy-r*0.05); c.curve_to(r*0.6,hcy-r*0.5,r*0.2,hcy-r*0.36,0+headx*0.3,hcy-r*0.32)
        c.curve_to(-r*0.3,hcy-r*0.3,-r*0.7,hcy-r*0.45,-r*0.86,hcy-r*0.05); c.close_path(); paper(c,HAIR)
    if S['hair']=='bun':
        c.move_to(-r*1.0,hcy-r*0.1); c.curve_to(-r*0.9,hcy-r*0.85,-r*0.2,hcy-r*1.1,0,hcy-r*1.05); c.curve_to(r*0.4,hcy-r*1.1,r*0.95,hcy-r*0.85,r*1.0,hcy-r*0.1)
        c.curve_to(r*0.8,hcy-r*0.55,r*0.3,hcy-r*0.72,0,hcy-r*0.6); c.curve_to(-r*0.3,hcy-r*0.72,-r*0.8,hcy-r*0.55,-r*1.0,hcy-r*0.1); c.close_path(); paper(c,SILVER)
        for q in range(3): c.move_to(-r*0.5+q*r*0.3,hcy-r*0.95); c.curve_to(-r*0.4+q*r*0.3,hcy-r*0.8,-r*0.6+q*r*0.3,hcy-r*0.7,-r*0.75+q*r*0.35,hcy-r*0.45); stroke(c,SILVER_D,1.4,0.7)
    if S['hair']=='braid':
        c.move_to(-r*1.0,hcy-r*0.05); c.curve_to(-r*0.95,hcy-r*0.9,-r*0.2,hcy-r*1.12,0,hcy-r*1.06); c.curve_to(r*0.2,hcy-r*1.12,r*0.95,hcy-r*0.9,r*1.0,hcy-r*0.05)
        c.curve_to(r*0.8,hcy-r*0.6,r*0.25,hcy-r*0.62,0,hcy-r*0.78); c.curve_to(-r*0.25,hcy-r*0.62,-r*0.8,hcy-r*0.6,-r*1.0,hcy-r*0.05); c.close_path(); paper(c,HAIR)
        for sd in (-1,1):
            bx,by=sd*r*0.88,hcy+r*0.4
            for k in range(7):
                sw_=math.sin(t*2.0-k*0.45+sd)*wind*5*k/6
                ellipse(c,bx+sw_+sd*k*0.6,by+k*r*0.27,r*0.17-k*0.4,r*0.17,0.3*sd); paper(c,HAIR,edge=0.35)
            k=7; sw_=math.sin(t*2.0-k*0.45+sd)*wind*5
            circle(c,bx+sw_+sd*4,by+6.3*r*0.27+4,3.6); fill(c,SCARF)
            c.move_to(bx+sw_+sd*4,by+6.3*r*0.27+6); c.line_to(bx+sw_+sd*7,by+6.3*r*0.27+18); c.line_to(bx+sw_+sd*1,by+6.3*r*0.27+18); c.close_path(); fill(c,HAIR)
    c.restore()
    if fan is not None:
        hx,hy=hands[1]; c.save(); c.translate(hx,hy); c.rotate(math.radians(fan))
        c.move_to(0,4); c.line_to(0,-20); stroke(c,rgb('#8C6A3A'),4)
        ellipse(c,0,-44,27,30); paper(c,rgb('#D9BE82'))
        for q in range(7):
            an=math.radians(-75+q*25); c.move_to(0,-20); c.line_to(math.sin(an)*26,-44-math.cos(an)*28); stroke(c,rgb('#B89858'),1.6)
        c.restore(); circle(c,hx,hy,S['limb']*0.5); paper(c,SKIN)
    if front_arms:
        for i,(hx,hy) in enumerate(hands):
            side=-1 if i==0 else 1
            _draw_arm(c,side*shx,shy,hx,hy,la,lb,side,S['top'],S['top_d'],S['limb'])
        if hold: hold(c,(hands[0][0]+hands[1][0])/2,(hands[0][1]+hands[1][1])/2)
    c.restore()

def _hair_back(c,S,kind,r,hx,hcy,t,wind):
    if S['hair']=='bob':
        smooth(c,[(-r*1.14,hcy+r*0.62),(-r*1.18,hcy-r*0.2),(-r*0.85,hcy-r*1.0),(0,hcy-r*1.18),(r*0.85,hcy-r*1.0),(r*1.18,hcy-r*0.2),(r*1.14,hcy+r*0.62),(0,hcy+r*0.8)],tension=0.45); paper(c,HAIR)
    elif S['hair']=='long':
        sway=math.sin(t*1.7)*wind*6
        smooth(c,[(-r*1.12,hcy-r*0.1),(-r*0.95,hcy-r*0.95),(0,hcy-r*1.13),(r*0.95,hcy-r*0.95),(r*1.12,hcy-r*0.1),(r*1.18+sway,hcy+r*1.15),(0,hcy+r*1.35),(-r*1.18+sway,hcy+r*1.15)]); paper(c,HAIR)
    elif S['hair']=='bun':
        circle(c,0,hcy,r*1.04); paper(c,SILVER); circle(c,0,hcy-r*0.55,r*0.42); paper(c,SILVER)
        circle(c,0,hcy-r*0.55,r*0.44); stroke(c,SILVER_D,1.5,0.8)
        rrect(c,-r*0.42,hcy-r*0.3,r*0.84,5,2); fill(c,rgb('#3D4B8E'))
    elif S['hair']=='braid':
        circle(c,0,hcy,r*1.05); paper(c,HAIR)
        c.move_to(0,hcy-r); c.line_to(0,hcy+r*0.5); stroke(c,rgb('#3A3338'),1.5)
        for sd in (-1,1):
            for k in range(7):
                sw_=math.sin(t*2.0-k*0.45+sd)*wind*5*k/6
                ellipse(c,sd*r*0.35+sw_,hcy+r*0.7+k*r*0.27,r*0.17,r*0.17); paper(c,HAIR,edge=0.35)
            circle(c,sd*r*0.35,hcy+r*0.7+7*r*0.27,3.6); fill(c,SCARF)

def fan_prop(c,x,y,ang,s=1.0):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(math.radians(ang))
    c.move_to(0,0); c.line_to(0,-20); stroke(c,rgb('#8C6A3A'),4)
    ellipse(c,0,-44,27,30); paper(c,rgb('#D9BE82'))
    for q in range(7):
        an=math.radians(-75+q*25); c.move_to(0,-20); c.line_to(math.sin(an)*26,-44-math.cos(an)*28); stroke(c,rgb('#B89858'),1.6)
    c.restore()
def shoulder_w(kind,x,y,s,face=1,t=0.0,i=1,sit=False,breath=True):
    S=SPEC[kind]; leg=S['leg']; hip=0 if sit else -leg-6
    br=(math.sin(t*2.2)*1.2 if breath else 0); sh_y=hip-S['torso']+br
    side=-1 if i==0 else 1
    return (x+side*S['sw']*0.42*s*face, y+(sh_y+8)*s)
def char_arm(c,kind,x,y,s,face,i,hand_w,t=0.0,sit=False,hand_only=False,bend_mode='auto'):
    """draw one arm in world coords from shoulder to world hand position"""
    S=SPEC[kind]; la,lb=S['arm']
    c.save(); c.translate(x,y); c.scale(s*face,s)
    leg=S['leg']; hip=0 if sit else -leg-6
    sh_y=hip-S['torso']+math.sin(t*2.2)*1.2; side=-1 if i==0 else 1
    shx,shy=side*S['sw']*0.42,sh_y+8
    hx,hy=(hand_w[0]-x)/(s*face),(hand_w[1]-y)/s
    if not hand_only:
        _draw_arm(c,shx,shy,hx,hy,la,lb,side,S['top'],S['top_d'],S['limb'],bend_mode)
    else:
        circle(c,hx,hy,S['limb']*0.48); paper(c,SKIN)
    c.restore()
