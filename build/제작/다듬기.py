"""외곽선 다듬기. 불 연산이 남긴 잔점을 지우고, 하나였을 곡선이 갈린 곳은 다시 잇고, 극점에 점을 두고, 매끄러워야 할 이음매는 두 손잡이를 한 줄에 맞춘 뒤 정수 자리에 앉힌다.
  from 다듬기 import tidy_cs;  tidy_cs(p,폭)      cs(p,폭) 대신
  python 다듬기.py 4            4번 표본으로 앞뒤를 견준다(점, 꺾임, 잔 토막, 어긋난 거리)
점은 복소수, 토막은 (a,b) 곧은 선 또는 (a,c,d,b) 곡선"""
import math,sys
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
AXES=(1+0j,1j,-1+0j,-1j); DEG=180/math.pi
def cr(a,b): return a.real*b.imag-a.imag*b.real
def dt(a,b): return a.real*b.real+a.imag*b.imag
def un(v): n=abs(v); return v/n if n>1e-9 else 0j
def turn(a,b): return abs(math.atan2(cr(a,b),dt(a,b)))*DEG
def read(p):
    r=RecordingPen(); p.draw(r); C=[]; s=[]; cur=st=0j
    def end():
        if s and abs(cur-st)>1e-6: s.append((cur,st))
        if s: C.append(s)
    for o,a in r.value:
        q=[complex(*z) for z in a if z is not None]
        if o=='moveTo': s=[]; cur=st=q[0]
        elif o=='lineTo':
            if abs(q[0]-cur)>1e-6: s.append((cur,q[0])); cur=q[0]
        elif o=='curveTo': s.append((cur,q[0],q[1],q[2])); cur=q[2]
        elif o=='qCurveTo':
            on=[]; 
            for i,c in enumerate(q[:-1]): e=q[-1] if i==len(q)-2 else (c+q[i+1])/2; on.append((c,e))
            for c,e in on: s.append((cur,cur+(c-cur)*2/3,e+(c-e)*2/3,e)); cur=e
        elif o in('closePath','endPath'): end(); s=[]
    return C
def flat(s):
    """곧은 선이나 다름없는 곡선"""
    if len(s)<4: return True
    a,c,d,b=s; u=un(b-a); return u!=0 and abs(cr(u,c-a))<.12 and abs(cr(u,d-a))<.12 and dt(u,c-a)>-.1 and dt(u,b-d)>-.1
def t0(s):
    for q in s[1:]:
        if abs(q-s[0])>.02: return un(q-s[0])
    return 0j
def t1(s):
    for q in s[-2::-1]:
        if abs(s[-1]-q)>.02: return un(s[-1]-q)
    return 0j
def ev(s,t):
    if len(s)==2: return s[0]+(s[1]-s[0])*t
    m=1-t; return m*m*m*s[0]+3*t*m*m*s[1]+3*t*t*m*s[2]+t*t*t*s[3]
def dv(s,t):
    m=1-t; return 3*m*m*(s[1]-s[0])+6*m*t*(s[2]-s[1])+3*t*t*(s[3]-s[2])
def split(s,t):
    a,b,c,d=s; e=a+(b-a)*t; f=b+(c-b)*t; g=c+(d-c)*t; h=e+(f-e)*t; i=f+(g-f)*t; j=h+(i-h)*t; return (a,e,h,j),(j,i,g,d)
def mv0(s,p):
    d=p-s[0]; return (p,s[1]) if len(s)==2 else (p,s[1]+d,s[2],s[3])
def mv1(s,p):
    d=p-s[-1]; return (s[0],p) if len(s)==2 else (s[0],s[1],s[2]+d,p)
