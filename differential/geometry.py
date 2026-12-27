import numpy as np, math
def rot(axis,a):
    x,y,z=np.array(axis,float)/np.linalg.norm(axis); c,s=math.cos(a),math.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def align(d):
    d=np.array(d,float); d/=np.linalg.norm(d); z=np.array([0,0,1.]); v=np.cross(z,d); n=np.linalg.norm(v)
    if n<1e-6: return np.eye(3) if d[2]>0 else rot((1,0,0),math.pi)
    return rot(v,math.atan2(n,z@d))
def loft(a,b,z0,z1):
    n=len(a); T=[]
    A=np.c_[a,np.full(n,z0)]; B=np.c_[b,np.full(n,z1)]
    ca=np.array([0,0,z0]); cb=np.array([0,0,z1])
    for i in range(n):
        j=(i+1)%n
        T+=[(A[i],A[j],B[j]),(A[i],B[j],B[i]),(ca,A[j],A[i]),(cb,B[i],B[j])]
    return np.array(T)
def circ(r,n=32):
    t=np.linspace(0,2*math.pi,n,endpoint=False); return np.c_[r*np.cos(t),r*np.sin(t)]
def gearprof(r,teeth,depth):
    P=[]
    for i in range(teeth):
        for f,k in ((0,-1),(.2,1),(.45,1),(.65,-1)):
            a=2*math.pi*(i+f)/teeth; rr=r+k*depth; P.append((rr*math.cos(a),rr*math.sin(a)))
    return np.array(P)
def cyl(r,z0,z1,n=32): return loft(circ(r,n),circ(r,n),z0,z1)
def box(sx,sy,sz):
    s=np.array([(-sx,-sy),(sx,-sy),(sx,sy),(-sx,sy)])/2; return loft(s,s,-sz/2,sz/2)
def ring(r0,r1,z0,z1,teeth,depth=.07):
    o=gearprof(r1,teeth,depth); n=len(o); t=np.arctan2(o[:,1],o[:,0]); i=np.c_[r0*np.cos(t),r0*np.sin(t)]
    O0=np.c_[o,np.full(n,z0)];O1=np.c_[o,np.full(n,z1)];I0=np.c_[i,np.full(n,z0)];I1=np.c_[i,np.full(n,z1)]
    T=[]
    for k in range(n):
        j=(k+1)%n
        for a,b,c,d in ((O0[k],O0[j],O1[j],O1[k]),(I0[j],I0[k],I1[k],I1[j]),(O1[k],O1[j],I1[j],I1[k]),(O0[j],O0[k],I0[k],I0[j])):
            T+=[(a,b,c),(a,c,d)]
    return np.array(T)
class Scene:
    def __init__(s): s.items=[]
    def add(s,T,color,R=np.eye(3),p=(0,0,0),flat=False):
        s.items.append((T@R.T+np.array(p,float),color,flat))
AX=align((1,0,0))
RED,ORANGE,BLUE,STEEL,GOLD,GREEN,DARK=(214,72,70),(240,150,45),(64,124,190),(165,170,185),(232,188,60),(70,160,120),(62,62,74)
def diff(c,dlt):
    L,Rr=c-dlt,c+dlt
    rs,rp=.7,.49; spin=-dlt*rs/rp
    sc=Scene()
    for s,ang,col,gc in ((-1,L,RED,RED),(1,Rr,ORANGE,ORANGE)):
        Q=rot((1,0,0),ang); A=align((-s,0,0))
        g=loft(gearprof(rs,20,.07),gearprof(rs*.66,20,.045),-.13,.13)
        sc.add(g,gc,Q@A,(s*rp,0,0))
        sc.add(cyl(.13,0,1,16)*np.array((1,1,1.75)),STEEL,Q@align((s,0,0)),(s*(rp+.1),0,0))
        sc.add(ring(.62,.93,-.18,.18,40,0),RUBBER,Q@AX,(s*2.45,0,0))
        sc.add(cyl(.62,-.08,.08),(215,218,228),Q@AX,(s*2.45,0,0))
        for q in range(3):
            B=Q@rot((1,0,0),q*2*math.pi/3)
            sc.add(box(.06,.55,.13),col if q==0 else STEEL,B,np.array((s*2.34,0,0))+B@np.array((0,.3,0)))
    C=rot((1,0,0),c)
    sc.add(ring(1.14,1.34,-.12,.12,44),GOLD,C@AX)
    for s in (1,-1):
        ud=C@np.array((0,s,0))
        S=rot(ud,spin)@align(-ud)
        g=loft(gearprof(rp,14,.07),gearprof(rp*.6,14,.045),-.12,.12)
        sc.add(g,GREEN,S,ud*rs)
        sc.add(box(.12,.62,.14),(250,250,240),S,ud*(rs+.01)+S@np.array((0,0,-.02)))
        sc.add(cyl(.09,0,.42,12),STEEL,align(ud),ud*.78)
    zc=-(1.41+.36)
    sc.add(loft(gearprof(.36,12,.07),gearprof(.36,12,.07),-.15,.15),(150,110,190),
           rot((1,0,0),-c*44/12)@AX,(0,0,zc))
    return sc


