"""나머지 글자를 채운다. 새로 그리지 않고, 벌마다 이미 그린 로마자와 부호와 낱자를 돌리고 뒤집고 겹쳐 만들어서 그 벌의 획이 그대로 남게 한다.
latin()이 이미 낸 글자는 건드리지 않는다. 그러니 여기서 나온 꼴이 어색하면 그 벌의 latin()에 손으로 그려 넣으면 된다.
fN.py에서 바꿀 수 있는 것: FILL=dict(d=줄여 쓴 글자를 살찌울 두께, mark=악센트 크기 배율, no='빼고 싶은 글자'),  accent(H) -> {'´':모양, ...},  extra(H) -> {글자: 한글 칸에 그대로 앉힐 모양}"""
import math,os,json,unicodedata as U
from pathops import Path,PathOp,LineCap,LineJoin
from vec import op,orient,rect,ell,flatten
from han import DBL
import core
HERE=os.path.dirname(os.path.abspath(__file__))
THICK={1:3,2:0,3:5,4:0,5:6,6:0,7:0,8:6}
SAME=dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧονωυ','ABEZHIKMNOPTYXovwu'))
UNIT={'㎕':'µl','㎖':'ml','㎗':'dl','㎘':'kl','㏄':'cc','㎣':'mm³','㎤':'cm³','㎥':'m³','㎦':'km³','㎙':'fm','㎚':'nm','㎛':'µm','㎜':'mm','㎝':'cm','㎞':'km','㎟':'mm²','㎠':'cm²','㎡':'m²','㎢':'km²','㏊':'ha','㎍':'µg','㎎':'mg','㎏':'kg','㏏':'kt','㎈':'cal','㎉':'kcal','㏈':'dB','㎧':'m/s','㎨':'m/s²',
'㎰':'ps','㎱':'ns','㎲':'µs','㎳':'ms','㎴':'pV','㎵':'nV','㎶':'µV','㎷':'mV','㎸':'kV','㎹':'MV','㎀':'pA','㎁':'nA','㎂':'µA','㎃':'mA','㎄':'kA','㎺':'pW','㎻':'nW','㎼':'µW','㎽':'mW','㎾':'kW','㎿':'MW','㎐':'Hz','㎑':'kHz','㎒':'MHz','㎓':'GHz','㎔':'THz','㏀':'kΩ','㏁':'MΩ','㎊':'pF','㎋':'nF','㎌':'µF',
'㏖':'mol','㏅':'cd','㎭':'rad','㎮':'rad/s','㎯':'rad/s²','㏛':'sr','㎩':'Pa','㎪':'kPa','㎫':'MPa','㎬':'GPa','㏝':'Wb','㏐':'lm','㏓':'lx','㏃':'Bq','㏉':'Gy','㏜':'Sv','㏆':'C/kg','㏇':'Co.','㏘':'p.m.','㏂':'a.m.','℡':'TEL'}
ACC={'´':'ÁÉÍÓÚÝáéíóúýĆćĹĺŃńŔŕŚśŹźẂẃ','`':'ÀÈÌÒÙàèìòùẀẁỲỳǸǹ','ˆ':'ÂÊÎÔÛâêîôûĈĉĜĝĤĥĴĵŜŝŴŵŶŷ','˜':'ÃÑÕãñõĨĩŨũ','¨':'ÄËÏÖÜŸäëïöüÿẄẅ','˚':'ÅåŮů','¯':'ĀĒĪŌŪāēīōū','ˇ':'ŠŽČšžčĎĚěŇňŘřŤǍǎǏǐǑǒǓǔ','˘':'ĂăĔĕĞğĬĭŎŏŬŭ','˙':'ĊċĖėĠġİŻż','˝':'ŐőŰű'}
OLD={'ㅥ':'ㄴㄴ','ㅦ':'ㄴㄷ','ㅧ':'ㄴㅅ','ㅪ':'ㄹㄷ','ㅮ':'ㅁㅂ','ㅯ':'ㅁㅅ','ㅲ':'ㅂㄱ','ㅳ':'ㅂㄷ','ㅶ':'ㅂㅈ','ㅷ':'ㅂㅌ','ㅺ':'ㅅㄱ','ㅻ':'ㅅㄴ','ㅼ':'ㅅㄷ','ㅽ':'ㅅㅂ','ㅾ':'ㅅㅈ','ㆀ':'ㅇㅇ','ㆅ':'ㅎㅎ'}
# ───── 모양 다루기
JOIN=[0]      # 이보다 좁은 틈은 한 줄기로 친다(줄무늬 띠)
def bb(p): return p.bounds
def T(p,k=1,x=0,y=0,ky=None): return p.transform(k,0,0,k if ky is None else ky,x,y)
def fx(p,w): return orient(p.transform(-1,0,0,1,w,0))
def fy(p,h): return orient(p.transform(1,0,0,-1,0,h))
def half(p,w,h): return p.transform(-1,0,0,-1,w,h)
def rot(p,deg,cx=0,cy=0): c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return p.transform(c,s,-s,c,cx-c*cx+s*cy,cy-s*cx-c*cy)
def J(*ps):
    ps=[p for p in ps if p is not None and len(list(p.segments))]; r=ps[0]
    for p in ps[1:]: r=op(r,p,PathOp.UNION)
    return orient(r)
def cut(p,*q):
    for x in q: p=op(p,x,PathOp.DIFFERENCE)
    return p
def keep(p,q): return op(p,q,PathOp.INTERSECTION)
def pile(*ps):
    """합치지 않고 쌓기(닿지 않는 조각들)"""
    r=Path(); [p.draw(r.getPen()) for p in ps]; return r
def left(p,x=0): return T(p,1,x-bb(p)[0])
def mid(p,x,y=None): b=bb(p); return T(p,1,x-(b[0]+b[2])/2,0 if y is None else y-(b[1]+b[3])/2)
def inside(p,w,h,x,y):
    """w x h 안에 드는 크기로 줄여 (x,y)에 가운데를 맞춘다"""
    b=bb(p); k=min(w/(b[2]-b[0]),h/(b[3]-b[1])); return T(p,k,x-(b[0]+b[2])/2*k,y-(b[1]+b[3])/2*k)
def cubic(p):
    """이차 곡선을 삼차 곡선으로 바꾼다"""
    o=Path(); P=o.getPen(); cur=None; on=False
    for v,a in p:
        v=v.name
        if v=='MOVE': on and P.closePath(); P.moveTo(a[0]); cur=a[0]; on=True
        elif v=='LINE': P.lineTo(a[0]); cur=a[0]
        elif v=='QUAD': c,e=a; P.curveTo(tuple(cur[i]+(c[i]-cur[i])*2/3 for i in(0,1)),tuple(e[i]+(c[i]-e[i])*2/3 for i in(0,1)),e); cur=e
        elif v=='CUBIC': P.curveTo(*a); cur=a[2]
        elif v=='CLOSE': P.closePath(); on=False
    if on: P.closePath()
    return o
def edge(p,d,miter=6):
    """윤곽선을 따라 두른 너비 2d의 띠"""
    q=Path(p); q.stroke(2*d,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,miter); q.convertConicsToQuads(); q=cubic(q); q.simplify(fix_winding=True); return orient(cubic(q))
def thick(p,d):
    """윤곽을 사방으로 d만큼 굵게. 합치기가 가끔 속을 잃으므로 넓이로 확인하고, 틀리면 값을 조금 바꿔 다시 한다"""
    if d<.5: return p
    a=area(p); L=sum(math.dist(u,v) for c in p.contours for f in [flatten(c)] for u,v in zip(f,f[1:]+f[:1]))
    for k,x in((1,0),(1.03,.07),(.97,-.11),(1.06,.23),(.93,-.31),(.88,.5)):
        try: r=orient(op(p,edge(T(p,1,x,x*.7),d*k,4),PathOp.UNION))
        except Exception: continue
        if a+L*d*k*.25<area(r)<a+L*d*k*1.5: return r
    return p
def plug(p,d):
    """2d보다 좁은 틈을 메운다(사방으로 늘렸다가 그만큼 줄인다). 줄무늬가 작아서 읽히지 않을 때 쓴다"""
    q=thick(p,d); return cut(q,edge(q,d))
def solid(p,w=None):
    """테의 속을 채운다. 갈라진 테면 속만 타원으로 메워 틈은 테에만 남긴다"""
    C=sorted(p.contours,key=lambda c:-abs(c.area)); A=abs(C[0].area); big=[c for c in C if abs(c.area)>A*.4]; b=C[0].bounds; B=bb(p)
    if b[2]-b[0]>(B[2]-B[0])*.9 and b[3]-b[1]>(B[3]-B[1])*.9: q=Path(); C[0].draw(q.getPen()); return orient(q)
    a,c=(B[0]+B[2])/2,(B[1]+B[3])/2; q=slab(p,c+(B[3]-B[1])*.02)
    if w: v=slab(turn90(p),a+(B[2]-B[0])*.02); return J(p,rect(q[0][1]-9,v[0][1]-9,q[-1][0]+9,v[-1][0]+9))
    return J(p,ell(a,c,(q[-1][0]-q[0][1])/2+7,(q[-1][0]-q[0][1])/2+7)) if q else p
def heart(cx,cy,w,h):
    y0,y1=cy-h/2,cy+h/2; q=[('M',(cx,y0)),('C',(cx-w*.10,y0+h*.16),(cx-w*.5,y0+h*.40),(cx-w*.5,y0+h*.70)),('C',(cx-w*.5,y0+h*.88),(cx-w*.39,y1),(cx-w*.26,y1)),('C',(cx-w*.14,y1),(cx-w*.04,y1-h*.07),(cx,y1-h*.2)),('C',(cx+w*.04,y1-h*.07),(cx+w*.14,y1),(cx+w*.26,y1)),('C',(cx+w*.39,y1),(cx+w*.5,y0+h*.88),(cx+w*.5,y0+h*.70)),('C',(cx+w*.5,y0+h*.40),(cx+w*.10,y0+h*.16),(cx,y0))]
    return orient(core.shape(*q))
def slab(p,y):
    """높이 y에서 잉크가 있는 구간들"""
    X=[]
    for c in p.contours:
        f=flatten(c)
        for a,b in zip(f,f[1:]+f[:1]):
            if (a[1]>y)!=(b[1]>y): X.append(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
    X.sort(); o=[]
    for a,b in zip(X[::2],X[1::2]):
        if o and a-o[-1][1]<JOIN[0]: o[-1]=(o[-1][0],b)
        else: o.append((a,b))
    return o
def rim(p,ys):
    """높이마다 (왼끝들, 오른끝들). 잉크가 없으면 1e9, -1e9"""
    L=[1e9]*len(ys); R=[-1e9]*len(ys)
    for c in p.contours:
        f=flatten(c)
        for a,b in zip(f,f[1:]+f[:1]):
            lo,hi=min(a[1],b[1]),max(a[1],b[1])
            for i,y in enumerate(ys):
                if lo<=y<=hi: x=a[0] if hi==lo else a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]); L[i]=min(L[i],x); R[i]=max(R[i],x)
    return L,R
def clear(p,q,g,n=72):
    """q를 p의 오른쪽에 g만큼 띄워 놓을 옮김 값. 높이마다 재고, 위아래로 g 안의 높이도 함께 본다"""
    a,b=bb(p),bb(q); y0,y1=min(a[1],b[1]),max(a[3],b[3]); st=(y1-y0)/n; ys=[y0+st*(i+.5) for i in range(n)]; w=int(g/st)+1; R=rim(p,ys)[1]; L=rim(q,ys)[0]
    d=max([max(R[max(0,i-w):i+w+1])-L[i] for i in range(n) if L[i]<1e8] or [-1e9]); return d+g if d>-1e8 else a[2]-b[0]+g
def area(p): return abs(sum(a[0]*b[1]-b[0]*a[1] for c in p.contours for f in [flatten(c)] for a,b in zip(f,f[1:]+f[:1])))/2
def turn90(p):
    """가로세로를 맞바꾼다"""
    return p.transform(0,1,1,0,0,0)
def parts(p):
    """닿지 않은 덩이들로 나눈다(속이 빈 구멍은 바깥 덩이에 붙인다)"""
    C=[]
    for c in p.contours:
        q=Path(); c.draw(q.getPen()); C.append((abs(c.area),q,q.bounds))
    C.sort(key=lambda a:-a[0]); o=[]
    for a,q,b in C:
        for r in o:
            R=r[1]
            if b[0]>=R[0]-.5 and b[1]>=R[1]-.5 and b[2]<=R[2]+.5 and b[3]<=R[3]+.5 and _in(r[0],q): r[2].append(q); break
        else: o.append((q,b,[q]))
    return [pile(*r[2]) for r in o]
def _in(o,q):
    x,y=next(iter(q.contours)).bounds[:2]; f=flatten(next(iter(q.contours))); x,y=f[0]; n=0
    for c in o.contours:
        g=flatten(c)
        for a,b in zip(g,g[1:]+g[:1]):
            if (a[1]>y)!=(b[1]>y) and a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])>x: n+=1
    return n%2==1
class Nib:
    """15도로 눕힌 납작붓. 곧은 길을 따라 붓을 끌고 간 자국을 낸다(1번)"""
    def __init__(s,k=1): s.v=[(0,0),(153*k,41*k),(144*k,75*k),(-9*k,34*k)]
    def run(s,*p): return J(*[s.seg(a,b) for a,b in zip(p,p[1:])])
    def seg(s,a,b):
        q=sorted({(x+u,y+v) for x,y in(a,b) for u,v in s.v}); f=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); r=[]
        for z in(q,q[::-1]):
            h=[]
            for c in z:
                while len(h)>1 and f(h[-2],h[-1],c)<=0: h.pop()
                h.append(c)
            r+=h[:-1]
        return core.poly(*r)