def small(S,tiny):
    """잔 토막을 이웃에 넘긴다. 양옆이 곧은 선이면 두 선이 만나는 곳으로"""
    ch=True
    while ch and len(S)>3:
        ch=False
        for i,s in enumerate(S):
            if abs(s[-1]-s[0])<tiny and (len(s)==2 or abs(s[1]-s[0])+abs(s[2]-s[1])+abs(s[3]-s[2])<tiny*1.6):
                n=len(S); a,b=S[i-1],S[(i+1)%n]; m=(s[0]+s[-1])/2; u,v=t1(a),t0(b); k=cr(u,v)
                if len(a)==2 and len(b)==2 and abs(k)>.12:
                    q=a[1]+u*(cr(b[0]-a[1],v)/k)
                    if abs(q-m)<tiny*1.8: m=q
                elif len(a)==2 and abs(a[1]-a[0])>12: m=s[0]
                elif len(b)==2 and abs(b[1]-b[0])>12: m=s[-1]
                S[i-1]=mv1(a,m); S[(i+1)%n]=mv0(b,m); del S[i]; ch=True; break
    return S
def lines(S,tol=.45):
    """한 줄로 이어지는 곧은 선들을 하나로"""
    i=0
    while i<len(S) and len(S)>3:
        a,b=S[i-1],S[i]
        if len(a)==2 and len(b)==2:
            u=un(b[1]-a[0])
            if u!=0 and abs(cr(u,a[1]-a[0]))<tol and dt(un(a[1]-a[0]),un(b[1]-b[0]))>.5: S[i-1]=(a[0],b[1]); del S[i]; i=max(0,i-1); continue
        i+=1
    return S
def ax(u,lim):
    """축에서 lim도 안이면 그 축"""
    for a in AXES:
        if dt(u,a)>.9 and abs(cr(u,a))*DEG<lim: return a
    return u
def soften(S,lim,cap):
    """얕게 꺾인 이음매의 두 방향을 하나로. 곧은 선이 끼면 그 선을 따른다"""
    n=len(S)
    for i in range(n):
        a,b=S[i-1],S[i]; la,lb=len(a)>2,len(b)>2
        if not(la or lb): continue
        u,v=t1(a),t0(b); 
        if u==0 or v==0: continue
        g=turn(u,v)
        if g>lim: continue
        ha=abs(a[-1]-a[-2]) if la else 0; hb=abs(b[1]-b[0]) if lb else 0
        if not la: d=u
        elif not lb: d=v
        else: d=ax(un(u*ha+v*hb),1.3)
        if (la and .42*ha*abs(cr(u,d))>cap) or (lb and .42*hb*abs(cr(v,d))>cap): continue
        if la: S[i-1]=(a[0],a[1],a[3]-d*ha,a[3])
        if lb: S[i]=(b[0],b[0]+d*hb,b[2],b[3])
    return S
def samples(s,n=6):
    o=[]
    for k in range(1,n):
        t=k/n; d=un(dv(s,t))
        if d!=0: o.append((t,ev(s,t),d*1j))
    return o
def miss(c,Q):
    """Q의 점들이 곡선에서 떨어진 실제 거리. 가장 가까운 자리를 두 걸음 만에 찾는다"""
    m=0
    for t,q,n in Q:
        if abs(ev(c,t)-q)>14: return 99
        m=max(m,abs(ev(c,near(c,near(c,t,q),q))-q))
    return m
def fit(p0,u,v,p3,Q,x,y):
    """양 끝과 두 방향을 묶어 두고 손잡이 길이만 맞춘다"""
    a=b=c=e=f=0
    for t,q,n in Q:
        m=1-t; k0=3*t*m*m; k1=3*t*t*m; r=dt(q-(m*m*m+k0)*p0-(k1+t*t*t)*p3,n); g=k0*dt(u,n); h=-k1*dt(v,n); a+=g*g; b+=g*h; c+=h*h; e+=g*r; f+=h*r
    # 처음 값에 살짝 붙들어 둔다
    w=.002*(a+c)/2+1e-9; a+=w; c+=w; e+=w*x; f+=w*y; d=a*c-b*b
    if abs(d)<1e-12: return None
    x,y=(e*c-b*f)/d,(a*f-b*e)/d; return (p0,p0+u*x,p3-v*y,p3) if x>.5 and y>.5 else None