ASPHALT,WHITE,TRUNK,LEAF,LEAF2=(78,80,86),(235,235,228),(110,78,52),(72,128,62),(92,148,70)
GLASS,PAINT,LAMP,RUBBER=(48,70,92),(38,98,168),(250,240,200),(40,40,44)
PLINTH,TUFT,SHIRT,SKIN,HAIR=(226,218,200),(98,150,66),(210,80,66),(226,176,132),(60,40,32)
HILL,HILL2,CLOUD,AUTUMN=(150,184,140),(176,200,150),(255,255,255),(226,170,60)
def scenery(sc,cx,cz,r0,seed=7,near=True,base=-.2,t=0):
    """Hills, clouds, trees, grass and flowers around (cx, cz), outside radius r0."""
    rng=np.random.default_rng(seed); Z=align((0,1,0))
    def at(r,a): return (cx+r*math.cos(a),base,cz+r*math.sin(a))
    def blob(r,h,color,p,n=14):
        for k in range(3):
            q0,q1=k/3,(k+1)/3
            sc.add(loft(circ(r*math.cos(q0*1.45),n),circ(r*math.cos(q1*1.45),n),h*math.sin(q0*1.45),h*math.sin(q1*1.45)),color,Z,p)
    for i in range(14):
        a=i*2*math.pi/14+rng.random()*.2
        blob(8+rng.random()*4,3+rng.random()*3,HILL if i%2 else HILL2,at(38+rng.random()*6,a))
    for i in range(14):
        a=i*2*math.pi/14+rng.random()*.3+t*.012
        x,_,z=at(34,a); y=7+rng.random()*7
        for dx,r in ((-1.5,1.1),(0,1.7),(1.6,1.2)):
            blob(r,r*.9,CLOUD,(x-dx*math.sin(a),y,z+dx*math.cos(a)),10)
    for i in range(36):
        x,y,z=at(r0+4+rng.random()*9,i*2*math.pi/36+rng.random()*.15); k=.8+rng.random()*.7
        sc.add(cyl(.12*k,0,1.1*k,8),TRUNK,Z,(x,y,z))
        col=(LEAF,LEAF2,AUTUMN)[i%3]
        blob(.85*k,.8*k,col,(x,y+1.25*k,z),10)
        sc.add(loft(circ(.85*k,10),circ(.45*k,10),-.5*k,0),col,Z,(x,y+1.25*k,z))
    if near:
        for i in range(150):
            x,y,z=at(r0+rng.random()*7,rng.random()*2*math.pi)
            sc.add(loft(circ(.09,3),circ(.008,3),0,.25+rng.random()*.2),LEAF,Z,(x,y,z))
            if i%3==0: blob(.08,.08,(RED,GOLD,WHITE,(150,110,190))[i%4],(x+.2,y+.12,z),6)

