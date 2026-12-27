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
def ring(r0,r1,z0,z1,teeth):
    o=gearprof(r1,teeth,.07); n=len(o); t=np.arctan2(o[:,1],o[:,0]); i=np.c_[r0*np.cos(t),r0*np.sin(t)]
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
def diff(t):
    w0=2.4; turn=np.clip((t-6.4)/.8,0,1)
    k=.45
    tt=t-4; c=w0*tt
    u=max(t-6.4,0); dlt=k*w0*(u*u/1.6 if u<.8 else u-.4)
    L,Rr=c-dlt,c+dlt
    rs,rp=.7,.49; spin=-dlt*rs/rp
    sc=Scene()
    for s,ang,col,gc in ((-1,L,RED,RED),(1,Rr,ORANGE,ORANGE)):
        Q=rot((1,0,0),ang); A=align((-s,0,0))
        g=loft(gearprof(rs,20,.07),gearprof(rs*.66,20,.045),-.13,.13)
        sc.add(g,gc,Q@A,(s*rp,0,0))
        sc.add(cyl(.13,0,1,16)*np.array((1,1,1.75)),STEEL,Q@align((s,0,0)),(s*(rp+.1),0,0))
        sc.add(ring(.62,.9,-.18,.18,40),DARK,Q@AX,(s*2.45,0,0))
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
    return sc,turn,dlt