def joinup(S,tol,lim=1.2):
    """매끄럽게 이어진 두 곡선이 한 곡선으로 그려지면 하나로"""
    if len(S)<3: return S
    Z=[samples(s) if len(s)>2 else None for s in S]; i=0; stop=0
    while i<len(S) and len(S)>2 and stop<400:
        stop+=1; a,b=S[i-1],S[i]
        if len(a)<4 or len(b)<4:
            # 짧은 직선이 곡선에 매끄럽게 붙어 있으면 곡선으로 보고 이어 본다
            if len(a)+len(b)==6:
                l=i-1 if len(a)==2 else i; q=S[l]; u,v=t1(a),t0(b)
                if abs(q[1]-q[0])<16 and u!=0 and v!=0 and turn(u,v)<lim: S[l]=(q[0],q[0]+(q[1]-q[0])/3,q[0]+(q[1]-q[0])*2/3,q[1]); Z[l]=samples(S[l]); stop+=1; continue
            i+=1; continue
        u,v=t1(a),t0(b); s0,s3=t0(a),t1(b)
        if turn(u,v)>lim or 0 in(u,v,s0,s3): i+=1; continue
        w=turn(s0,u)+turn(v,s3)
        if w>96 or cr(s0,u)*cr(v,s3)<-1e-3: i+=1; continue
        if w>14 and any(dt(u,x)>.9 and abs(cr(u,x))*DEG<1 for x in AXES): i+=1; continue      # 극점은 남긴다
        ha,hb=abs(a[3]-a[2]),abs(b[1]-b[0]); s=ha/(ha+hb) if ha+hb>1e-6 else .5; s=min(.97,max(.03,s))
        Q=[(t*s,q,n) for t,q,n in Z[i-1]]+[(s,a[3],u*1j)]+[(s+(1-s)*t,q,n) for t,q,n in Z[i]]
        x,y=abs(a[1]-a[0])/s,abs(b[3]-b[2])/(1-s); c=(a[0],a[0]+s0*x,b[3]-s3*y,b[3]); e=miss(c,Q)
        if e>tol*.35:
            for _ in range(2):
                f=fit(a[0],s0,s3,b[3],Q,x,y)
                if f is None: break
                g=miss(f,Q)
                if g<e: c,e=f,g; x,y=abs(f[1]-f[0]),abs(f[3]-f[2])
                Q=[(near(c,t,q),q,n) for t,q,n in Q]
                g=miss(c,Q); e=g if g<e else e
        L=abs(b[3]-a[0])
        if e<tol and max(abs(c[1]-c[0]),abs(c[3]-c[2]))<L*1.15:
            S[i-1]=c; Z[i-1]=Q; del S[i]; del Z[i]; i=max(0,i-1); continue
        i+=1
    return S
def near(c,t,q):
    """q에서 가장 가까운 곡선 자리로 t를 한 걸음 옮긴다"""
    e=ev(c,t)-q; d=dv(c,t); k=dt(d,d); return min(.999,max(.001,t-dt(e,d)/k)) if k>1e-6 else t
def extremes(S,least=1.0):
    """곡선 안에 숨은 가장 바깥 점을 점으로 꺼낸다"""
    o=[]
    for s in S:
        if len(s)<4: o.append(s); continue
        T=[]
        for f in(lambda z:z.real,lambda z:z.imag):
            a,b,c,d=map(f,s); A=-a+3*b-3*c+d; B=2*(a-2*b+c); C=b-a; r=[]; A3=A
            if abs(A3)<1e-9: r=[-C/B] if abs(B)>1e-9 else []
            else:
                D=B*B-4*A3*C
                if D>=0: q=math.sqrt(D); r=[(-B+q)/(2*A3),(-B-q)/(2*A3)]
            for t in r:
                if .04<t<.96:
                    v=f(ev(s,t))
                    if min(abs(v-a),abs(v-d))>least and (v>max(a,d) or v<min(a,d)): T.append(t)
        T=sorted(T); T=[t for i,t in enumerate(T) if not i or t-T[i-1]>.05]; r=s; z=0
        for t in T:
            x,r=split(r,(t-z)/(1-z)); z=t; k=ax(un(x[3]-x[2]),4); x=(x[0],x[1],x[3]-k*abs(x[3]-x[2]),x[3]); r=(r[0],r[0]+k*abs(r[1]-r[0]),r[2],r[3]); o.append(x)
        o.append(r)
    return o