def backdrop(sc,t=0):
    y=-1.45
    scenery(sc,0,0,11,11,near=False,base=y,t=t)
    sc.add(cyl(3.5,0,.08,64),PLINTH,align((0,1,0)),(0,y,0))
    rng=np.random.default_rng(5)
    for i in range(130):
        r=3.9+rng.random()*5; a=rng.random()*2*math.pi; x,z=r*math.cos(a),r*math.sin(a)
        sc.add(loft(circ(.07,5),circ(.01,5),0,.18+rng.random()*.14),TUFT,align((0,1,0)),(x,y,z))
        if i%2==0: sc.add(loft(circ(.11,8),circ(.05,8),0,.08),(RED,GOLD,WHITE,(150,110,190))[(i//2)%4],align((0,1,0)),(x+.2,y+.1,z))

def road(t):
    sc=Scene()
    def strip(r0,r1,a0,a1,y,color,n=90):
        T=[]
        for i in range(n):
            a=a0+(a1-a0)*i/n; b=a0+(a1-a0)*(i+1)/n
            p=lambda r,q:(r*math.cos(q)-5,y,-r*math.sin(q))
            T+=[(p(r0,a),p(r1,a),p(r1,b)),(p(r0,a),p(r1,b),p(r0,b))]
        sc.add(np.array(T),color,flat=True)
    Z=align((0,1,0))
    strip(2.9,7.3,-1.3,2.9,-.1,ASPHALT)
    for r in (3.05,7.15): strip(r-.05,r+.05,-1.3,2.9,-.09,WHITE)
    for i in range(18): strip(5.05,5.15,-1.3+i*.24,-1.18+i*.24,-.09,WHITE,4)
    for i in range(60):
        for r in (2.78,7.42): strip(r-.12,r+.12,-1.3+i*.07,-1.23+i*.07,-.05,RED if i%2 else WHITE,3)
    scenery(sc,-5,0,8.0,t=t)
    for r,n in ((1.3,9),):
        for i in range(n):
            q=i*2*math.pi/n; x,z=r*math.cos(q)-5,r*math.sin(q)
            sc.add(cyl(.06,0,.5,8),TRUNK,align((0,1,0)),(x,-.2,z))
            sc.add(loft(circ(.4,9),circ(.05,9),0,.7),LEAF2,align((0,1,0)),(x,.2,z))
    a0=.05; a=a0+min(t/3.8,1)*1.0
    strip(4.15,4.35,a0,a,-.07,RED); strip(5.85,6.05,a0,a,-.07,ORANGE)
    Ry=rot((0,1,0),a); c=np.array((5.1*math.cos(a)-5,0,-5.1*math.sin(a)))
    def put(T,color,loc,R=np.eye(3)): sc.add(T,color,Ry@R,c+Ry@np.array(loc,float))
    side=align((1,0,0))
    def prism(profile,width,color):
        P=np.array(profile,float)                      # (z, y) outline
        put(loft(P,P,-width/2,width/2),color,(0,0,0),np.array(((0,0,1),(0,1,0),(1,0,0))))
    prism([(-1.4,.35),(1.4,.35),(1.42,.8),(.8,.95),(-1.0,.95),(-1.42,.82)],1.5,PAINT)
    prism([(-.78,.93),(-.66,.93),(-.5,1.36),(-.6,1.36)],1.36,GLASS)      # windshield
    put(box(.46,.42,.26),SHIRT,(-.33,1.14,.12))                       # driver
    for k in range(3):
        a0_,a1_=-1.2+k*.8,-1.2+(k+1)*.8
        put(loft(circ(.2*math.cos(a0_),14),circ(.2*math.cos(a1_),14),.2*math.sin(a0_),.2*math.sin(a1_)),SKIN,(-.33,1.55,.1),align((0,1,0)))
    put(cyl(.21,0,.09,14),HAIR,(-.33,1.67,.1),align((0,1,0)))
    put(box(1.3,.3,.14),PAINT,(0,1.05,.62))
    for x in (-.5,.5):
        put(box(.32,.14,.05),LAMP,(x,.68,-1.43)); put(box(.32,.12,.05),RED,(x,.7,1.43))
    for x in (-.8,.8):
        for z in (-.9,.9):
            put(cyl(.4,-.15,.15,28),RUBBER,(x,.33,z),side)
            put(cyl(.23,-.17,.17,20),STEEL,(x,.33,z),side)
    return sc,c
