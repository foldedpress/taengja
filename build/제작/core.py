"""2wave 공통 도구. 획을 선이 아니라 넓이로 다룬다: 굵기가 변하는 획, 납작한 붓촉이 쓸고 간 자리, 미리보기."""
import math,os,sys,tempfile
from pathops import Path,PathOp
from vec import op,orient,rect,ell,flatten,union,minus,clip,K
from fontTools.pens.t2CharStringPen import T2CharStringPen
def lerp(a,b,t): return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
def unit(u): n=math.hypot(*u) or 1; return u[0]/n,u[1]/n
def add(a,b,k=1): return a[0]+b[0]*k,a[1]+b[1]*k
def sub(a,b): return a[0]-b[0],a[1]-b[1]
def rot(u,d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return u[0]*c-u[1]*s,u[0]*s+u[1]*c
def meet(p,u,q,v):
    """점 p에서 u로 뻗은 선과 점 q에서 v로 뻗은 선이 만나는 곳"""
    k=u[0]*v[1]-u[1]*v[0]
    if abs(k)<1e-9: return lerp(p,q,.5)
    t=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/k; return p[0]+u[0]*t,p[1]+u[1]*t
def poly(*pts):
    p=Path(); P=p.getPen(); P.moveTo(pts[0]); [P.lineTo(q) for q in pts[1:]]; P.closePath(); return p
def shape(*cmds):
    """('M',p) ('L',p) ('C',a,b,p) 차례로 그린 닫힌 모양. 점만 적으면 곧은 선"""
    p=Path(); P=p.getPen(); st=True
    for c in cmds:
        if not isinstance(c[0],str): c=('L',c)
        if st: P.moveTo(c[-1]); st=False
        elif c[0]=='L': P.lineTo(c[1])
        else: P.curveTo(*c[1:])
    P.closePath(); return p
def soft(pts,r,k=K):
    """모서리를 r만큼 굴린 여러모꼴. 점마다 (x,y,r)로 따로 줄 수도 있다"""
    n=len(pts); q=[(a[0],a[1],a[2] if len(a)>2 else r) for a in pts]; L=[math.dist(q[i][:2],q[(i+1)%n][:2]) for i in range(n)]; R=[a[2] for a in q]
    for i in range(n):
        s=R[i]+R[(i+1)%n]
        if s>L[i]>0: z=L[i]/s; R[i]=min(R[i],q[i][2]*z); R[(i+1)%n]=min(R[(i+1)%n],q[(i+1)%n][2]*z)
    p=Path(); P=p.getPen()
    for i in range(n):
        a=q[i][:2]; u=unit(sub(q[i-1],a)); v=unit(sub(q[(i+1)%n],a)); e=R[i]
        if e<1: (P.lineTo if i else P.moveTo)(a); continue
        (P.lineTo if i else P.moveTo)(add(a,u,e)); P.curveTo(add(a,u,e*(1-k)),add(a,v,e*(1-k)),add(a,v,e))
    P.closePath(); return p
# ───── 길: 세제곱 곡선 토막의 목록
def seg(a,b): return (a,lerp(a,b,1/3),lerp(a,b,2/3),b)
def pts(*q): return [seg(a,b) for a,b in zip(q,q[1:])]
def arc(cx,cy,rx,ry,a0,a1):
    """a0에서 a1까지(도). 늘어나면 반시계"""
    n=max(1,math.ceil(abs(a1-a0)/45-1e-6)); d=math.radians(a1-a0)/n; h=4/3*math.tan(d/4); o=[]
    for i in range(n):
        a=math.radians(a0)+d*i; b=a+d; ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
        o.append(((cx+rx*ca,cy+ry*sa),(cx+rx*(ca-h*sa),cy+ry*(sa+h*ca)),(cx+rx*(cb+h*sb),cy+ry*(sb-h*cb)),(cx+rx*cb,cy+ry*sb)))
    return o
def ring(cx,cy,rx,ry,a0=90): return arc(cx,cy,rx,ry,a0,a0+360)
def way(P,r,closed=False):
    """꺾은선의 모서리를 r로 굴린 길. 점마다 (x,y,r)로 따로 줄 수 있다"""
    q=[(a[0],a[1],a[2] if len(a)>2 else r) for a in P]; n=len(q); o=[]; prev=None; first=None
    def cut(i,j):
        a=q[i%n][:2]; b=q[j%n][:2]; return math.dist(a,b)
    for i in range(n):
        a=q[i][:2]
        if not closed and i in(0,n-1): A=B=a
        else:
            la,lb=cut(i-1,i),cut(i,i+1); ea=la if (not closed and i==1) else la/2; eb=lb if (not closed and i==n-2) else lb/2; e=min(q[i][2],ea,eb)
            u=unit(sub(q[i-1][:2],a)); v=unit(sub(q[(i+1)%n][:2],a)); A=add(a,u,e); B=add(a,v,e); c=max(-1,min(1,u[0]*v[0]+u[1]*v[1])); t=math.pi-math.acos(c); h=4/3*math.tan(t/4)/max(1e-6,math.tan(t/2)) if t>1e-3 else .55
        if prev is not None and math.dist(prev,A)>.01: o.append(seg(prev,A))
        if first is None: first=A
        if A!=B: o.append((A,add(A,u,-e*h),add(B,v,-e*h),B))
        prev=B
    if closed and math.dist(prev,first)>.01: o.append(seg(prev,first))
    return o
def at(c,t): m=1-t; return tuple(m**3*c[0][k]+3*t*m*m*c[1][k]+3*t*t*m*c[2][k]+t**3*c[3][k] for k in(0,1))
def tan(c,t):
    m=1-t; d=tuple(3*m*m*(c[1][k]-c[0][k])+6*m*t*(c[2][k]-c[1][k])+3*t*t*(c[3][k]-c[2][k]) for k in(0,1))
    if math.hypot(*d)<1e-6: d=sub(c[3],c[0])
    return unit(d)
def cutc(c,t):
    a,b,d=lerp(c[0],c[1],t),lerp(c[1],c[2],t),lerp(c[2],c[3],t); e,f=lerp(a,b,t),lerp(b,d,t); g=lerp(e,f,t); return (c[0],a,e,g),(g,f,d,c[3])
def clen(c,n=10): q=[at(c,i/n) for i in range(n+1)]; return sum(math.dist(a,b) for a,b in zip(q,q[1:]))
def length(S): return sum(clen(c) for c in S)
def back(S): return [c[::-1] for c in S[::-1]]
def pieces(S,ang,mx=1e9):
    o=[]
    for c in S:
        a,b=tan(c,0),tan(c,1); m=tan(c,.5); d=abs(math.degrees(math.atan2(a[0]*m[1]-a[1]*m[0],a[0]*m[0]+a[1]*m[1])))+abs(math.degrees(math.atan2(m[0]*b[1]-m[1]*b[0],m[0]*b[0]+m[1]*b[1])))
        n=max(1,math.ceil(d/ang-1e-6),math.ceil(clen(c)/mx-1e-6)); r=c
        for i in range(n,1,-1): x,r=cutc(r,1/i); o.append(x)
        o.append(r)
    return o
def stroke(S,w,c0='butt',c1='butt',closed=False,ang=46):
    """길 S를 굵기 w로. w는 수 또는 (0~1 길이 자리)의 함수. 끝: butt, round, ('cut',도) 도는 자른 면의 방향"""
    f=w if callable(w) else None; S=[c for c in S if math.dist(c[0],c[3])>.01 or clen(c)>.01]; T=length(S); Q=pieces(S,ang,T/14 if f else 1e9); ls=[clen(c) for c in Q]; u=[0]
    for l in ls: u.append(u[-1]+l/T)
    W=(lambda t:max(0,f(min(1,max(0,t))))) if f else (lambda t:w); dW=(lambda t:(W(min(1,t+.004))-W(max(0,t-.004)))/(min(1,t+.004)-max(0,t-.004))/T) if f else (lambda t:0)
    def side(q):
        o=[]
        for i,c in enumerate(Q):
            a,b=tan(c,0),tan(c,1); wa,wb=W(u[i]),W(u[i+1]); A=(c[0][0]-a[1]*q*wa/2,c[0][1]+a[0]*q*wa/2); B=(c[3][0]-b[1]*q*wb/2,c[3][1]+b[0]*q*wb/2)
            ta=unit((a[0]-a[1]*q*dW(u[i]+1e-4)/2,a[1]+a[0]*q*dW(u[i]+1e-4)/2)); tb=unit((b[0]-b[1]*q*dW(u[i+1]-1e-4)/2,b[1]+b[0]*q*dW(u[i+1]-1e-4)/2))
            L=math.dist(c[0],c[3]) or 1; D=math.dist(A,B); o.append((A,add(A,ta,math.dist(c[0],c[1])/L*D),add(B,tb,-math.dist(c[2],c[3])/L*D),B))
        return o
    R,L=side(-1),side(1); p=Path(); P=p.getPen()
    def run(o,st=None):
        for c in o:
            if st and math.dist(st,c[0])>.05: P.lineTo(c[0])
            a,b=unit(sub(c[1],c[0])),unit(sub(c[3],c[2])); d=unit(sub(c[3],c[0]))
            if abs(a[0]*d[1]-a[1]*d[0])<1e-3 and abs(b[0]*d[1]-b[1]*d[0])<1e-3: P.lineTo(c[3])
            else: P.curveTo(*c[1:])
            st=c[3]
        return st
    if closed:
        P.moveTo(R[0][0]); run(R); P.closePath(); l=back(L); P.moveTo(l[0][0]); run(l); P.closePath(); return p
    def cap(kind,a,b,d,cen):
        """a에서 b로 끝을 돌아간다. d는 밖으로 나가는 방향"""
        if kind=='round':
            r=math.dist(a,b)/2
            if r<.5: P.lineTo(b); return
            t=add(cen,d,r); P.curveTo(add(a,d,r*K),add(t,sub(a,cen),K),t); P.curveTo(add(t,sub(b,cen),K),add(b,d,r*K),b)
        else: P.lineTo(b)
    if isinstance(c0,tuple): d=tan(Q[0],0); v=rot((1,0),c0[1]); R[0]=(meet(R[0][0],d,Q[0][0],v),)+R[0][1:]; L[0]=(meet(L[0][0],d,Q[0][0],v),)+L[0][1:]
    if isinstance(c1,tuple): d=tan(Q[-1],1); v=rot((1,0),c1[1]); R[-1]=R[-1][:3]+(meet(R[-1][3],d,Q[-1][3],v),); L[-1]=L[-1][:3]+(meet(L[-1][3],d,Q[-1][3],v),)
    P.moveTo(R[0][0]); run(R); cap(c1,R[-1][3],L[-1][3],tan(Q[-1],1),Q[-1][3]); l=back(L); run(l); cap(c0,L[0][0],R[0][0],tuple(-x for x in tan(Q[0],0)),Q[0][0]); P.closePath(); return p
def solid(p):
    """스스로 겹친 외곽선을 하나로"""
    p=Path(p); p.simplify(fix_winding=True); return p
def nib(w,t,deg):
    """납작붓의 촉: 너비 w, 두께 t, 가로에서 deg만큼 든 네모"""
    u=rot((1,0),deg); v=(-u[1],u[0]); return [(u[0]*a*w/2+v[0]*b*t/2,u[1]*a*w/2+v[1]*b*t/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
def sweep(S,N,closed=False):
    """볼록한 촉 N(반시계)을 길 S를 따라 옮긴 자리. 곡선은 곡선 그대로 옮겨 윤곽이 깨끗하다"""
    n=len(N); E=[unit(sub(N[(i+1)%n],N[i])) for i in range(n)]; Q=[]
    for c in S:
        ts=set()
        for e in E:      # 길의 방향이 촉의 변과 나란해지는 곳에서 끊는다
            a,b,d=[3*(e[0]*(c[i+1][1]-c[i][1])-e[1]*(c[i+1][0]-c[i][0])) for i in range(3)]; A,B,C=a-2*b+d,2*(b-a),a
            if abs(A)<1e-7: r=[-C/B] if abs(B)>1e-7 else []
            else: D=B*B-4*A*C; r=[(-B+z*math.sqrt(D))/2/A for z in(-1,1)] if D>=0 else []
            ts|={round(t,5) for t in r if .002<t<.998}
        r=c; o=0
        for t in sorted(ts): x,r=cutc(r,(t-o)/(1-o)); Q.append(x); o=t
        Q.append(r)
    Q=[c for c in Q if math.dist(c[0],c[3])>.01 or clen(c)>.01]
    ext=lambda c,q:max(range(n),key=lambda i:q*(-tan(c,.5)[1]*N[i][0]+tan(c,.5)[0]*N[i][1]))      # 진행 방향의 왼쪽(q=1), 오른쪽(q=-1) 끝 꼭짓점
    mv=lambda c,i:tuple(add(p,N[i]) for p in c); o=None
    def one(c):
        l,r=ext(c,1),ext(c,-1); p=Path(); P=p.getPen(); st=mv(c,r); en=mv(c,l)[::-1]; P.moveTo(st[0])
        def go(q):
            a,b=unit(sub(q[1],q[0])),unit(sub(q[3],q[2])); d=unit(sub(q[3],q[0])); P.lineTo(q[3]) if abs(a[0]*d[1]-a[1]*d[0])<1e-3 and abs(b[0]*d[1]-b[1]*d[0])<1e-3 else P.curveTo(*q[1:])
        go(st); i=r
        while i!=l: i=(i+1)%n; P.lineTo(add(c[3],N[i]))
        go(en)
        while i!=r: i=(i+1)%n; P.lineTo(add(c[0],N[i]))
        P.closePath(); return p
    return union([one(c) for c in Q])
# ───── 미리보기
def cs(p,w):
    t=T2CharStringPen(round(w),None)
    if p is not None: p.draw(t)
    return t.getCharString()
def mini(G,path,asc=940,desc=240,name='W'):
    """G: {코드: (모양, 폭)}으로 작은 글꼴"""
    from fontTools.fontBuilder import FontBuilder
    G={**{32:(None,300)},**G}; gn=lambda c:'space' if c==32 else 'u%X'%c; cp=sorted(G); fb=FontBuilder(1000,isTTF=False); fb.setupGlyphOrder(['.notdef']+[gn(c) for c in cp]); fb.setupCharacterMap({c:gn(c) for c in cp})
    H={gn(c):cs(p,w) for c,(p,w) in G.items()}; H['.notdef']=cs(None,500); fb.setupCFF(name,{'FullName':name},H,{}); fb.setupHorizontalMetrics({'.notdef':(500,0),**{gn(c):(round(w),0) for c,(p,w) in G.items()}})
    fb.setupHorizontalHeader(ascent=asc,descent=-desc); fb.setupNameTable({'familyName':name,'styleName':'Regular'}); fb.setupOS2(sTypoAscender=asc,sTypoDescender=-desc,usWinAscent=asc,usWinDescent=desc); fb.setupPost(); fb.save(path); return path
def show(path,rows,out,W=1800,pad=26,bg='white',fg='black',lead=1.16,track=0):
    """rows: [(크기, 글)]"""
    from PIL import Image,ImageDraw,ImageFont
    H=int(sum(s*lead for s,_ in rows)+pad*2); im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); y=pad
    for s,t in rows:
        f=ImageFont.truetype(path,s); x=pad
        if track:
            for ch in t: d.text((x,y),ch,font=f,fill=fg); x+=f.getlength(ch)+track*s/1000
        else: d.text((x,y),t,font=f,fill=fg)
        y+=s*lead
    im.save(out); return out
TMP=os.environ.get('W2TMP') or os.path.join(tempfile.gettempdir(),'글꼴'); os.makedirs(TMP,exist_ok=True)
from han import CHO,JUNG,JONG
def dc(ch): i=ord(ch)-0xAC00; return CHO[i//588],JUNG[i//28%21],JONG[i%28]
def proof(H,rows,out,extra=None,**k):
    """한글 틀 H로 rows에 나오는 글자만 그려 본다. extra: 로마자 따위 {코드: (모양, 폭)}"""
    G=dict(extra or {})
    for ch in {c for _,t in rows for c in t}:
        if '가'<=ch<='힣': G[ord(ch)]=(H.syl(*dc(ch)),H.ADV)
        elif 'ㄱ'<=ch<='ㅣ': G[ord(ch)]=(H.alone(ch),H.ADV)
    f=mini(G,os.path.join(TMP,'proof_%s.otf'%type(H).__name__)); return show(f,rows,out,**k)
# ───── 바람 넣기: 각진 모양의 볼록한 귀는 둥글게 밀고, 오목한 귀는 주름으로 파고들게 하고, 변은 바깥으로 휘게 한다
def corners(p,e=1.5):
    """각진 모양 p의 꼭짓점 목록들. 검은 쪽이 늘 왼쪽"""
    from vec import flatten
    o=[]
    for c in orient(p).contours:
        q=[]
        for v,a in c.segments:
            if a: q.append(tuple(a[-1]))
        if len(q)>1 and math.dist(q[0],q[-1])<e: q.pop()
        ch=True
        while ch and len(q)>2:
            ch=False
            for i in range(len(q)):
                a,b,c_=q[i-1],q[i],q[(i+1)%len(q)]
                if math.dist(a,b)<e or abs((b[0]-a[0])*(c_[1]-b[1])-(b[1]-a[1])*(c_[0]-b[0]))<e*math.dist(a,c_)*.5+1e-6: q.pop(i); ch=True; break
        if len(q)>2: o.append(q)
    if o:
        big=max(o,key=lambda q:abs(area(q)))
        if area(big)<0: o=[q[::-1] for q in o]
    return o
def area(q): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))/2
def inflate(p,R=120,cr=60,cw=16,bulge=.05,bmax=16,k=.6,rmap=None):
    """R: 볼록한 귀의 반지름, cr: 주름 길이, cw: 주름 어귀의 너비, bulge: 변의 길이에 대한 휨"""
    out=Path(); P=out.getPen()
    for q in corners(p):
        n=len(q); E=[]
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; L=math.dist(a,b); d=unit(sub(b,a)); E.append((L,d,(d[1],-d[0]),min(bmax,bulge*L)))
        cv=[E[i-1][1][0]*E[i][1][1]-E[i-1][1][1]*E[i][1][0]>0 for i in range(n)]      # 볼록한 귀
        dt=[E[i-1][1][0]*E[i][1][0]+E[i-1][1][1]*E[i][1][1] for i in range(n)]; sm=[(not cv[i]) and dt[i]>.55 for i in range(n)]      # 완만하게 꺾인 오목한 귀에는 주름을 잡지 않는다
        r=[]
        for i in range(n):
            r.append((rmap(q[i]) if rmap else R) if cv[i] else R*.8 if sm[i] else cw)
        for _ in range(3):
            for i in range(n):
                j=(i+1)%n; L=E[i][0]*.985
                if r[i]+r[j]>L:
                    if cv[i]==cv[j]: z=L/(r[i]+r[j]); x=min(r[i],max(r[i]*z,L-r[j])) if 0 else r[i]*z; y=r[j]*z
                    elif cv[i]: y=min(r[j],L*.3); x=L-y
                    else: x=min(r[i],L*.3); y=L-x
                    r[i],r[j]=min(r[i],x),min(r[j],y)
        def on(i,s):
            """i번째 변 위, 시작에서 s만큼 간 곳과 그 접선"""
            L,d,nn,b=E[i]; h=4*b*(s/L)*(1-s/L); g=4*b/L*(1-2*s/L); return (q[i][0]+d[0]*s+nn[0]*h,q[i][1]+d[1]*s+nn[1]*h),unit((d[0]+nn[0]*g,d[1]+nn[1]*g))
        st=True
        for i in range(n):
            j=(i+1)%n; L=E[i][0]; a,ta=on(i,r[i]); b,tb=on(i,L-r[j]); D=math.dist(a,b)
            if st: P.moveTo(a); st=False
            if D>.5: P.curveTo(add(a,ta,D/3),add(b,tb,-D/3),b)
            c,tc=on(j,r[j])
            if cv[j] or sm[j]:
                g=tb[0]*tc[0]+tb[1]*tc[1]
                if g>.8 or sm[j]: e=math.dist(b,c)*.36; P.curveTo(add(b,tb,e),add(c,tc,-e),c)
                else: X=meet(b,tb,c,tc); P.curveTo(lerp(b,X,k),lerp(c,X,k),c)
            else:
                u=unit(add(E[i][1],E[j][1],-1)); T=add(q[j],u,cr); P.curveTo(add(b,tb,r[j]*.95),add(T,u,-cr*.72),T); P.curveTo(add(T,u,-cr*.72),add(c,tc,-r[j]*.95),c)
        P.closePath()
    return out