def seat(v,d,l):
    """d 방향으로 길이 l인 손잡이를 정수 자리에. 방향을 먼저 지키고 길이는 조금 양보한다"""
    if d.real==0 or d.imag==0: return d*max(1,round(l))
    best=None
    for k in range(-3,4):
        z=d*max(1,l+k*.8); X,Y=round(z.real),round(z.imag)
        for x in(X-1,X,X+1):
            for y in(Y-1,Y,Y+1):
                q=complex(x,y); m=abs(q)
                if m<.9 or dt(q,d)<=0: continue
                e=abs(cr(d,q))/m*DEG; c=max(0,e-.2)+.22*abs(q-d*l)
                if best is None or c<best[0]: best=(c,q)
    return best[1]
def spots(d,l):
    """d 방향, 길이 l 둘레의 정수 자리들"""
    o=set()
    for k in range(-4,5):
        z=d*max(1,l+k*.9); X,Y=round(z.real),round(z.imag)
        for x in(X-1,X,X+1):
            for y in(Y-1,Y,Y+1):
                q=complex(x,y)
                if dt(q,d)>.8: o.add(q)
    return o
def pair(d,ha,hb):
    """두 손잡이를 함께 골라 가장 한 줄에 가까운 짝을 찾는다(들어오는 쪽도 나가는 방향으로 적는다)"""
    B=[(q,abs(q),.2*abs(q-d*hb)+max(0,abs(cr(d,q))*.42-.35)) for q in spots(d,hb)]; best=None
    for p in spots(d,ha):
        l=abs(p); w=.2*abs(p-d*ha)+max(0,abs(cr(d,p))*.42-.35)
        if best and w>=best[0]: continue
        for q,m,x in B:
            c=w+x+abs(cr(p,q))/(l*m)*DEG*1.4
            if best is None or c<best[0]: best=(c,p,q)
    return best[1],best[2]
def straighten(P,S):
    """거의 곧추서거나 누운 선은 두 끝을 같은 자리에 맞춘다. P: 토막마다의 첫 점"""
    n=len(S)
    for part in(0,1):
        g=list(range(n))
        def find(i):
            while g[i]!=i: i=g[i]
            return i
        for i,s in enumerate(S):
            if len(s)>2: continue
            d=P[(i+1)%n]-P[i]; a,b=(abs(d.real),abs(d.imag)) if part==0 else (abs(d.imag),abs(d.real))
            if a>0 and (a<.6 and b>4 or a<1.6 and a<b*.012): g[find(i)]=find((i+1)%n)
        G={}
        for i in range(n): G.setdefault(find(i),[]).append(i)
        for k,m in G.items():
            if len(m)>1:
                f=(lambda z:z.real) if part==0 else (lambda z:z.imag); w=sum(f(P[i]) for i in m)/len(m)
                for i in m: P[i]=complex(w,P[i].imag) if part==0 else complex(P[i].real,w)
    return P
def settle(S,lim):
    """모든 점을 정수에. 매끄러운 이음매는 두 손잡이가 한 줄에 남게"""
    n=len(S); P=straighten([s[0] for s in S],S); N=[complex(round(p.real),round(p.imag)) for p in P]; I=[None]*n; O=[None]*n      # I: 들어오는 손잡이, O: 나가는 손잡이
    for i in range(n):
        a,b=S[i-1],S[i]; la,lb=len(a)>2,len(b)>2; u,v=t1(a),t0(b)
        va=a[2]-a[3] if la else 0; vb=b[1]-b[0] if lb else 0; ha,hb=abs(va) if la else 0,abs(vb) if lb else 0; sm=u!=0 and v!=0 and turn(u,v)<lim
        if sm and (la or lb):
            if not la: d=un(N[i]-N[i-1]) or u; O[i]=seat(vb,d,hb) if hb>.3 else 0j
            elif not lb: d=un(N[(i+1)%n]-N[i]) or v; I[i]=-seat(va,d,ha) if ha>.3 else 0j
            else:
                d=ax(un(u*ha+v*hb),.6)
                if ha>=hb: q=seat(va,d,ha); I[i]=-q; O[i]=seat(vb,d if d in AXES else un(q),hb) if hb>.3 else 0j
                else: q=seat(vb,d,hb); O[i]=q; I[i]=-seat(va,d if d in AXES else un(q),ha) if ha>.3 else 0j
                if ha>.3 and hb>.3 and I[i]!=0 and O[i]!=0 and turn(-I[i],O[i])>.5: p,q=pair(d,ha,hb); I[i]=-p; O[i]=q
        else:
            r=lambda z:complex(round(z.real),round(z.imag))
            if la: I[i]=r(va)
            if lb: O[i]=r(vb)
    o=[]
    for i,s in enumerate(S):
        j=(i+1)%n; o.append((N[i],N[j]) if len(s)==2 else (N[i],N[i]+O[i],N[j]+I[j],N[j]))
    return [s for s in o if s[0]!=s[-1] or len(s)>2 and (s[1]!=s[0] or s[2]!=s[0])]