class Fill:
    def __init__(s,L,H,m,n):
        """L: 글자 -> (모양, 폭)"""
        JOIN[0]=30 if n==7 else 0; s.L=L; s.H=H; s.m=m; s.G={}; o=getattr(m,'FILL',{}); s.d=o.get('d',THICK.get(n,0)); s.no=set(o.get('no','')); s.mk=o.get('mark',1); s.n=n; s.C=m.CAP; s.X=m.XH; s.A=H.__class__().ADV; s.box=s.A>700
        s.SB=m.SB; q=slab(L['l'][0],s.X*.55); s.t=max(20,q[0][1]-q[0][0]) if q else 90; b=bb(L['-'][0]); s.h=b[3]-b[1]; s.ax=(b[1]+b[3])/2; s.own=set(L); q=bb(L['T'][0]); q=slab(turn90(L['T'][0]),q[0]+(q[2]-q[0])*.2); s.hb=(q[-1][1]-q[-1][0]) if q else s.h; s.kb=min(1.25,max(.6,s.hb/s.h))
        r=L['○'][0] if s.box else max(parts(L['©'][0]),key=lambda p:bb(p)[3]-bb(p)[1]); r=r if s.box else pile(*[(lambda q:(c.draw(q.getPen()),q)[1])(Path()) for c in sorted(r.contours,key=lambda c:-abs(c.area))[:2]]); b=bb(r); s.cx,s.cy=s.A/2,350; w=min(.96*s.A,b[2]-b[0]) if not s.box else s.A*.9; k=w/(b[2]-b[0]); s.ring=T(r,k,s.cx-(b[0]+b[2])/2*k,s.cy-(b[1]+b[3])/2*k)
        s.outer=bb(s.ring); a,b,c,d=s.outer; q=slab(s.ring,(b+d)/2+(d-b)*.02); v=slab(turn90(s.ring),(a+c)/2+(c-a)*.12); s.inner=(q[0][1],v[0][1],q[-1][0],v[-1][0])
    def g(s,c): return (s.L.get(c) or s.G[c])[0]
    def w(s,c): return (s.L.get(c) or s.G[c])[1]
    def has(s,c): return c in s.L or c in s.G
    def put(s,c,p,w=None,l=0,r=0):
        """w를 비우면 잉크 양옆에 곧은 옆 여백을 준다. w='A'면 한글 너비에 그대로"""
        if c in s.own or c in s.G or c in s.no: return
        p=orient(p)
        if any(abs(q.area)<60 for q in p.contours): p=orient(pile(*[(lambda r:(q.draw(r.getPen()),r)[1])(Path()) for q in p.contours if abs(q.area)>=60]))      # 눈에 띄지 않는 부스러기는 버린다
        if w=='A': s.G[c]=(p,s.A); return
        if w is None: b=bb(p); q=s.SB*.8; p=T(p,1,q+l-b[0]); w=b[2]-b[0]+2*q+l+r
        s.G[c]=(p,w)
    def sm(s,c,k): return thick(T(s.g(c),k),s.d)
    def word(s,t,k,ky=None,gap=None):
        """줄인 글자를 이어 놓은 것"""
        x=0; o=[]; g=s.SB*k*1.1 if gap is None else gap
        for c in t:
            if c==' ': x+=s.m.SP*k; continue
            p=thick(T(s.g(c),k,ky=ky),s.d); b=bb(p); o.append(T(p,1,x-b[0])); x+=b[2]-b[0]+g
        return pile(*o)
    # ── 악센트
    def tittle(s):
        """i의 점"""
        q=[p for p in parts(s.g('i')) if bb(p)[1]>s.X*.92]; return q[0] if q else s.g('.')
    def dotless(s,c):
        p=s.g(c); q=[a for a in parts(p) if bb(a)[1]<=s.X*.92]
        if len(q)==len(parts(p)): q=[keep(p,rect(-500,-600,2000,s.X+2))]
        return pile(*q)
    def marks(s):
        o=s.C*.24; W=bb(s.g('o'))[2]-bb(s.g('o'))[0]; H=min(.21*s.C,s.H_()) ; M=dict(getattr(s.m,'accent',lambda H:{})(s.H)); d=s.tittle(); b=bb(d); D=b[3]-b[1]; k=min(1,H*.82/D); d=T(d,k); b=bb(d); dw=b[2]-b[0]
        def fit(p,w,h,t=0): b=bb(p); p=T(p,w/(b[2]-b[0]),ky=h/(b[3]-b[1])); return thick(p,t)
        def even(p,w,h):      # 비율을 지키며
            b=bb(p); z=min(w/(b[2]-b[0]),h/(b[3]-b[1])); return thick(T(p,z),s.d*.7)
        z=s.mk
        if '`' in s.L: M.setdefault('`',even(s.g('`'),W*.5*z,H*1.08*z))
        M.setdefault('´',fx(M['`'],0)); M.setdefault('ˆ',even(s.g('^'),W*.74*z,H*z)); M.setdefault('ˇ',fy(M['ˆ'],0)); M.setdefault('˜',even(s.g('~'),W*.8*z,H*.8*z))
        M.setdefault('¨',pile(mid(d,-dw/2-max(18,dw*.24),0),mid(d,dw/2+max(18,dw*.24),0))); M.setdefault('˙',d); p=s.g('-'); M.setdefault('¯',fit(p,W*.66*z,max(24,min(H*.42,(bb(p)[3]-bb(p)[1])*.72)))); M.setdefault('˚',even(s.g('°'),W*.62*z,H*1.2*z))
        q=T(s.g('o'),W*.66*z/W,ky=H*1.5*z/(bb(s.g('o'))[3]-bb(s.g('o'))[1])); b=bb(q); M.setdefault('˘',thick(keep(q,rect(b[0]-9,b[1]-9,b[2]+9,(b[1]+b[3])/2)),s.d*.6)); a=M['´']; M.setdefault('˝',pile(a,T(a,1,clear(a,a,max(18,dw*.2)))))
        return {c:mid(p,0,0) for c,p in M.items()}
    def H_(s): return max(110,min(190,(880-s.C)*.86))
    def accents(s):
        M=s.M=s.marks(); C,X=s.C,s.X; g0=max(26,min(52,s.H.slit*1.0)) if hasattr(s.H,'slit') else 40
        s.put('ı',s.dotless('i'),None); s.put('ȷ',s.dotless('j'),None)
        base={'i':'ı','j':'ȷ'}
        for m,cs in ACC.items():
            for c in cs:
                b0=U.normalize('NFD',c)[0]; p=s.g(base.get(b0,b0)); w=s.w(base.get(b0,b0)); b=bb(p); top=max(b[3],0); up=b0.isupper() or b0 in 'hl'; q=M[m]; y=bb(q); gp=g0*(.7 if up else 1)
                cx=(b[0]+b[2])/2; z=slab(p,top-max(8,(top-b[1])*.02))
                if b0 in 'AILlhijJ' and z: cx=(z[0][0]+z[-1][1])/2 if b0 in 'AIij' else (z[0][0]+z[0][1])/2
                if b0=='J' and z: cx=(z[0][0]+z[-1][1])/2
                q=T(q,1,cx,top+gp-y[1]); a=bb(q); l=max(0,-a[0]-s.SB*.2); r=max(0,a[2]-w-s.SB*.2); s.put(c,T(pile(p,q),1,l),w+l+r)
        # 아래에 다는 것
        co=s.g(','); b=bb(co); k=min(1,s.C*.24/(b[3]-b[1])); tail=T(co,k); b=bb(tail)
        def head(p):
            """꼬리에서 글자에 붙는 머리의 왼쪽과 오른쪽"""
            y=bb(p); z=[a for f in(.08,.16,.24) for a in slab(p,y[3]-(y[3]-y[1])*f)]; return min(a[0] for a in z),max(a[1] for a in z)
        def stem(p):
            """발치에서 잰 줄기들. 줄무늬로 갈라진 가닥은 한 줄기로 본다"""
            o=[]
            for a in slab(p,bb(p)[1]+(90 if s.n==7 else max(14,s.h*.3))):
                if o and a[0]-o[-1][1]<26: o[-1]=(o[-1][0],a[1])
                else: o.append(tuple(a))
            return o
        def hang(p,t,c,x,right=None):
            """꼬리를 단다. 줄기 끝에 달 때는 머리가 줄기보다 넓지 않게 하고, 어깨가 서지 않도록 줄기 폭 안에 앉힌다"""
            q=bb(p); m=head(t); z=stem(p); o=[a for a in z if a[0]<=x<=a[1]] if c in 'TtIiaAu' else []
            if o: k=min(1,(o[0][1]-o[0][0])*.96/(m[1]-m[0])); t=T(t,k,ky=1); m=head(t); x=min(max((m[1]-m[0])/2+o[0][0]+1,x),o[0][1]-1-(m[1]-m[0])/2) if right is None else o[0][1]-(m[1]-m[0])/2-(o[0][1]-o[0][0])*.02
            return J(p,T(t,1,x-(m[0]+m[1])/2,q[1]+min(46 if o else 34,s.h*.5)-bb(t)[3]))
        for a,c in('ÇC','çc','ŞS','şs','ŢT','ţt'):
            p=s.g(c); q=bb(p); x=(q[0]+q[2])/2 if c!='t' else (lambda z:(z[0][0]+z[0][1])/2)(slab(p,X*.45))
            if c=='t': z=stem(p)[0]; x=min(max(x,z[0]),z[1]); c_='t' if z[1]-z[0]<s.t*1.3 else 'C'
            s.put(a,hang(p,tail,c if c!='t' else c_,x),s.w(c))
        for a,c in('ĢG','ĶK','ķk','ĻL','ļl','ŅN','ņn','ŖR','ŗr','ȘS','șs','ȚT','țt'):
            p=s.g(c); q=bb(p); x=(q[0]+q[2])/2 if c not in 'lrt' else (lambda z:(z[0][0]+z[0][1])/2)(slab(p,X*.45)); s.put(a,pile(p,T(tail,1,x-(b[0]+b[2])/2,min(0,q[1])-g0*.8-b[3])),s.w(c))
        p=s.g('g'); q=bb(p); t=half(tail,0,0); y=bb(t); s.put('ģ',pile(p,T(t,1,(q[0]+q[2])/2-(y[0]+y[2])/2,q[3]+g0*.9-y[1])),s.w('g')); s.put('¸',T(tail,1,0,0)); 
        og=fx(tail,0); y=bb(og)
        for a,c in('ĄA','ąa','ĘE','ęe','ĮI','įi','ŲU','ųu'):
            p=s.g(c); q=bb(p); z=stem(p); x=(z[-1][0]+z[-1][1])/2 if z and c not in 'UeE' else q[2]-(q[2]-q[0])*.36
            e=hang(p,og,c,x,1); s.put(a,e,s.w(c)+max(0,bb(e)[2]-s.w(c)+s.SB*.3))
        s.put('˛',og)
        ap=s.g('’'); y=bb(ap); k=min(1,s.C*.3/(y[3]-y[1])); ap=T(ap,k); y=bb(ap); gp=max(16,s.SB*.6)
        for a,c in('ďd','ľl','ĽL','ťt'):
            p=s.g(c); q=bb(p); up=max(q[3],C*.98); a_=ap
            if c=='t': k=min(1,max(.5,(up-X-gp*1.2)/(y[3]-y[1]))); a_=T(ap,k)      # 가로획 위에 앉는 크기로
            z_=bb(a_); a_=T(a_,1,0,up-z_[3]); e=pile(p,T(a_,1,clear(p,a_,gp))); s.put(a,e,max(s.w(c),bb(e)[2]+s.SB*.5))
        p=s.g('n'); x=y[2]-y[0]+gp; s.put('ŉ',pile(T(p,1,x),T(ap,1,s.SB*.4-y[0],C-y[3])),s.w('n')+x)
        # 가로지르는 획
        bar=lambda w,h=.8:(lambda p,b:T(p,w/(b[2]-b[0]),ky=h))(s.g('-'),bb(s.g('-'))); at=lambda p,x,y:mid(p,x,y)
        for a,c,y0,wd,al in(('đ','d',(X+C)/2+6,1.9,1),('ħ','h',(X+C)/2+6,1.9,0),('Đ','D',C*.5,1.5,0),('Ð','D',C*.5,1.5,0),('ŧ','t',X*.42,1.9,2),('Ŧ','T',C*.42,2.0,2),('Ħ','H',C*.74,0,3)):
            p=s.g(c); z=slab(p,y0); 
            if not z: continue
            i=z[-1] if al==1 else z[0]; t=i[1]-i[0]; q=bb(p); ww=t*wd+40 if al!=3 else q[2]-q[0]+70; x=(i[0]+i[1])/2 if al!=3 else (q[0]+q[2])/2; e=J(p,at(bar(ww),x,y0)); l=max(0,s.SB*.35-bb(e)[0]); s.put(a,T(e,1,l),s.w(c)+l+max(0,bb(e)[2]-s.w(c)+s.SB*.3))
        sl=s.g('/'); y=bb(sl)
        for a,c in('ØO','øo'): p=s.g(c); q=bb(p); h=q[3]-q[1]+.18*s.C; k=h/(y[3]-y[1]); e=s.through(p,mid(T(sl,min(1.25,(q[2]-q[0])*1.02/(y[2]-y[0])),ky=k),(q[0]+q[2])/2,(q[1]+q[3])/2)); l=max(0,s.SB*.3-bb(e)[0]); s.put(a,T(e,1,l),s.w(c)+l+max(0,bb(e)[2]-s.w(c)+s.SB*.3))
        for a,c in('ŁL','łl'): p=s.g(c); z=slab(p,C*.5)[0]; t=z[1]-z[0]; e=J(p,at(rot(bar(t*1.55+110,.72),30),(z[0]+z[1])/2,C*.5)); l=max(0,s.SB*.3-bb(e)[0]); s.put(a,T(e,1,l),s.w(c)+l+max(0,bb(e)[2]-s.w(c)+s.SB*.3))
        for a,c,e in(('Ĳ','I','J'),('ĳ','i','j')): s.put(a,pile(s.g(c),T(s.g(e),1,s.w(c))),s.w(c)+s.w(e))
        d=s.g('·'); y=bb(d)
        for a,c in('ĿL','ŀl'): p=s.g(c); z=slab(p,C*.5)[0]; x=z[1]+max(20,s.SB*.7); e=pile(p,T(d,1,x-y[0],C*.5-(y[1]+y[3])/2)); s.put(a,e,max(s.w(c),bb(e)[2]+s.SB*.6))
        p=s.g('K'); s.put('ĸ',T(p,.86,ky=X/C),s.w('K')*.86); p=s.g('n'); q=bb(p); z=slab(p,X*.3)[-1]; j=s.dotless('j'); y=bb(j); J_=slab(j,X*.3); zj=(J_[0][0],J_[-1][1])
        def hook(p,y,cutfoot):
            """기둥 끝을 j의 갈고리로 잇는다. 갈고리의 줄기를 기둥 굵기에 맞추고, n의 오른발(부리)은 먼저 걷어 낸다"""
            o=[]
            for a in slab(p,y):
                if o and a[0]-o[-1][1]<26: o[-1]=(o[-1][0],a[1])
                else: o.append(tuple(a))
            z=o[-1]; k=(z[1]-z[0])/(zj[1]-zj[0]); k=k if .8<k<1.25 else 1; low=keep(j,rect(-900,-600,2000,X*.32))
            if cutfoot and len(o)>1: p=cut(p,rect(max(z[0]-90,(o[-2][1]+z[0])/2),-99,z[1]+120,X*.29))
            return J(p,T(low,k,z[1]-zj[1]*k,ky=1))
        s.put('ŋ',hook(p,X*.3,1),s.w('n')); p=s.g('N'); s.put('Ŋ',hook(p,C*.3,0),s.w('N'))
        s.put('ſ',s.longs())
        # 둘을 묶은 것
        for a,x,y,k in(('Æ','A','E',.42),('Œ','O','E',.34),('æ','a','e',.12),('œ','o','e',.12)):
            p,q=s.g(x),s.g(y); b,c=bb(p),bb(q); z=slab(q,(c[1]+c[3])*.5); t=(z[0][1]-z[0][0]) if z else s.t; ov=min((b[2]-b[0])*k,t*1.0 if x!='A' else (b[2]-b[0])*k); e=J(p,T(q,1,b[2]-ov-c[0])); s.put(a,e,s.w(x)+s.w(y)-ov-(s.w(x)-b[2])-c[0])
        p=s.g('B'); b=bb(p); z=slab(p,C*.5)[0]; s.put('ß',cut(p,rect(z[1],-9,z[1]+(b[2]-b[0])*.14,s.h*1.1)),s.w('B')); s.put('ẞ',s.g('ß'),s.w('ß')); p=s.g('P'); st=keep(s.g('l'),rect(-99,-9,2000,C)); a=T(p,1,0,-C*.15); z=slab(p,C*.1)[0]; e=J(keep(a,rect(-99,0,2000,C*.86)),T(keep(s.g('I'),rect(-99,-20,2000,C+20)),1,z[0]-(slab(s.g('I'),C*.5)[0][0]))); s.put('Þ',e,s.w('P'))
        p=s.g('p'); z=slab(p,X*.3)[0]; b_=s.g('b'); y=slab(b_,X*.3)[0]; s.put('þ',J(p,T(b_,1,z[0]-y[0])),s.w('p')); p=fx(s.g('6'),bb(s.g('6'))[0]+bb(s.g('6'))[2]); q=bb(p); z=slab(p,C*.8); s.put('ð',J(p,at(rot(bar((q[2]-q[0])*.5,.6),-24),(q[0]+q[2])/2+10,C*.83)),s.w('6'))
        for a,m in('´´','¨¨','¯¯','ˆˆ','˚˚','ˇˇ','˜˜','˘˘','˙˙','˝˝'): q=M[m]; y=bb(q); s.put(a,T(q,1,0,X+g0-y[1]))
    # ── 줄여 쓰는 숫자와 글자
    def smalls(s):
        C,X=s.C,s.X; k=.58
        for i in range(10): c=str(i); p=s.sm(c,k); w=s.w(c)*k+4; s.put('⁰¹²³⁴⁵⁶⁷⁸⁹'[i],T(p,1,2,C*(1-k)),w); s.put('₀₁₂₃₄₅₆₇₈₉'[i],T(p,1,2,-C*.16),w)
        s.put('ⁿ',T(s.sm('n',k),1,2,C-X*k),s.w('n')*k+4); u=T(s.g('-'),1,ky=.55); ub=bb(u)
        for a,c in('ªa','ºo'): p=T(s.sm(c,k),1,0,C-X*k); b=bb(p); w=b[2]-b[0]; s.put(a,pile(p,T(u,w/(ub[2]-ub[0]),b[0]-ub[0]*w/(ub[2]-ub[0]),b[1]-46-(ub[3]),1)),s.w(c)*k+4)
        sl=s.g('/'); b=bb(sl); fr=T(sl,1); y=bb(fr); fr=T(fr,1,0,0); fl=bb(s.g('H'))[1]; fl=fl if abs(fl)>=12 else 0; h=(C-fl)/(y[3]-y[1]); fr=T(fr,min(1,h)*.95,ky=h) if s.box else orient(core.poly((0,0),(52,0),(212,C-fl),(160,C-fl))); y=bb(fr); fr=T(fr,1,0,fl-y[1]); s.put('⁄',T(fr,1,-y[0]-(y[2]-y[0])*.25),(y[2]-y[0])*.5); k=.54
        for a,x,z in('½12','¼14','¾34','⅓13','⅔23','⅛18','⅜38','⅝58','⅞78'):
            p=T(s.sm(x,k),1,0,C*(1-k)); q=T(s.sm(z,k),1,0,fl*(1-k)); f=fr; g=max(30,s.t*.2); f=T(f,1,clear(p,f,g)); q=T(q,1,max(clear(f,q,g),clear(p,q,g))); s.put(a,pile(p,f,q))
        n=s.g('N'); o=T(s.sm('o',.66),1,0,C-X*.66); b=bb(n); y=bb(o); w=y[2]-y[0]; e=pile(n,T(o,1,b[2]+s.SB*.9-y[0]),T(u,w/(ub[2]-ub[0]),b[2]+s.SB*.9-ub[0]*w/(ub[2]-ub[0]),y[1]-52-ub[3],1)); s.put('№',e)
        d=s.g('°'); b=bb(d)
        for a,c in('℃C','℉F'): s.put(a,pile(d,T(s.g(c),1,b[2]+s.SB*.8-bb(s.g(c))[0])))
        s.put('Å',s.g('Å') if s.has('Å') else s.g('A'),s.w('Å') if s.has('Å') else s.w('A')); l=s.g('l'); s.put('ℓ',l,s.w('l'))
        for i,t in enumerate(['I','II','III','IV','V','VI','VII','VIII','IX','X']):
            p=s.word(t,1,gap=max(34,s.SB*1.35)); s.put(chr(0x2160+i),p,None,s.SB*.7,s.SB*.7); s.put(chr(0x2170+i),s.word(t.lower(),1,gap=max(32,s.SB*1.3)),None,s.SB*.7,s.SB*.7)
        for x in('‼!!','⁇??','⁈?!','⁉!?'): s.put(x[0],s.word(x[1:],1,gap=max(26,s.SB*.8)))
        p=s.g('.'); b=bb(p); e=(b[2]-b[0])*.7; s.put('‥',pile(p,T(p,1,b[2]-b[0]+e)),s.w('.')+b[2]-b[0]+e)
        if not s.has('⋯'): p=s.g('…'); b=bb(p); s.put('⋯',T(p,1,0,s.ax-(b[1]+b[3])/2),s.w('…'))
        for a,c in('‐-','‑-','―—','⎯—','⟨〈','⟩〉'):
            if s.has(c): s.put(a,s.g(c),s.w(c))
        y,e=bb(s.g('-')),bb(s.g('=')); s.put('−',mid(T(s.g('-'),(e[2]-e[0])/(y[2]-y[0]),ky=1),(e[0]+e[2])/2,(y[1]+y[3])/2),s.w('='))
        c=s.g(','); s.put('‚',c,s.w(',')); b=bb(c); g=(b[2]-b[0])*1.25; s.put('„',pile(c,T(c,1,g)),s.w(',')+g)
        h=s.g("'"); b=bb(h); s.put('′',T(rot(T(h,.9),-12,b[0],b[3]),1,0,0)); p=s.g('′'); w_=lambda c:bb(s.g(c))[2]-bb(s.g(c))[0]; g=max(w_('′')*.86+14,clear(p,p,max(30,.72*(w_('"')-2*w_("'"))))); s.put('″',pile(p,T(p,1,g)));      # 두 획의 틈은 큰따옴표의 7할까지는 벌린다
        s.put('‾',T(s.g('_'),1,0,C+60-bb(s.g('_'))[3]),s.w('_')); s.put('¯',T(s.g('-'),1.1,0,C-bb(s.g('-'))[3]))
        for a,c in('¡!','¿?'): p=s.g(c); b=bb(p); s.put(a,half(p,b[0]+b[2],s.X),s.w(c))
        p=s.g('|'); b=bb(p); y=s.ax; s.put('¦',cut(p,rect(b[0]-9,y-46,b[2]+9,y+46)),s.w('|')); q=s.g('+'); y=bb(q); v=T(q,.86,0,0,ky=1); I=s.g('|'); i=bb(I); z=(y[2]-y[0])*.4; vb=T(I,1,0,0,ky=(C+90)/(i[3]-i[1])); i=bb(vb); vb=T(vb,1,-(i[0]+i[2])/2,-90-i[1]); hb=lambda yy:mid(T(s.g('-'),2*z*1.15/(bb(s.g('-'))[2]-bb(s.g('-'))[0]),ky=.9),0,yy)
        s.put('†',J(vb,hb(C*.68))); s.put('‡',J(vb,hb(C*.72),hb(C*.2))); s.put('‰',s.permille())
        P=s.g('P'); b=bb(P); q=fx(P,b[0]+b[2]); z=slab(q,C*.2)[-1]; t=z[1]-z[0]; I=T(keep(T(s.g('|'),1,ky=(C+80)/(bb(s.g('|'))[3]-bb(s.g('|'))[1])),rect(-999,-2999,2999,2999)),1); i=bb(I); s.put('¶',pile(q,T(I,1,b[2]+max(26,s.SB*.8)-i[0],-80-i[1])))
        p=s.g('c'); I=s.g('|'); i=bb(I); b=bb(p); I=T(I,min(1,s.t*.5/(i[2]-i[0])),ky=(X+170)/(i[3]-i[1])); i=bb(I); x=(b[0]+b[2])/2+8; I=T(I,1,x-(i[0]+i[2])/2,-85-i[1]); a=op(I,rect(-99,40,2999,X-40),PathOp.DIFFERENCE); s.put('¢',J(p,a) if s.t>120 or not s.box else J(p,I),s.w('c')); r=s.g('°'); b=bb(r); q=[(1,1),(1,-1),(-1,1),(-1,-1)]
        o=T(s.g('o'),.82,ky=.82) if s.box else cut(rect(0,0,220,250,(110,)*4),rect(s.t,s.hb,220-s.t,250-s.hb,(110-s.t,)*4)); b=bb(o); w2,h2=(b[2]-b[0])/2,(b[3]-b[1])/2; o=mid(o,0,s.ax); bar=T(s.g('-'),.42,ky=.8); s.put('¤',J(o,*[mid(rot(bar,45*i*j),i*(w2*.92+16),s.ax+j*(h2*.92+16)) for i,j in q])); s.put('µ',s.mu(),s.w('u'))
    def post(s,cx,y0,y1,k=.96):
        """세로 막대 글자를 줄기 굵기로 맞춘 기둥"""
        p=s.g('|'); b=bb(p); p=T(p,s.t*k/(b[2]-b[0]),ky=(y1-y0)/(b[3]-b[1])); b=bb(p); return T(p,1,cx-(b[0]+b[2])/2,y0-b[1])
    def longs(s):
        """긴 s: f에서 가로 가지를 뗀 꼴. 가지가 떨어진 조각이면 빼고, 한 덩이면 기둥을 따라 벤다. 마디가 볼록한 벌은 j를 반 바퀴 돌려 쓴다"""
        f=s.g('f'); b=bb(f); X=s.X
        if s.n in(4,8): p=half(s.dotless('j'),0,0); q=bb(p); k=(b[3]-b[1])/(q[3]-q[1]); return T(p,1,0,b[1]-q[1]*k,ky=k)
        if s.n in(6,7): return pile(*[q for q in parts(f) if not(lambda y:y[3]-y[1]<X*.35 and X*.6<(y[1]+y[3])/2<X*1.02)(bb(q))])
        lo,hi=(425,520) if s.n==5 else (410,589.5); u,v=slab(f,lo-2),slab(f,hi); P=core.poly
        p=cut(f,P((u[-1][1],lo),(999,lo),(999,hi),(v[-1][1],hi)))
        return p if s.n==5 else cut(p,P((u[0][0],lo),(-499,lo),(-499,hi),(v[0][0],hi)))      # 탱자명조는 왼쪽 가시를 남긴다(옛 활자의 긴 s처럼)
    def through(s,p,q,keep_=.42):
        """p를 가로지르는 획 q. 속공간이 너무 메워지면 q를 p의 바깥에만 남긴다"""
        hole=cut(solid(p),p); a=area(hole); e=J(p,q)
        if a<60 or area(cut(solid(p),e))>=a*keep_: return e
        return J(p,cut(q,hole))
    def permille(s):
        """%의 오른쪽 아래 동그라미를 하나 더 놓는다"""
        p=s.g('%'); b=bb(p); mx,my=(b[0]+b[2])/2,(b[1]+b[3])/2; P=parts(p); lo=[q for q in P if (lambda c:(c[0]+c[2])/2>mx and (c[1]+c[3])/2<my and c[3]-c[1]<(b[3]-b[1])*.72)(bb(q))]
        if not lo: lo=[keep(p,rect(mx+(b[2]-b[0])*.04,-300,2999,b[1]+(b[3]-b[1])*.5))]
        o=pile(*lo); c=bb(o); return pile(p,T(o,1,c[2]-c[0]+max(18,s.SB*.6)))
    def mu(s): u=s.g('u'); z=slab(u,s.X*.55)[0]; l=slab(s.g('p'),s.X*.3)[0]; p=keep(s.g('p'),rect(l[0]-40,-600,l[1]+30,s.h)); return J(u,T(p,1,z[0]-l[0]))
    # ── 그리스
    def tail(s,x):
        """p의 내리긋기만 깨끗하게 떼어 x에 놓는다(배의 조각이 딸려 오지 않게)"""
        p=s.g('p'); l=slab(p,-60)[0]; low=keep(p,rect(-99,-600,2999,-16)); q=Path()
        for c in parts(low):
            b=bb(c)
            if b[2]>l[0]+2 and b[0]<l[1]-2: q=J(q,c) if len(list(q.segments)) else c
        return T(J(q,keep(p,rect(l[0],-24,l[1],62))),1,x-(l[0]+l[1])/2)
    def widen(s,p,y,need):
        """u, U의 가운데를 벌려 기둥 하나가 더 들어갈 자리를 낸다"""
        z=slab(p,y); g=z[-1][0]-z[0][1]; d=need-g
        if d<=2: return p
        m=(z[0][1]+z[-1][0])/2; v=[a for a in slab(p.transform(0,1,1,0,0,0),m) if a[0]<y]; b=bb(p); e=J(T(keep(p,rect(b[0]-9,-900,m,1500)),1,-d/2),T(keep(p,rect(m,-900,b[2]+9,1500)),1,d/2))
        for a in v[:1]: e=J(e,rect(m-d/2-2,a[0],m+d/2+2,a[1]))
        return T(e,1,d/2)
    def greek(s):
        C,X=s.C,s.X; s.put('κ',s.g('ĸ'),s.w('ĸ'))
        for a,c in SAME.items(): s.put(a,s.g(c),s.w(c))
        s.put('Ω',s.omega()) ; s.put('Γ',fy(s.g('L'),C),s.w('L')); s.put('Λ',fy(s.g('V'),C) if s.n!=5 else s.g('V').transform(-1,0,0,-1,s.w('V'),C),s.w('V')); w=bb(s.g('A'))
        if s.n==3: t=s.g('△'); b=bb(t); p=T(t,(w[2]-w[0])*1.04/(b[2]-b[0]),ky=C/(b[3]-b[1])); s.put('Δ',T(p,1,0,-bb(p)[1]))
        else: p=s.g('Λ'); b=bb(p); q=bb(s.g('-')); s.put('Δ',J(p,mid(T(s.g('-'),(b[2]-b[0]-8)/(q[2]-q[0]),ky=s.kb),(b[0]+b[2])/2,s.hb/2)),s.w('Λ'))
        s.put('∆',s.g('Δ'),s.w('Δ'))
        o=s.g('O'); b=bb(o); y=bb(s.g('-')); k=(b[2]-b[0])*.36/(y[2]-y[0]); s.put('Θ',J(o,mid(T(s.g('-'),k,ky=.9*s.kb),(b[0]+b[2])/2,C/2)),s.w('O')); e=s.g('E'); b=bb(e); W=b[2]-b[0]
        top=lambda c,y0,y1:keep(s.g(c),rect(-999,y0,2999,y1)); z=slab(e,C*.5)[0]; hy=s.hb
        dash=lambda w,yy:mid(T(s.g('-'),w/(y[2]-y[0]),ky=s.kb),W/2,yy); s.put('Ξ',pile(dash(W*1.04,C-hy/2),dash(W*.82,C/2),dash(W*1.04,hy/2))); s.put('Σ',s.sigma())
        g=s.g('Γ'); hh=s.g('H'); u=fy(s.g('U'),C); n=bb(hh); mbar=lambda x0,x1,yy,kk=1:mid(T(s.g('-'),(x1-x0)/(y[2]-y[0]),ky=kk*s.kb),(x0+x1)/2,yy); z=slab(hh,C*.25); yb=C/2
        i=s.g('I'); a=bb(i); legs=J(T(i,1,n[0]-a[0]),T(i,1,n[2]-a[2]),mbar(n[0],n[2],C-hy/2)); s.put('Π',legs,s.w('H')); s.put('∏',T(legs,1.05,0,-60,ky=(C+120)/C)); i=s.g('I'); a=bb(i); o2=T(s.g('O'),.96,ky=.68); b=bb(o2); s.put('Φ',s.through(mid(o2,(b[0]+b[2])/2,C/2),mid(i,(b[0]+b[2])/2,C/2)))
        v=T(s.g('U'),1.06 if s.t<170 else 1,0,0,ky=.74); k=.96 if s.t<170 else .8; v=s.widen(v,C*.5,s.t*k+2*max(44,s.t*.42)); b=bb(v); v=T(v,1,0,C-b[3]); s.put('Ψ',J(s.post((b[0]+b[2])/2,0,C,k),v)); s.put('∑',s.sigma(-60,C+60) if s.n not in(3,4) else T(s.g('Σ'),1.08,0,-60,ky=(C+120)/C))
        # 소문자
        o=s.g('o'); b=bb(o); r=s.dotless('i'); rb=bb(r); z=slab(s.g('d'),X*.5); d=s.g('d'); st=keep(d,rect(-99,-99,2999,X)); s.put('α',st if s.n!=3 else J(o,T(s.g('ı'),1,b[2]-bb(s.g('ı'))[2])),s.w('d') if s.n!=3 else s.w('o')); q=s.g('β') if s.has('β') else None
        p=s.g('B'); l=slab(s.g('p'),-60)[0]; low=keep(s.g('p'),rect(-99,-600,2999,60)); zz=slab(p,C*.3)[0]; s.put('β',J(T(p,.92),T(low,1,zz[0]*.92-l[0])),s.w('B')*.92); v=s.g('v'); b=bb(v); s.put('γ',J(v,s.tail((b[0]+b[2])/2)),s.w('v')); s.put('δ',fx(s.g('6'),s.w('6')),s.w('6')); s.put('∂',fx(s.g('6'),s.w('6')),s.w('6'))
        p=fx(s.g('3'),s.w('3')); k=X/C; s.put('ε',thick(T(p,k*1.04,ky=k),s.d),s.w('3')*k*1.04); s.put('ζ',J(T(p,.9,ky=1),T(low,0.001,-999,0)) if False else T(p,.86,0,-60,ky=1.1),s.w('3')*.86); n=s.g('n'); z=slab(n,X*.3)[-1]; s.put('η',J(n,s.tail(z[1]-(l[1]-l[0])/2)),s.w('n')); p=s.g('0'); b=bb(p); s.put('θ',J(T(p,.9),mid(T(s.g('-'),(b[2]-b[0])*.62/(y[2]-y[0]),ky=.85),(b[0]+b[2])*.45,C/2)),s.w('0')*.9)
        s.put('ι',s.g('ı'),s.w('ı')); s.put('λ',fy(s.g('y'),X) if s.n!=3 else s.lam(),s.w('y')); k_=keep(s.g('k'),rect(-99,-99,2999,X)); s.put('μ',s.g('µ'),s.w('µ')); s.put('ξ',T(p,.001) if False else T(fx(s.g('3'),s.w('3')),.86,0,-120,ky=1.18),s.w('3')*.86)
        b=bb(n); i=s.g('ı'); a=bb(i); d=(b[2]-b[0])*.03; k=1 if a[2]-a[0]<(b[2]-b[0])*.42 else (b[2]-b[0])*.4/(a[2]-a[0]); i=T(i,k,ky=1); a=bb(i); s.put('π',J(T(i,1,b[0]+d-a[0]),T(i,1,b[2]-d-a[2]),mbar(b[0]-34,b[2]+34,X-hy/2)),s.w('n')+50); s.put('ρ',s.g('p'),s.w('p')); b=bb(o); s.put('σ',J(o,mbar((b[0]+b[2])/2,b[2]+60,X-hy*.45,.9)),s.w('o')+60)
        c=s.g('c'); b=bb(c); co=s.g(','); q=bb(co); s.put('ς',J(c,T(co,1,b[2]-q[2]-10,b[1]+hy*.8-q[3])),s.w('c')); p=s.g('T'); s.put('τ',thick(T(p,X/C),s.d),s.w('T')*X/C); lo=bb(s.g('p'))[1]; b=bb(o); ln=s.post; s.put('φ',s.through(o,ln((b[0]+b[2])/2,lo,C)),s.w('o')); p=s.g('x'); b=bb(p); k=(X-lo)/(b[3]-b[1]); s.put('χ',T(p,1,0,lo-b[1]*k,ky=k),s.w('x')); k=.96 if s.t<170 else .8; p=s.widen(s.g('u'),X*.7,s.t*k+2*max(44,s.t*.4)); b=bb(p); s.put('ψ',J(p,ln((b[0]+b[2])/2,lo,C,k)),b[2]+s.w('u')-bb(s.g('u'))[2])
    def integral(s):
        """J의 아래 고리와, 반 바퀴 돌린 J의 위 고리를 한 기둥으로 잇는다"""
        C=s.C; j=s.g('J'); b=bb(j); z=slab(j,C*.55)[-1]; m=(z[0]+z[1])/2; k=.8; lo=keep(j,rect(-999,-999,2999,C*.52)); hi=half(lo,2*m,C); H=C+230; e=T(J(lo,hi),k,ky=1); b=bb(e); y=H/(b[3]-b[1]); 
        if y>1.02:      # 곧은 기둥만 늘인다
            d=(H-(b[3]-b[1]))/2; st=keep(j,rect(z[0]-1,C*.40,z[1]+1,C*.56)); q=bb(st); v=(2*d+24)/(q[3]-q[1]); st=T(st,k,0,C*.5-(q[1]+q[3])/2*v,ky=v); e=J(T(lo,k,0,-d,ky=1),T(hi,k,0,d,ky=1),st)
        return T(e,1,0,s.ax-(bb(e)[1]+bb(e)[3])/2)
    def sigma(s,y0=0,y1=None):
        """E의 가로 끝과 이 벌의 빗금으로 짠 Σ. y0에서 y1까지, 획 굵기는 그대로 두고 키만 바꾼다"""
        P=core.poly; h,t=s.hb,s.t; y1=s.C if y1 is None else y1; m=(y0+y1)/2
        if s.n==1: nib=Nib(1); d=(y1-y0-700)/2; W=355; a,b,c,e,f=(30,y1-80),(W,y1-60),(262+d*.4,m-24),(18,y0-2),(W+26,y0+10); return J(nib.run(a,c,e),nib.run(a,b),nib.run(e,f))
        if s.n==2: return P((6,y1+2),(270,y1-5),(548,y1),(536,y1-138),(290,y1-186),(470,m+6),(286,y0+188),(546,y0+142),(552,y0-2),(250,y0+4),(0,y0-4),(2,y0+176),(206,m-4),(0,y1-168))
        if s.n==5:
            u=(y1-y0-700)/2; vx,vy=398+u*.5,m+4; dx,dy=vx-136,y1-32-vy; q=math.hypot(dx,dy); k=84/q; ax,ay=136-dy*k,y1-32-dx*k; ax-=(y1-ay)*dx/dy                     # 굵은 빗금의 왼쪽 모서리가 윗선과 만나는 곳
            ex,ey=vx-70,vy-4-(y0+33); r=math.hypot(ex,ey); lx,ly=vx-ey*34/r,vy-4+ex*34/r; g=ey/ex; w=(y1-ly+g*(lx-ax))/(dy/dx+g); nx,ny=ax+w,y1-w*dy/dx
            return core.shape(('M',(ax,y1)),('L',(447,y1)),('C',(457,y1),(466,y1-1),(476,y1-1)),('C',(502,y1-1),(528,y1-3),(553,y1+4)),('C',(533,y1-34),(532,y1-76),(532,y1-119)),('L',(532,y1-150)),('C',(514,y1-78),(445,y1-32),(370,y1-32)),('L',(136,y1-32)),('L',(vx,vy)),('L',(vx,vy-4)),('L',(70,y0+33)),('L',(233,y0+31)),('C',(338,y0+31),(519,y0+16),(566,y0+132)),('C',(548,y0+46),(459,y0),(368,y0)),('L',(ax,y0)),('L',(ax,ly-g*(lx-ax))),('L',(nx,ny)))
        if s.n==6:
            D=P((0,y1),(196,y1),(196,y1-150),(440,m+40),(440,m-40),(196,y0+150),(196,y0),(0,y0),(0,y0+190),(212,m),(0,y1-190)); return pile(D,rect(221,y1-144,532,y1,(0,0,144,0)),rect(221,y0,532,y0+144,(0,144,0,0)))
        if s.n==7:
            W=450; tail=lambda y:P((0,y),(W,y),(W-49,y+59),(W,y+118),(0,y+118)); dx=240; dy=y1-118-m-6; w=118*math.hypot(dx,dy)/dy; a=w*30/122; g=w*16/122; bar=lambda x,w,ya,yb,k:P((x,ya),(x+w,ya),(x+w+k,yb),(x+k,yb))      # 위 빗금은 겉, 아래 빗금은 안(세 줄). 꺾이는 곳은 > 처럼 반듯하게 끊는다
            return pile(J(P((0,y1-90),(w,y1-90),(w,y1-118),(w+dx,m+6),(dx,m+6),(0,y1-118)),tail(y1-118)),*[bar(dx+i*(a+g),a,m-6,y0+131,-dx*(m-6-y0-131)/dy) for i in range(3)],tail(y0))
        C=y1; W=bb(s.g('Z'))[2]-bb(s.g('Z'))[0]+10; return orient(P((0,y1),(W,y1),(W,y1-h),(t*1.22,y1-h),(W*.80,m),(t*1.22,y0+h),(W,y0+h),(W,y0),(0,y0),(0,y0+h*1.15),(W*.80-t*1.12,m),(0,y1-h*1.15)))
    def root(s):
        """제곱근. 짧은 왼 다리, 긴 오른 다리, 덮개"""
        P=core.poly; T1=s.C+34
        if s.n==1: nib=Nib(.72); a,b,c,d=(0,318),(112,-2),(300,T1-54),(540,T1-46); return J(nib.run(a,b,c),nib.run(c,d))
        if s.n==2: return P((8,396),(158,410),(214,236),(372,T1),(790,T1-6),(782,T1-130),(478,T1-122),(286,-4),(138,2))
        if s.n==5: k=(T1-22-700)*.312; return core.shape(('M',(-6,316)),('C',(22,330),(58,360),(84,400)),('L',(206,128)),('L',(384+k,T1-22)),('L',(590,T1-22)),('C',(640,T1-22),(688,T1-38),(712,T1-58)),('C',(690,T1-64),(664,T1-68),(620,T1-68)),('L',(407+k,T1-68)),('L',(200,-20)),('L',(196,-20)),('L',(43,330)),('C',(28,322),(12,318),(-6,316)))
        if s.n==6: r=P((221,0),(299,0),(520,T1),(388,T1),(221,86)); return pile(P((0,430),(0,356),(118,0),(196,0),(196,86),(146,430)),r,cut(rect(420,T1-112,850,T1,(0,0,112,0)),thick(r,25)))
        if s.n==7:
            r=J(P((170,0),(270,0),(270+.3*T1,T1),(170+.3*T1,T1)),P((180+.3*T1,T1),(870,T1),(830,T1-50),(870,T1-100),(180+.3*T1,T1-100))); f=lambda e,y:(e-.3*y,y); return pile(r,*[P(f(e,(e-156)/.6),f(e+26,(e-130)/.6),f(e+26,430),f(e,430)) for e in(168,208,248)])
        v=s.g('V'); b=bb(v); z=slab(v,b[3]*.8); q=z[-1]; m=(b[0]+b[2])/2; T1=b[3]+30; return J(cut(v,rect(b[0]-9,b[3]*.5,m,b[3]+99)),rect(q[0],b[3]*.5,q[1],T1),rect(q[0],T1-s.hb*.9,q[1]+240,T1))
    def neq(s):
        """=를 가로지르는 빗금. 빗금이 앞이고 틈을 두어 = 두 줄이 끊긴다"""
        q=s.g('='); b=bb(q); x,y=(b[0]+b[2])/2,(b[1]+b[3])/2; H=(b[3]-b[1])/2+78; w,g=dict([(2,(56,22)),(6,(56,25)),(7,(48,14))]).get(s.n,(0,0)); k=H*.5
        if s.n==4: l=bb(s.g('/')); sl=T(s.g('/'),.92,ky=2*(H+10)/(l[3]-l[1])); sl=mid(sl,x,y); g=20
        elif w: sl=core.poly((x-k-w,y-H),(x-k+w,y-H-(6 if s.n==2 else 0)),(x+k+w,y+H),(x+k-w,y+H+(6 if s.n==2 else 0)))
        else: y_=bb(s.g('-')); return J(q,mid(rot(T(s.g('-'),(b[2]-b[0])*1.02/(y_[2]-y_[0]),ky=.8),58),x,y))
        return pile(cut(q,thick(sl,g)),sl)
    def lam(s):
        """역빗금에 왼쪽 다리를 댄다"""
        p=s.g('\\'); b=bb(p); W=bb(s.g('v'))[2]-bb(s.g('v'))[0]; p=T(p,W*.92/(b[2]-b[0]),ky=s.C/(b[3]-b[1])); b=bb(p); p=T(p,1,-b[0],-b[1]); q=slab(p,s.X*.62)[0]; g=fx(p,W*.92); y=slab(g,s.X*.62)[0]; g=keep(g,rect(-999,-9,2999,s.X*.62)); return J(p,T(g,1,q[0]-y[0]-4))
    def omega(s):
        o=s.g('O'); b=bb(o); W=b[2]-b[0]; C=s.C; g=W*.2; cx=(b[0]+b[2])/2; y=bb(s.g('-')); f=W*.4; hy=s.h
        p=T(o,1,0,C-(C-hy*.2)*b[3]/b[3]) if False else cut(o,rect(cx-g*.62,-99,cx+g*.62,C*.34),rect(b[0]-9,-99,b[2]+9,hy*.3)); q=T(s.g('-'),f/(y[2]-y[0])); q=T(q,1,0,-bb(q)[1]); z=bb(q); return J(p,T(q,1,b[0]-z[0]),T(q,1,b[2]-z[2]))
    # ── 셈과 화살표
    def math_(s):
        g,w,put,ax=s.g,s.w,s.put,s.ax; C=s.C; y=bb(g('-')); h=s.h; eq=bb(g('=')); W=eq[2]-eq[0]; cx=(eq[0]+eq[2])/2
        bar=lambda ww,x,yy,k=1,r=0:mid(rot(T(g('-'),ww/(y[2]-y[0]),ky=k),r),x,yy)
        put('≠',s.neq(),w('='))
        for a,c in('≤<','≥>'): p=T(g(c),1,0,0,ky=.86); b=bb(p); p=T(p,1,0,ax+h*.55+20-(b[1]+b[3])/2); b=bb(p); put(a,pile(p,bar(b[2]-b[0],(b[0]+b[2])/2,b[1]-max(26,h*.4)-h*.42,.84)),w(c))
        q=g('~'); b=bb(q); z=(b[3]-b[1])*.5+max(14,h*.18); put('≈',pile(T(q,1,0,z*.92,ky=1),T(q,1,0,-z*.92)),w('~')); put('∼',q,w('~')); put('〜',mid(T(q,min(1.4,s.A*.86/(b[2]-b[0]))),s.A/2,ax),'A'); put('∽',fx(q,w('~')),w('~')); d=max(h+max(24,h*.44),1); put('≡',pile(*[bar(W,cx,ax+i*d,.9) for i in(-1,0,1)]),w('='))
        o=g('.'); b=bb(o); r=(b[2]-b[0])/2; at=lambda x,yy,k=1:mid(T(o,k),x,yy); put('≒',pile(g('='),at(eq[0]+r*.9,eq[3]+26+r*.9,.9),at(eq[2]-r*.9,eq[1]-26-r*.9,.9)),w('=')); q=max(W*.42,r*1.75); put('∴',pile(at(-q,ax-q*.72),at(q,ax-q*.72),at(0,ax+q*.72))); put('∵',pile(at(-q,ax+q*.72),at(q,ax+q*.72),at(0,ax-q*.72)))
        i=g('|'); b=bb(i); put('∥',pile(i,T(i,1,(b[2]-b[0])+max(44,s.SB*1.2)))); L=g('L'); b=bb(L); t=T(L,.86,ky=.6); t=T(t,1,0,ax-(bb(t)[1]+bb(t)[3])/2); put('⊥',(lambda p:T(p,1,0,ax-(bb(p)[1]+bb(p)[3])/2))(T(fy(g('T'),C),.9,ky=.62))); q=T(g('<'),1); b=bb(q); q=keep(q,rect(-999,-999,2999,(b[1]+b[3])/2)); 
        n8=not s.box; tt,hh=s.t,s.hb
        def cupr(x0,y0,x1,y1): q=(x1-x0)*.5; return cut(rect(x0,y0,x1,y1,(q,0,0,q)),rect(x0+tt,y0+hh,x1+99,y1-hh,(max(0,q-tt),0,0,max(0,q-tt))))
        def cupu(x0,y0,x1,y1): q=(x1-x0)*.5; return cut(rect(x0,y0,x1,y1,(0,0,q,q)),rect(x0+tt,y0+hh,x1-tt,y1+99,(0,0,max(0,q-tt),max(0,q-tt))))
        V=T(g('V'),.86,ky=.62); V=T(V,1,0,ax-(bb(V)[1]+bb(V)[3])/2); put('∨',V); put('∧',fy(V,2*ax)); U_=T(g('U'),.86,ky=.62); U_=T(U_,1,0,ax-(bb(U_)[1]+bb(U_)[3])/2); U_=cupu(0,ax-160,250,ax+160) if n8 else U_; put('∪',U_); put('∩',fy(U_,2*ax)); R=rot(U_,-90,0,ax) if not n8 else cupr(0,ax-150,260,ax+150); b=bb(R); R=mid(R,0,ax); put('⊂',R) ; put('⊃',fx(R,0)); b=bb(R); dd=pile(T(R,1,0,h*.5+14),bar(b[2]-b[0],(b[0]+b[2])/2,b[1]-h*.45,.8)); put('⊆',dd); put('⊇',fx(dd,0)); E=J(R,bar((b[2]-b[0])*.8,b[0]+(b[2]-b[0])*.5,ax,.84)); put('∈',E); put('∋',fx(E,0))
        v=rot(T(g('<'),1),0); L2=J(bar(W*1.02,0,ax-W*.42,.95),(lambda p:T(p,1,-W*.51-bb(p)[0],ax-W*.42-h*.475-bb(p)[1]))(rot(T(g('-'),W*.98/(y[2]-y[0]),ky=.95),48))); put('∠',L2); a=g('A'); b=bb(a); put('∀',half(a,w('A'),C),w('A')); put('∃',fx(g('E'),w('E')),w('E')); d=g('Δ'); b=bb(d); put('∇',fy(d,b[1]+b[3] if abs(b[1])>=12 else C),w('Δ'))
        rows=lambda p:[v for b in[bb(p)] for k in range(1,24) for v in[slab(p,b[1]+(b[3]-b[1])*k/24)] if v]; room=min([v[1][0]-v[0][1] for v in rows(g('«')) if len(v)>1] or [0])*(1.2 if s.t>=120 else 1)      # « 두 획 사이의 가장 좁은 틈. ≪도 그보다 좁아지지 않게 벌린다
        for a,c in('≪<','≫>'): p=T(g(c),.84,ky=.92); b=bb(p); e=max(34,(b[2]-b[0])*(.5 if s.t<120 else .62),max(v[-1][1]-v[0][0] for v in rows(p))+room if s.n in(1,2,3,8) else 0); z=thick(T(p,.7,ky=1),9); q=pile(p,T(p,1,e)) if s.t<120 else pile(z,T(z,1,clear(z,z,30))) if s.n==6 else J(p,T(p,1,e)); put(a,T(q,1,0,ax-(b[1]+b[3])/2))
        e=rot(g('8'),90) if not n8 else (lambda o:J(o,T(o,1,215-tt)))(cut(rect(0,0,215,250,(107,)*4),rect(tt*.86,hh,215-tt*.86,250-hh,(107-tt*.86,)*4))); b=bb(e); k=min(1,W*1.55/(b[2]-b[0])) if not n8 else 1; e=T(e,k); put('∞',mid(e,0,ax)); a=g('∞'); b=bb(a); q=slab(a,(b[1]+b[3])/2); z=q[-1][0] if s.n==6 else b[2]-(b[2]-b[0])*.17; put('∝',mid(cut(a,rect(z-1,-999,2999,2999)),0,ax)); put('√',s.root())
        put('∫',s.integral()); p=g('∫'); b=bb(p); put('∬',J(p,T(p,1,max((b[2]-b[0])*.62,clear(p,p,max(40,min(70,s.t*.45))))))); put('∮',s.contour(p) if s.n in(1,6,7,8) else J(p,mid(T(g('°'),.9),(b[0]+b[2])/2,(b[1]+b[3])/2)))
        o=g('○'); rb=bb(o); put('⊙',pile(T(o,1),inside(solid(o) if s.n in(3,8) else g('●'),(rb[2]-rb[0])*.28,(rb[3]-rb[1])*.28,(rb[0]+rb[2])/2,(rb[1]+rb[3])/2)),'A'); q=T(g('('),1); q=rot(q,-90); b=bb(q); q=T(q,min(1,W*1.2/(b[2]-b[0]))); put('⌒',mid(q,0,ax+40)); p=J(bar(W,cx,ax+h*.1),(lambda e:T(e,1,eq[2]-bb(e)[2],ax+h*.6-bb(e)[3]))((lambda a,q:T(a,h/(q[2]-q[0]),ky=(h+C*.2)/(q[3]-q[1])))(g('|'),bb(g('|'))))); put('¬',p,w('=')); put('￢',mid(p,s.A/2),'A')
        # 화살표
        a=g('→'); b=bb(a); m=((b[0]+b[2])/2,(b[1]+b[3])/2); W2=b[2]-b[0]; put('↔',s.double(True) if s.n==7 else s.both(a,.2),w('→')*1.12); u=g('↑'); b=bb(u); v=turn90(s.both(turn90(u),.2)); q=bb(v); k=min(1,(b[3]-b[1])*(1.12 if s.box else 1)/(q[3]-q[1])); put('↕',mid(T(v,k),w('↑')/2,(b[1]+b[3])/2),w('↑'))
        k=.94
        for c,d in(('↗',45),('↖',135),('↙',225),('↘',315)): put(c,mid(T(rot(a,d),k),0,m[1]))
        # 두 줄 화살표
        a,b=s.double(); put('⇒',a,w('→')); put('⇔',b,w('→')*1.12); put('⇐',fx(g('⇒'),w('⇒')),w('⇒'))
    def both(s,a,d):
        """오른쪽 화살표를 좌우로 맞붙인다. 화살촉만 부딪치지 않게 몸통을 d만큼 늘인 뒤 1.12배 너비로 맞춘다"""
        b=bb(a); W=b[2]-b[0]; m=(b[0]+b[2])/2; R=keep(a,rect(m,-999,2999,2999)); q=keep(a,rect(b[0]+W*.22,-999,b[0]+W*.3,2999)); D=W*d; z=bb(q); mid_=T(q,(2*D+20)/(z[2]-z[0]),ky=1); z=bb(mid_); e=J(T(R,1,D),T(mid_,1,m-(z[0]+z[2])/2),T(fx(R,2*m),1,-D)); z=bb(e); k=W*1.12/(z[2]-z[0]); return mid(T(e,k),m*1.12,(b[1]+b[3])/2)
    # ── 도형과 그림 기호
    def shapes(s):
        g,w,put=s.g,s.w,s.put; A=s.A; cx,cy=s.cx,s.cy
        def wide(c,ww=None): p=g(c); b=bb(p); k=min(1,(ww or A*.92)/(b[2]-b[0])); return T(p,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k)
        for c,o,d in('▶▲r','▷△r','◀▲l','◁△l'): p=rot(wide(o),-90 if d=='r' else 90,cx,cy); b=bb(p); k=min(1,A*.92/(b[2]-b[0])); put(c,mid(T(p,k),cx,cy),'A')
        O=wide('○'); D=wide('●'); b=bb(O); W,Hh=b[2]-b[0],b[3]-b[1]; put('◎',pile(O,inside(g('○') if s.t<120 else g('●'),W*.46,Hh*.46,cx,cy)),'A'); hl=keep(D,rect(-999,-999,cx,2999)); put('◐',J(O,hl),'A'); put('◑',fx(J(O,hl),2*cx),'A'); q=wide('◇'); b=bb(q); put('◈',pile(q,inside(solid(q) if s.n==3 else g('◆'),(b[2]-b[0])*.4,(b[3]-b[1])*.4,cx,cy)),'A')
        Q=wide('□'); S_=solid(Q,1); b=bb(Q); W=b[2]-b[0]; Hh=b[3]-b[1]; put('▣',pile(Q,inside(S_ if s.n==3 else g('■'),W*.42,Hh*.42,cx,cy)),'A'); t=max(26,W*.055); ln=lambda f:J(Q,keep(S_,pile(*f))); hz=[rect(-99,b[1]+Hh*(i+.5)/6-t/2,A+99,b[1]+Hh*(i+.5)/6+t/2) for i in range(6)]; vt=[rect(b[0]+W*(i+.5)/6-t/2,-999,b[0]+W*(i+.5)/6+t/2,2999) for i in range(6)]
        put('▤',ln(hz),'A'); put('▥',ln(vt),'A'); put('▦',J(ln(hz),keep(S_,pile(*vt))),'A'); dg=lambda r:[rot(rect(cx-999,cy+(i-4)*W*.2-t/2,cx+999,cy+(i-4)*W*.2+t/2),r,cx,cy) for i in range(9)]; put('▧',ln(dg(-45)),'A'); put('▨',ln(dg(45)),'A'); put('▩',J(ln(dg(45)),keep(S_,pile(*dg(-45)))),'A')
        s.bullets(solid(O),solid(Q,1))
        hb=wide('♥'); t=max(30,min(s.t*.42,62)) if s.n!=3 else s.t; line=lambda p:keep(edge(p,t),p); plain=heart(cx,cy,A*.86,A*.8) if s.n==3 else hb; put('♡',line(plain),'A'); b=bb(hb); W=b[2]-b[0]; Hh=b[3]-b[1]
        foot=lambda y1:core.poly((cx-W*.2,b[1]-Hh*.02),(cx+W*.2,b[1]-Hh*.02),(cx+t*.5,y1),(cx-t*.5,y1)); sp=J(T(fy(hb,2*cy),1,0,Hh*.12-0) if False else mid(T(fy(hb,0),.94,ky=.86),cx,cy+Hh*.08),foot(cy)); put('♠',sp,'A'); put('♤',line(sp if s.n!=3 else J(mid(T(fy(plain,0),.94,ky=.86),cx,cy+Hh*.08),foot(cy))),'A'); r=W*.255; cl=J(*[inside(g('●'),2*r,2*r,x,y) for x,y in((cx,cy+Hh*.26),(cx-W*.25,cy-Hh*.08),(cx+W*.25,cy-Hh*.08))],rect(cx-W*.1,cy-Hh*.1,cx+W*.1,cy+Hh*.1),foot(cy)); put('♣',cl,'A'); put('♧',line(cl if s.n!=3 else J(*[ell(x,y,r,r) for x,y in((cx,cy+Hh*.26),(cx-W*.25,cy-Hh*.08),(cx+W*.25,cy-Hh*.08))],rect(cx-W*.1,cy-Hh*.1,cx+W*.1,cy+Hh*.1),foot(cy))),'A')
        n=max(34,min(s.t*.55,74)); e=lambda x,y,k=1:rot(ell(x,y,118*k,88*k),18,x,y); fl=lambda x,y:core.shape(('M',(x-1,y)),('C',(x+20,y-120),(x+190,y-150),(x+130,y-360)),('C',(x+150,y-230),(x+60,y-220),(x-1,y-200)))
        q=J(e(120,75),rect(228-n,80,228,740)); put('♩',mid(q,cx) if s.box else inside(q,A*.8,760,cx,cy),'A'); q=J(q,fl(228-n*.5,740)); put('♪',mid(q,cx) if s.box else inside(q,A*.8,760,cx,cy),'A'); q=J(e(120,60),e(500,60),rect(228-n,70,228,740),rect(608-n,70,608,740),rect(228-n,740-min(130,n*2),608,740)); put('♬',mid(q,cx) if s.box else inside(q,A*.86,760,cx,cy),'A')
        # 남녀 기호
        kx=1 if s.box else .72
        if s.d: O=s.ring; b=bb(O); k=370/(b[3]-b[1]); q=slab(O,(b[1]+b[3])/2)[0]; R=thick(T(O,k),max(0,(n-(q[1]-q[0])*k)/2))
        else: O=g('°'); b=bb(O); R=T(O,370/(b[3]-b[1]))
        b=bb(R); R=T(R,kx,ky=1); q=J(mid(R,cx,cy+150),rect(cx-n/2,cy-430,cx+n/2,cy-20),rect(cx-130*kx,cy-300,cx+130*kx,cy-300+n)); put('♀',q,'A'); q=J(mid(R,cx-70*kx,cy-90),rot(rect(cx-10,cy-n/2+40,cx+390*(1 if s.box else .5),cy+n/2+40),45,cx,cy)); b=bb(q); q=J(q,rect(b[2]-230*kx,b[3]-n*.7,b[2]+4,b[3]+n*.3),rect(b[2]+4-n,b[3]-230*kx,b[2]+4,b[3]+n*.3)); put('♂',inside(q,A*.86,820,cx,cy),'A')
        v=lambda x,y,k,t:core.poly((x-250*k,y+10*k),(x-250*k+t*.7,y+10*k+t*.75),(x-70*k,y-170*k+t*.72),(x+250*k-t*.7,y+250*k),(x+250*k,y+250*k-t*.7),(x-70*k,y-170*k-t*.72)); q=v(cx,cy-20,1.25 if s.box else .72,n*1.0); put('✓',q,'A'); q=v(cx,cy-20,1.3 if s.box else .74,n*1.9); put('✔',q,'A'); x=g('X') if s.n in(3,7) else g('×'); put('✕',inside(x,A*.72,A*.72 if s.box else 420,cx,cy),'A'); put('☐',wide('□'),'A'); put('☑',J(cut(wide('□'),thick(v(cx+20,cy+20,1.2 if s.box else .7,n*1.3),16)),v(cx+20,cy+20,1.2 if s.box else .7,n*1.3)),'A')
        a=A*.44; bx=rect(cx-a,cy-280,cx+a,cy+280); q=cut(bx,rect(cx-a+n,cy-280+n,cx+a-n,cy+280-n)); f=lambda sg:core.poly((cx-a,cy+280),(cx-a,cy+280-n*1.2),(cx,cy-30-n*.4),(cx+a,cy+280-n*1.2),(cx+a,cy+280),(cx,cy-30+n*.9)); put('✉',J(q,f(1)),'A')
        for c,p in borrowed(s.t>120).items():
            b=bb(p); k=min(1,A*.92/(b[2]-b[0])); put(c,T(p,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k),'A')
        d=g("'") if s.has("'") else g('’'); p=g('"'); put('〃',mid(p,cx,cy),'A'); q=bb(g('=')); z=T(g('='),min(1.5,A*.84/(q[2]-q[0])),ky=1.3); put('〓',mid(z,cx,cy),'A'); put('ː',s.colon(),s.w(':'))
    def lineup(s):
        """채운 도형을 이 벌이 직접 그린 같은 무리의 도형에 맞춘다. 가운데 높이와 옆 여백이 같아야 ○◎●, □▣■, ♡♥를 이어 써도 고르다"""
        g,w,G=s.g,s.w,s.G; mid_=lambda c:(bb(g(c))[1]+bb(g(c))[3])/2
        def seat(c,y,a,b): p=G[c][0]; q=bb(p); G[c]=(T(p,1,a-q[0],y-(q[1]+q[3])/2),q[2]-q[0]+a+b)
        for r,cs in('○','◎◐◑⊙'),('□','▣▤▥▦▧▨▩'),('◇','◈▷▶◁◀'):
            b=bb(g(r)); m=max(20,b[0]),max(20,w(r)-b[2])
            for c in cs:
                if c in G and c not in s.L: seat(c,mid_(r),*m)
        for a,b in('▶','▷'),('◀','◁'):      # ▷를 직접 그린 벌에서는 ▶도 그 폭에 앉힌다
            if a in G and a not in s.L and b in s.L: q=bb(g(a)); e=(w(b)-q[2]+q[0])/2; seat(a,mid_(b),e,e)
        if s.n!=3:      # 3번의 ♥는 감은 줄 끝이 삐져나와 상자로 재면 어긋난다
            b=bb(g('♥')); m=max(20,b[0]),max(20,w('♥')-b[2]); d=mid_('♥')-mid_('♡')
            for c in '♡♤♠♧♣':
                if c in G and c not in s.L: seat(c,mid_(c)+d,*m)
        # ☑의 칸을 □의 가운데에 앉히고, ☐는 그 칸과 크기도 자리도 폭도 같게
        p=g('☑'); q=bb(p); W,H_=q[2]-q[0],q[3]-q[1]; a=bb(keep(p,rect(q[0]-9,q[1]-9,q[2]+9,q[1]+H_*.16))); e=bb(keep(p,rect(q[0]-9,q[1]-9,q[0]+W*.12,q[3]+9))); X0,Y0,BW,BH=q[0],q[1],a[2]-a[0],e[3]-e[1]
        if '☑' in G and '☑' not in s.L: d=mid_('□')-(Y0+BH/2); G['☑']=(T(p,1,0,d),w('☑')); Y0+=d
        if '☐' in G and '☐' not in s.L: p=g('□'); q=bb(p); kx,ky=BW/(q[2]-q[0]),BH/(q[3]-q[1]); p=T(p,kx,ky=ky); q=bb(p); G['☐']=(T(p,1,X0-q[0],Y0-q[1]),w('☑'))
    def bullets(s,o,q):
        """글머리표 ◦ ▪ ▫. •와 같은 높이에 앉히고, 테의 굵기는 ♡와 같은 값으로 둔다. 가운데를 가르는 6번은 틈도 함께 낸다"""
        p=s.g('•'); b=bb(p); y=(b[1]+b[3])/2; h=b[3]-b[1]; e=s.w('•')-(b[2]-b[0]); t=max(30,min(s.t*.42,62)) if s.n!=3 else s.t; z=max(h*1.06,t*2+110)
        def fit(p,h): c=bb(p); k=h/(c[3]-c[1]); return T(p,k,-(c[0]+c[2])/2*k,y-(c[1]+c[3])/2*k)
        if s.n==7: o,q=s.g('●'),s.g('■')      # 띠의 줄무늬는 이 크기에서 실금이 된다. 덩어리에서 내고 네 귀만 가른다
        slit=(lambda p:cut(p,rect(-13,-999,13,2999))) if s.n==6 else (lambda p:p)
        for c,p,h,r in(('◦',o,z,1),('▪',q,max(h*.86,150),s.n==3),('▫',q,z*.92,1)):
            p=fit(p,h); w=52 if c=='▪' else t; p=cut(p,fit(p,h-2*w)) if r else p; p=slit(p); p=cut(p,*[rot(rect(-999,y-6,999,y+6),d,0,y) for d in(45,-45)]) if s.n==7 and r else p; a=bb(p); s.put(c,T(p,1,e/2-a[0]),a[2]-a[0]+e)
    def double(s,one=False):
        """두 줄 화살표 ⇒ ⇔ (one이면 한 줄 ↔). 줄표 두 가닥이 머리 안쪽 변에서 끝난다. 6번은 속이 찬 제 화살촉, 7번은 제 접힌 촉, 나머지는 꺾쇠를 머리로 쓴다. 6, 7번은 이음매를 틈으로 띄운다"""
        g=s.g; a=g('→'); b=bb(a); W=b[2]-b[0]; W2=W*1.12; y=(b[1]+b[3])/2; H=b[3]-b[1]; tall=lambda c:bb(c)[3]-bb(c)[1]
        if s.n==6:
            hd=max(parts(a),key=tall); c=sorted(parts(g('↔')),key=lambda q:bb(q)[0]); lh,rh=c[0],c[-1]; k=bb(lh); d=k[0]; t=62; o=60
            def lines(x0,x1,l): return pile(*[rect(x0,y+u*o-t/2,x1,y+u*o+t/2,(min(t,l),0,0,0)) for u in(1,-1)])
            return pile(lines(b[0],bb(hd)[0]-H*.028,t),hd),pile(lh,rh,lines(k[2]+13,bb(rh)[0]-13,0))
        gap=11 if s.n==7 else 0
        if s.n==7: hd=pile(*[c for c in parts(a) if not(bb(c)[2]-bb(c)[0]>W*.6 and tall(c)<H*.4)])
        else: hd=g('>'); z=bb(hd); k=H/(z[3]-z[1])*(1.12 if s.n==8 else 1); hd=T(hd,min(k,W*.42/(z[2]-z[0])),ky=k)
        z=bb(hd); hd=T(hd,1,b[2]-z[2],y-(z[1]+z[3])/2); z=bb(hd); d=g('–'); e=bb(d); t=(e[3]-e[1])*(1 if one else {7:.72,8:.86}.get(s.n,.7)); o=0 if one else max(t*.5+26,H*.15)
        def bars(x0,x1):
            r=[]
            for u in((1,) if one else (1,-1)): q=T(d,(x1-x0)/(e[2]-e[0]),ky=t/(e[3]-e[1])); v=bb(q); r.append(T(q,1,x0-v[0],y+u*o-(v[1]+v[3])/2))
            return pile(*r)
        def fit(bs,h,side):
            # 줄표에서 머리와, 머리 바깥으로 나간 데를 잘라 낸다
            v=bb(h); c=[]; n=60
            for i in range(n+1):
                yy=v[1]+(v[3]-v[1])*(i+.5)/(n+1); q=slab(h,yy)
                if q: c.append((q[0][0]+4 if side>0 else q[-1][1]-4,yy))
            far=side*2999; r=cut(bs,orient(core.poly((far,v[1]-1),*c,(far,v[3]+1)))); return cut(r,thick(h,gap)) if gap else r
        put=pile if gap else J; hr=T(hd,1,b[0]+W2-z[2]); hl=fx(hr,2*b[0]+W2); two=put(fit(fit(bars(b[0]+4,b[0]+W2-4),hr,1),hl,-1),hr,hl)
        return two if one else (put(fit(bars(b[0],z[2]-4),hd,1),hd),two)
    def contour(s,p):
        """고리 적분. 고리를 줄기보다 넉넉히 키워 양옆의 흰 속이 메워지지 않게 한다"""
        b=bb(p); y=(b[1]+b[3])/2; q=slab(p,y); a,c=q[0][0],q[-1][1]; x=(a+c)/2; w=c-a; k=max(30,min(52,s.hb*.62)); R=w/2+max(30,w*.26)+k
        if s.n==8: r=cut(rect(x-R,y-R*1.35,x+R,y+R*1.35,(R,)*4),rect(x-R+k,y-R*1.35+k,x+R-k,y+R*1.35-k,(R-k,)*4))
        elif s.n==1: r=cut(rot(ell(x,y,R,R*1.08),-15,x,y),rot(ell(x,y,R-k*1.3,R*1.08-k*.7),-15,x,y))
        else: R+=(s.n==7)*8; n=15 if s.n==6 else 12; r=cut(ell(x,y,R,R),ell(x,y,R-k,R-k),rect(a-n,-999,c+n,2999)); return pile(p,r)
        return J(p,r)
    def colon(s): w=max(76,min(150,s.t*.95)); h=min(s.X*.36,w*.9); x=s.w(':')/2; return pile(core.poly((x-w/2,s.X*.94),(x+w/2,s.X*.94),(x,s.X*.94-h)),core.poly((x-w/2,s.X*.06),(x,s.X*.06+h),(x+w/2,s.X*.06)))
    # ── 동그라미와 괄호 속 글자
    def row(s,cs,w,h,ok):
        """소문자를 모두 같은 배율로 넣는다. 속에 맞지 않는 넓은 글자(m, w)만 옆으로 좁히고, 밑줄은 위나 아래로 나온 만큼 조금씩 옮긴다"""
        P={c:s.word(c,.74) for c in cs}; B={c:bb(p) for c,p in P.items()}; x=s.X*.74; wide='mw'
        def at(c,k,e=1):
            b=B[c]; m=(b[1]+b[3])/2; a=.9 if b[1]<-x*.12 else .6 if b[3]>x*1.12 else 0; return thick(T(P[c],k*e,s.cx-(b[0]+b[2])/2*k*e,s.cy-(x/2+(m-x/2)*a)*k,ky=k),s.d*.4*max(0,1-k))
        k=min(1,min(min(w/(b[2]-b[0]) if c not in wide else 9,h*(1.24 if c=='j' else 1)/(b[3]-b[1])) for c,b in B.items()))
        for _ in range(20):
            if all(ok(at(c,k)) for c in cs if c not in wide): break
            k*=.97
        o=[]
        for c in cs:
            e=1
            while c in wide and not ok(at(c,k,e)) and e>.7: e*=.97
            o.append((c,at(c,k,e)))
        return o
    def rings(s):
        A=s.A; cx,cy=s.cx,s.cy; ir=s.inner; W,Hh=ir[2]-ir[0],ir[3]-ir[1]; dk=solid(s.ring)
        def mini(t,w,h,x=cx,y=cy,k0=.74): p=s.word(t,k0,gap=max(14,s.SB*k0*.75)); b=bb(p); k=min(w/(b[2]-b[0]),h/(b[3]-b[1]),1); return thick(T(p,k,x-(b[0]+b[2])/2*k,y-(b[1]+b[3])/2*k),s.d*.4*(1-k))
        lp,rp=s.g('('),s.g(')'); b=bb(lp); k=min(1,A*.2/(b[2]-b[0])); lp=T(lp,k,ky=1); b=bb(lp); lp=T(lp,1,A*.03-b[0],cy-(b[1]+b[3])/2); rp=fx(lp,A); room=A-2*(bb(lp)[2]+A*.012); rh=560 if s.box else 640
        def within(q):
            """괄호에 닿지 않을 때까지 줄인다"""
            for _ in range(14):
                if clear(lp,q,A*.022)<=0 and clear(q,rp,A*.022)<=0: break
                q=T(q,.955,cx*.045,cy*.045)
            return q
        up='ABCDEFGHIJKLMNOPQRSTUVWXYZ'; h1=s.C*.58
        z=1-2*max(18,W*.06)/W; room0=T(cut(dk,s.ring),z,cx*(1-z),cy*(1-z))
        def num(t,k): p=s.word(t,.74,gap=max(14,s.SB*.74*.75)); b=bb(p); return thick(T(p,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k),s.d*.4*max(0,1-k))
        def size(ts,w_,h_):
            """고리에 닿지 않는 만큼 크게. 한 자리는 한 자리끼리, 두 자리는 두 자리끼리 같은 크기"""
            B=[bb(s.word(t,.74,gap=max(14,s.SB*.74*.75))) for t in ts]; k=min(min(w_/(b[2]-b[0]),h_/(b[3]-b[1])) for b in B)
            for _ in range(14):
                if all(area(cut(q,room0))<area(q)*.004 for q in(num(t,k) for t in ts)): break
                k*=.965
            return k
        def held(ts):
            """괄호 숫자도 자릿수마다 한 배율. 괄호에 닿지 않는 가장 큰 크기"""
            B=[bb(s.word(t,.74,gap=max(14,s.SB*.74*.75))) for t in ts]; k=min(1,min(min(room/(b[2]-b[0]),rh*.86/(b[3]-b[1])) for b in B))
            for _ in range(20):
                if all(clear(lp,q,A*.022)<=0 and clear(q,rp,A*.022)<=0 for q in(num(t,k) for t in ts)): break
                k*=.97
            return k
        k1=size('0123456789',W*.8,Hh*.66); k2=size(['10','12','14','16','18','20'],W*.9,Hh*.57); p1=held('123456789'); p2=held([str(i) for i in range(10,21)])
        neg=lambda q:plug(q,9) if s.n==7 else q      # 줄무늬 숫자를 희게 파면 뭉개지므로 덩어리로 판다
        q=num('0',k1); s.put('⓪',pile(s.ring,q),'A'); s.put('⓿',cut(dk,neg(q)),'A')
        for i in range(1,21):
            t=str(i); q=num(t,k1 if i<10 else k2); s.put(chr(0x245F+i),pile(s.ring,q),'A'); s.put(chr(0x2473+i),pile(lp,num(t,p1 if i<10 else p2),rp),'A')
            if i<11: s.put(chr(0x2775+i),cut(dk,neg(q)),'A')
        for i,c in enumerate(up): s.put(chr(0x24B6+i),pile(s.ring,mini(c,W*.72,Hh*.56)),'A')
        for (c,q),(_,z) in zip(s.row(up.lower(),W*.66,Hh*.63,lambda q:area(cut(q,room0))<area(q)*.004),s.row(up.lower(),room,rh*.86,lambda q:clear(lp,q,A*.022)<=0 and clear(q,rp,A*.022)<=0)): i=ord(c)-97; s.put(chr(0x24D0+i),pile(s.ring,q),'A'); s.put(chr(0x249C+i),pile(lp,z,rp),'A')
        for a,c in('©C','®R'): s.put(a,pile(s.ring,mini(c,W*.7,Hh*.55)),'A')
        JA='ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'; GA='가나다라마바사아자차카타파하'; f=s.H.__class__(); syl=lambda c:f.syl(*core.dc(c)); one=lambda p,w,h:(lambda b:(lambda k:thick(T(p,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k),s.d*(.8 if s.box else .25)))(min(w/(b[2]-b[0]),h/(b[3]-b[1]))))(bb(p))
        for i,(a,c) in enumerate(zip(JA,GA)):
            j=s.H.alone(a); q=syl(c); s.put(chr(0x3260+i),pile(s.ring,one(j,W*.6,Hh*.56)),'A'); s.put(chr(0x326E+i),pile(s.ring,one(q,W*.74,Hh*.66)),'A'); s.put(chr(0x3200+i),pile(lp,within(one(j,room*.9,rh*.8)),rp),'A'); s.put(chr(0x320E+i),pile(lp,within(one(q,room,rh)),rp),'A')
        s.put('㈜',pile(lp,within(one(syl('주'),room,rh)),rp),'A')
        s.put('㉾',pile(s.ring,one(syl('우'),W*.74,Hh*.66)),'A')      # 우편 표시. 완성형 부호 가운데 이것만 빠져 있었다
        # 한국산업표준 표시: 오른쪽은 팔 위가, 왼쪽은 팔 아래가 끊긴 고리(S)와 K
        X0,Y0,X1,Y1=s.outer; R=(X1-X0)/2; th=min(Y1-ir[3],X1-ir[2])*.92; gp=max(26,R*.13); fill=dk
        S_=cut(s.ring,rect(cx,cy+th/2,X1+60,cy+th/2+gp),rect(X0-60,cy-th/2-gp,cx,cy-th/2)); ln=R*(.52 if s.box else .56)
        S_=J(S_,keep(rect(cx+ln,cy-th/2,X1+60,cy+th/2),fill),keep(rect(X0-60,cy-th/2,cx-ln,cy+th/2),fill)); K=s.word('K',.74); b=bb(K); w_=2*ln-2*max(20,R*.05); k=min(w_/(b[2]-b[0]),R*(.92 if s.box else 1.7)/(b[3]-b[1])); ky=k if s.box else min(k*1.6,R*1.7/(b[3]-b[1])); K=thick(T(K,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*ky,ky=ky),s.d*.4*max(0,1-k)); s.put('㉿',pile(S_,K),'A')
    # ── 단위와 온각
    def units(s):
        A=s.A; q=slab(s.g('m'),s.X*.4); hole=min([v[0]-u[1] for u,v in zip(q,q[1:])] or [120]); d0=s.d; s.d=0      # hole: m의 속
        for a,t in UNIT.items():
            if not s.box: s.d=d0; s.put(a,s.word(t,.9,ky=.9,gap=max(20,s.SB*1.5)),None,s.SB*.6,s.SB*.6); continue
            # 소문자 키를 한 벌에서 맞춘다. 폭이 모자라면 가로로만 좁히고, 가늘어진 줄기는 다시 살찌운다
            w=[bb(s.g(c)) for c in t]; w=sum(b[2]-b[0] for b in w); R=A*.95; g=lambda k:max(20,s.SB*k*.75); k=.78
            for _ in range(30):
                if w*k+g(k)*(len(t)-1)<=R: break
                k*=.97
            y=min(.8,k*1.62); p=s.word(t,k,ky=y,gap=g(k)); e=min(max(0,(.7*min(1,y/.8)-k)*s.t/2),hole*k*.15,g(k)*.2); p=thick(p,e) if e>.5 and s.n!=7 else p; b=bb(p); p=T(p,min(1,R/(b[2]-b[0])),ky=1); s.put(a,mid(p,A/2),'A')      # 댕기체는 살찌우면 줄무늬가 막힌다
        s.d=d0
        for c in range(33,127):
            a=chr(c); 
            if a not in s.L: continue
            p=s.g(a); b=bb(p); k=min(1,A*.95/(b[2]-b[0])); s.put(chr(0xFEE0+c),mid(T(p,k,ky=1),A/2) if a not in ',.' else T(p,1,A*.1-b[0]),'A')
        for a,c in zip('￠￡￥￦￣','¢£¥₩‾'): p=s.g(c); b=bb(p); k=min(1,A*.95/(b[2]-b[0])); s.put(a,mid(T(p,k,ky=1),A/2),'A')
        for a,c in('｢「','｣」'): s.put(a,s.g(c),s.w(c))
    # ── 옛 낱자
    def old(s):
        H=s.H; A=s.A; W,Hh,X0,Y0=H.W,H.H,H.X0,H.Y0; cx,cy=X0+W/2,Y0+Hh/2; al=H.alone
        def cl(j,t):
            DBL[j]=t
            try: p=al(j); b=bb(p); assert b[2]-b[0]>W*.4; return p
            except Exception: a,c=al(t[0]),al(t[1]); return pile(sq(a,X0,X0+W*.47,Y0+Hh*.12,Y0+Hh*.88),sq(c,X0+W*.53,X0+W,Y0+Hh*.12,Y0+Hh*.88))
            finally: DBL.pop(j,None)
        def sq(p,x0,x1,y0,y1,most=1.0): b=bb(p); kx=min(most,(x1-x0)/(b[2]-b[0])); ky=min(most,(y1-y0)/(b[3]-b[1])); return thick(T(p,kx,(x0+x1)/2-(b[0]+b[2])/2*kx,(y0+y1)/2-(b[1]+b[3])/2*ky,ky=ky),s.d*.6)
        for j,t in OLD.items(): s.put(j,cl(j,t),'A')
        o,sa,eu=al('ㅇ'),al('ㅅ'),al('ㅡ'); b=bb(o); i_=al('ㅣ'); ib=bb(i_); bw=ib[2]-ib[0]; e=bb(eu); eh=e[3]-e[1]
        yes=J(sq(o,X0+W*.12,X0+W*.88,Y0+Hh*.06,Y0+Hh*.72),sq(i_,cx-bw/2,cx+bw/2,Y0+Hh*.62,Y0+Hh*.92)); hh=pile(sq(eu,X0+W*.1,X0+W*.9,Y0+Hh*.8,Y0+Hh*.8+eh),sq(o,X0+W*.12,X0+W*.88,Y0+Hh*.06,Y0+Hh*.8-max(24,getattr(H,'slit',24)))); q=bb(sa); tri=J(sa,sq(eu,q[0],q[2],q[1]-eh*.2,q[1]+eh*.8,1.5))
        s.put('ㆁ',yes,'A'); s.put('ㆆ',hh,'A'); s.put('ㅿ',tri,'A')      # 벌이 extra에 직접 그려 둔 것이 있으면 아래의 겹낱자도 그 그림으로 짠다
        yes,hh,tri=[s.g(c) if s.has(c) else p for c,p in(('ㆁ',yes),('ㆆ',hh),('ㅿ',tri))]; d=s.g('.'); y=bb(d); k=max(1,min(3,max(150,s.t*1.3)/max(y[2]-y[0],y[3]-y[1]))); dot=lambda x,yy,kk=1:mid(T(d,k*kk),x,yy); s.put('ㆍ',dot(cx,cy),'A'); s.put('ㆎ',pile(dot(X0+W*.3,cy),T(i_,1,X0+W*.8-(ib[0]+ib[2])/2)),'A')
        two=lambda p,q,m=.5:pile(sq(p,X0,X0+W*(m-.03),Y0+Hh*.1,Y0+Hh*.9),sq(q,X0+W*(m+.03),X0+W,Y0+Hh*.1,Y0+Hh*.9)); s.put('ㆂ',two(yes,sa),'A'); s.put('ㆃ',two(yes,tri),'A'); s.put('ㅨ',two(al('ㄴ'),tri),'A'); s.put('ㅬ',two(al('ㄹ'),tri),'A'); s.put('ㅭ',two(al('ㄹ'),hh),'A'); s.put('ㅰ',two(al('ㅁ'),tri),'A')
        g=max(20,getattr(H,'slit',24)); st=lambda a,c:pile(sq(a,X0+W*.1,X0+W*.9,Y0+Hh*.46+g/2,Y0+Hh*.98),sq(c,X0+W*.14,X0+W*.86,Y0+Hh*.02,Y0+Hh*.46-g/2)); 
        for j,a in('ㅱㅁ','ㅸㅂ','ㅹㅃ','ㆄㅍ'): s.put(j,st(al(a),o),'A')
        for j,a,c in(('ㅩ','ㄺ','ㅅ'),('ㅫ','ㄼ','ㅅ'),('ㅴ','ㅄ','ㄱ'),('ㅵ','ㅄ','ㄷ')): s.put(j,two(al(a),al(c),.64),'A')
        for j,a,c in(('ㆇ','ㅛ','ㅑ'),('ㆈ','ㅛ','ㅒ'),('ㆉ','ㅛ','ㅣ'),('ㆊ','ㅠ','ㅕ'),('ㆋ','ㅠ','ㅖ'),('ㆌ','ㅠ','ㅣ')):
            p,q=al(a),al(c); y=bb(q); kk=min(1,W*.4/(y[2]-y[0])) if c!='ㅣ' else 1; q=T(q,kk,ky=1); y=bb(q); q=T(q,1,X0+W-y[2]); r=X0+W-(y[2]-y[0])-max(24,g); z=bb(p); kx=min(1,(r-X0)/(z[2]-z[0])); ky=min(1,kx*1.7); p=thick(T(p,kx,ky=ky),max(0,s.t*(1-kx)*.16) if s.d or s.n in(4,) else 0); z=bb(p); s.put(j,pile(T(p,1,X0-z[0],cy-Hh*.1-(z[1]+z[3])/2),q),'A')
    # ── 선그림과 덩이: 글자와 글자, 줄과 줄이 틈 없이 이어진다
    def boxes(s):
        A=s.A; X0,X1,Y0,Y1=0,A,-240,940; cx=A/2; my=(Y0+Y1)/2; t1=max(34,min(s.t*.6,62))*(1 if s.box else .8); W_={0:0,1:t1,2:t1*2.1}; dd=t1*1.35; th=t1*.72
        def seg(u,d,l,r):
            m=max(u,d); n=max(l,r); hv=W_.get(m,0)/2 if m<3 else dd/2+th; hh=W_.get(n,0)/2 if n<3 else dd/2+th
            if 3 in(m,n):
                q=lambda e,f:[a for a,b in((rect(X0-f,my-e,cx+e,my+e),l),(rect(cx-e,my-e,X1+f,my+e),r),(rect(cx-e,my-e,cx+e,Y1+f),u),(rect(cx-e,Y0-f,cx+e,my+e),d)) if b]; return cut(J(*q(dd/2+th,0)),J(*q(dd/2,9)))
            v=lambda a:W_[a]/2; return J(*[a for a,b in((rect(X0,my-v(l),cx+hv,my+v(l)),l),(rect(cx-hv,my-v(r),X1,my+v(r)),r),(rect(cx-v(u),my-hh,cx+v(u),Y1),u),(rect(cx-v(d),Y0,cx+v(d),my+hh),d)) if b])
        P={'─':'0011','│':'1100','┌':'0101','┐':'0110','└':'1001','┘':'1010','├':'1101','┤':'1110','┬':'0111','┴':'1011','┼':'1111','━':'0022','┃':'2200','┏':'0202','┓':'0220','┗':'2002','┛':'2020','┣':'2202','┫':'2220','┳':'0222','┻':'2022','╋':'2222','═':'0033','║':'3300','╔':'0303','╗':'0330','╚':'3003','╝':'3030','╠':'3303','╣':'3330','╦':'0333','╩':'3033','╬':'3333',
           '┍':'0102','┎':'0201','┑':'0120','┒':'0210','┕':'1002','┖':'2001','┙':'1020','┚':'2010','┝':'1102','┞':'2101','┟':'1201','┠':'2201','┡':'2102','┢':'1202','┥':'1120','┦':'2110','┧':'1210','┨':'2210','┩':'2120','┪':'1220','┭':'0121','┮':'0112','┯':'0122','┰':'0211','┱':'0221','┲':'0212','┵':'1021','┶':'1012','┷':'1022','┸':'2011','┹':'2021','┺':'2012','┽':'1121','┾':'1112','┿':'1122','╀':'2111','╁':'1211','╂':'2211','╃':'2121','╄':'2112','╅':'1221','╆':'1212','╇':'2122','╈':'1222','╉':'2221','╊':'2212'}
        for c,q in P.items(): s.put(c,seg(*map(int,q)),'A')
        z=t1/2; r=min(190,A*.3)
        for c,(sx,sy) in zip('╭╮╯╰',((1,1),(-1,1),(-1,-1),(1,-1))):
            if s.n==2:      # 가윗밥체는 곧은 칼금으로 꺾는다
                q=z*.4142; p=orient(core.poly((cx-z,Y0-400),(cx-z,my-r+q),(cx+r-q,my+z),(X1+400,my+z),(X1+400,my-z),(cx+r+q,my-z),(cx+z,my-r-q),(cx+z,Y0-400)))
            else: p=cut(rect(cx-z,Y0-400,X1+400,my+z,(r,0,0,0)),rect(cx+z,Y0-400,X1+400,my-z,(r-2*z,0,0,0)))
            p=orient(p.transform(sx,0,0,sy,cx*(1-sx),my*(1-sy))); s.put(c,keep(p,rect(X0,Y0,X1,Y1)),'A')
        V=Y1-Y0
        for i in range(1,9): s.put(chr(0x2580+i),rect(X0,Y0,X1,Y0+V*i/8),'A')
        for i in range(1,8): s.put(chr(0x2590-i),rect(X0,Y0,A*i/8,Y1),'A')
        s.put('▀',rect(X0,my,X1,Y1),'A'); s.put('▐',rect(cx,Y0,X1,Y1),'A'); n=10 if s.box else 6; m=12; a,b=A/n,V/m; sq=lambda f:pile(*[rect(i*a,Y0+j*b,(i+1)*a,Y0+(j+1)*b) for i in range(n) for j in range(m) if f(i,j)]); s.put('░',sq(lambda i,j:i%2==0 and j%2==0),'A'); s.put('▒',sq(lambda i,j:(i+j)%2==0),'A'); s.put('▓',sq(lambda i,j:not(i%2 and j%2)),'A')
    def all(s,say=False):
        for c,p in getattr(s.m,'extra',lambda H:{})(s.H).items(): s.put(c,p,'A')
        from 그림 import pics
        for c,p in pics(s).items(): s.put(c,p,None if c=='ℓ' else 'A')      # 그 벌의 획으로 그린 그림 글자. extra에 있으면 그것이 먼저다
        for f in(s.accents,s.smalls,s.greek,s.math_,s.shapes,s.rings,s.units,s.old,s.boxes,s.lineup):
            try: f()
            except Exception as e:
                import traceback; print('  채움 멈춤',s.n,f.__name__,repr(e)[:160]); say and traceback.print_exc()
        for a,b in('\u2126','Ω'),('\u212b','Å'),('\u212a','K'): s.put(a,s.g(b),s.w(b))      # 같은 꼴인데 번호가 따로 있는 것
        return s.G
def borrowed(bold):
    """1차 글꼴에서 그린 그림 기호(전화, 손, 온천, 내림표)"""
    from fontTools.svgLib.path import parse_path
    f=os.path.join(HERE,'빌린부호.json'); D=json.load(open(f))['굵은' if bold else '가는'] if os.path.exists(f) else {}; o={}
    for c,d in D.items():
        p=Path(); parse_path(d,p.getPen(glyphSet=None)); o[c]=p
    return o
def fill(L,H,m,n,say=False): return Fill(L,H,m,n).all(say)