def clean(p,lim=9,tol=.45,tiny=1.7,cap=1.8,least=8):
    out=[]
    for S in read(p):
        S=[(s[0],s[-1]) if flat(s) else s for s in S]; S=small(S,tiny); S=lines(S); S=soften(S,lim,cap); S=joinup(S,tol); S=lines(S); S=soften(S,lim,cap)
        S=extremes(S); S=settle(S,3); S=[(s[0],s[-1]) if len(s)>2 and flat(s) else s for s in S]; S=lines(S,.3)
        if len(S)<2: continue
        A=0
        for s in S:
            q=[ev(s,k/4) for k in range(5)] if len(s)>2 else s
            for a,b in zip(q,q[1:]): A+=cr(a,b)/2
        if abs(A)<least: continue
        k=min(range(len(S)),key=lambda i:(S[i][0].imag,S[i][0].real)); out.append(S[k:]+S[:k])
    return out
def draw(C,P):
    z=lambda c:(int(c.real),int(c.imag))
    for S in C:
        P.moveTo(z(S[0][0]))
        for i,s in enumerate(S):
            if len(s)>2: P.curveTo(z(s[1]),z(s[2]),z(s[3]))
            elif i<len(S)-1: P.lineTo(z(s[1]))
        P.closePath()
def lean_cs(p,w,tol=.35):
    """점만 덜어 낸다(CLEAN=None인 벌). 곧은 변 위의 군더더기 점을 빼고, 얕은 꺾임은 그대로 둔다"""
    t=T2CharStringPen(round(w),None)
    if p is not None:
        C=[]
        for S in read(p):
            S=lines([(s[0],s[-1]) if flat(s) else s for s in S],tol); S=[tuple(complex(round(z.real),round(z.imag)) for z in s) for s in S]; S=[s for s in S if len(s)>2 or s[0]!=s[1]]
            if len(S)>1: C.append(S)
        draw(C,t)
    return t.getCharString()
def tidy_cs(p,w,**k):
    t=T2CharStringPen(round(w),None)
    if p is not None: draw(clean(p,**k),t)
    return t.getCharString()
# ───── 견주기
def stat(C):
    n=k=t=0; big=0
    for S in C:
        n+=len(S)
        for i in range(len(S)):
            a,b=S[i-1],S[i]; t+=abs(b[-1]-b[0])<3
            if len(a)==2 and len(b)==2: continue
            u,v=t1(a),t0(b)
            if u!=0 and v!=0:
                g=turn(u,v)
                if .8<g<8: k+=1
    return n,k,t
def poly(C,n=48):
    import numpy as np
    return [np.array([ev(s,k/n) for s in S for k in range(n if len(s)>2 else 1)]) for S in C]
def away(A,B):
    """A의 점들이 B의 선에서 가장 멀리 벗어난 거리"""
    import numpy as np
    X=np.concatenate([np.concatenate([a+(np.roll(a,-1)-a)*f for f in(0,.33,.66)]) for a in poly(A)]); Q=poly(B); a=np.concatenate(Q); b=np.concatenate([np.roll(q,-1) for q in Q]); d=b-a; L=np.abs(d)**2; L[L==0]=1
    v=X[:,None]-a[None]; t=np.clip((v*np.conj(d)[None]).real/L[None],0,1); return float(np.abs(v-t*d[None]).min(1).max())
def compare(n,chars=None,**k):
    import time
    from make import load,syl,mean,SAMPLE
    from core import cs
    m,H=load(n); T=mean(H) if H.tone[0] else 0; chars=chars or SAMPLE; a=[0]*3; b=[0]*3; W=[]; dtm=0
    for c in chars:
        p=syl(H,ord(c)-0xAC00,T); raw=read(p); r=[[tuple(complex(round(z.real),round(z.imag)) for z in s) for s in S] for S in raw]; t=time.time(); q=clean(p,**k); dtm+=time.time()-t
        a=[x+y for x,y in zip(a,stat(r))]; b=[x+y for x,y in zip(b,stat(q))]; W.append((max(away(raw,q),away(q,raw)),c))
    N=len(chars); W.sort(reverse=True); print('%d번 점 %.1f→%.1f, 얕은 꺾임 %.2f→%.2f, 잔 토막 %.2f→%.2f, 벗어난 거리 가장 큰 %s, 가운데 %.2f, 한 자 %.1fms'%(n,a[0]/N,b[0]/N,a[1]/N,b[1]/N,a[2]/N,b[2]/N,' '.join('%s%.1f'%(c,d) for d,c in W[:10]),W[N//2][0],1000*dtm/N),flush=True)
_G={}
def _all0(n):
    from make import load,mean
    m,H=load(n); _G.update(m=m,H=H,T=mean(H) if H.tone[0] else 0)
def _all1(i):
    import numpy as np
    from make import syl
    p=syl(_G['H'],i,_G['T']); A=read(p); B=clean(p,**(getattr(_G['m'],'CLEAN',{}) or {})); r=lambda C:[[tuple(complex(round(z.real),round(z.imag)) for z in s) for s in S] for S in C]
    def pts(C):
        o=[]
        for S in C:
            for s in S:
                k=9 if len(s)>2 else max(1,min(9,int(abs(s[1]-s[0])/70))); o.append(np.array([ev(s,j/k) for j in range(k+1)]))
        return o
    def far(P,Q):
        X=np.concatenate(P); a=np.concatenate([q[:-1] for q in Q]); d=np.concatenate([np.diff(q) for q in Q]); L=np.abs(d)**2; L[L==0]=1; v=X[:,None]-a[None]; t=np.clip((v.real*d.real+v.imag*d.imag)/L,0,1); return float(np.abs(v-t*d).min(1).max())
    x,y=pts(A),pts(B); return i,max(far(x,y),far(y,x)),stat(r(A)),stat(B),len(A)-len(B)
def everything(n,k=3):
    """한글 전체에서 다듬기 앞뒤를 견준다"""
    import time
    from multiprocessing import Pool
    t=time.time(); W=[]; a=[0]*3; b=[0]*3; lost=[]
    with Pool(k,_all0,(n,)) as P:
        for i,d,x,y,z in P.imap_unordered(_all1,range(11172),chunksize=48):
            W.append((d,chr(0xAC00+i))); a=[p+q for p,q in zip(a,x)]; b=[p+q for p,q in zip(b,y)]
            if z: lost.append(chr(0xAC00+i))
    W.sort(reverse=True); N=11172; print('%d번 전체 %.0f초  점 %.1f→%.1f, 얕은 꺾임 %.2f→%.3f, 잔 토막 %.2f→%.3f, 가장 크게 벗어난 %s, 조각 수가 달라진 %d자 %s'%(n,time.time()-t,a[0]/N,b[0]/N,a[1]/N,b[1]/N,a[2]/N,b[2]/N,' '.join('%s%.1f'%(c,d) for d,c in W[:14]),len(lost),''.join(lost[:40])),flush=True)
if __name__=='__main__':
    if '모두' in sys.argv: [everything(int(x)) for x in sys.argv[1:] if x.isdigit()]
    else: [compare(int(x)) for x in sys.argv[1:]]
