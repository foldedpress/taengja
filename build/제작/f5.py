"""5 탱자명조. 긴 획은 가지이고 짧은 획은 가지에 돋은 가시다
규칙 1. 가시는 가지의 결을 따라 나와서(밑동이 가지와 접선으로 이어진다) 오목한 곡선 둘이 만나 끝난다
규칙 2. 가시 끝은 가지가 자라는 쪽으로 휜다. 가로 가지에서는 오른쪽, 세로 가지에서는 위쪽
규칙 3. 가시 길이는 셋. 잔가시(가로 가지의 맺음), 가운데 가시(ㅊㅎ의 꼭지), 큰 가시(곁줄기와 짧은 기둥)
규칙 4. 네모의 네 귀에는 가시가 바람개비로 돈다. 왼쪽 위는 왼쪽, 오른쪽 위는 위, 오른쪽 아래는 오른쪽, 왼쪽 아래는 아래
규칙 5. 기둥 앞에서 끝나는 가로 가지는 맺음 대신 바늘로 치켜든다"""
from core import *
from han import *
EN,KO,WT='Taengja','탱자명조',400
CAP,XH,SB,SP=700,470,66,264      # 대문자 높이, 소문자 높이, 곧은 옆의 여백, 낱말 사이
KERN={'pull':.7}
def dirn(a): return math.cos(math.radians(a)),math.sin(math.radians(a))
def cv(p,u,q,v,a=.55,b=.55):
    """p에서 u 쪽으로 떠나 v 쪽으로 가며 q에 닿는 곡선. a, b는 두 접선이 만나는 곳까지 손잡이를 뻗는 몫"""
    X=meet(p,u,q,v); return ('C',lerp(p,X,a),lerp(q,X,b),q)
def thorn(p,d,tip,ax,q,k=(.55,.36),e=.09,d1=None):
    """d 쪽으로 가는 변 위의 p에서 떠나 끝 tip을 돌아 변 위의 q로 돌아오는 가시. ax는 가시가 가리키는 쪽"""
    u=unit(ax); d1=d1 or d; a=unit(add(u,d,e)); b=unit(add((-u[0],-u[1]),d1,e)); return [cv(p,d,tip,a,k[0],k[1]),cv(tip,b,q,d1,k[1],k[0])]
def girth(O,I,ts=(.3,.45,.6,.75)):
    """두 곡선 사이에서 가장 굵은 데의 굵기. O: 바깥 옆, I: 안쪽 옆"""
    P=[at(O,i/12) for i in range(13)]; m=0
    for t in ts:
        x,y=at(I,t); d=1e9
        for a,b in zip(P,P[1:]):
            u,v=b[0]-a[0],b[1]-a[1]; k=max(0,min(1,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v+1e-9))); d=min(d,math.hypot(a[0]+u*k-x,a[1]+v*k-y))
        m=max(m,d)
    return m
def solve_(f,W,lo,hi,n=7):
    """f(k)가 W가 되는 k. f는 k와 함께 커진다"""
    if f(lo)>=W: return lo
    if f(hi)<=W: return hi
    for _ in range(n):
        m=(lo+hi)/2
        if f(m)<W: lo=m
        else: hi=m
    return (lo+hi)/2
def fore(c,k):
    a,b,d,e=c; p,q,r=lerp(a,b,k),lerp(b,d,k),lerp(d,e,k); u,v=lerp(p,q,k),lerp(q,r,k); return a,p,u,lerp(u,v,k)
class Thorn(Han):
    X0,Y0,W,H=32,-96,898,890; ADV=962
    tv,th=104,48; gr,grx=1.0,.8; slit=30; vh=9; share=False; tone=.62,.80,1.26; thin=.6; lace=True; fill=0
    TWIN=.98; SPUR=.76,.36,.08; FALL=8,.85; DUCK=.075,.16,.155,.19,.045; RING=98; TIP=36; PAIR=.62,.80,.18,.74,.46; WIDE=225,1.12,.33; REACH=20.4,20.2,17.5,15.6      # PAIR: ㅕㅑ의 두 가시. 밑동의 위쪽과 아래쪽(기둥 굵기의 몫), 끝이 벌어지는 몫, 휘는 정도. 하나일 때보다 가늘고 길어 둘로 읽힌다. WIDE: 두 가시 사이, 맨 아래 가시가 발끝에서 떨어질 몫. REACH: ㅕ, ㅑ, ㅔ, ㅖ의 가시 길이. RING: 동그라미 옆 굵기. 바늘 끝이 벌어지는 몫을 정하는 굵기. 몸통이 이보다 굵어도 끝은 그대로 날카롭다
    CAPS={'ㅎ':96,'ㅁ':100,'ㅂ':100,'ㅍ':98,'ㄷ':102,'ㄹ':100,'ㅌ':102}      # 닫힌 닿자의 세로획은 여기까지만
    UL,UT=.36,.15; rise=.62; GAP=.085; arm=.195
    vi=staticmethod(lambda j:4.6 if j=='ㅃ' else 4.5 if j=='ㄸ' else 3.3 if j in 'ㅆㅉ' else VI_(j))
    INTO={'ㄴ':15,'ㄷ':12,'ㅌ':5,'ㅅ':6,'ㅈ':5,'ㅊ':5}
    TOP='ㄱㄷㄹㅁㅈㅋㅌㅍ'          # 윗줄 오른쪽에 가시가 서서 가시 키만큼 더 올려 앉힐 닿자
    # ───── 층과 칸
    def margins(s,l,ty,th):
        j=last(l); hi=j in 'ㅊㅎ'; ap=j in s.TOP
        if ty=='R': return 1.5 if hi else 11 if ap else 15,{'ㄱ':23,'ㅋ':22,'ㅇ':31,'ㅎ':26,'ㅈ':25,'ㅊ':24,'ㄹ':25}.get(j,28)
        if ty=='RT': return -1.2 if hi else 2 if ap else 5,0
        if ty=='B': return .5 if hi else 8 if ap else 11,14
        if ty=='U': return -.8 if hi else 4 if ap else 7,0
        if ty=='BT': return -1.2 if hi else 1.5 if ap else 4.5,1.5
        if ty=='M': return -.5 if hi else 7 if ap else 10,s.OI if s.v_=='ㅚ' else 21      # ㅚ는 가로줄을 낮춰 ㅟ와 멀어진다
        if ty=='MU': return -1 if hi else 4 if ap else 7,1
        return -1.2 if hi else 1.5 if ap else 4,0
    WI,OI=(300,285,1.2),18.5      # ㅟ의 아래 가시 길이, ㅎ 아래에서의 길이, 밑동의 배율. ㅚ의 아래 여백(%). 최와 취, 외와 위가 작은 크기에서 갈리게
    WIT=.90,.195,.92      # 받침이 있을 때 ㅟ의 가시 길이(흰 공간의 몫, 글자 키의 몫), ㅚ의 받침 키
    v_=''
    def plan(s,l,v,t,f=1): s.v_=v; s.THCAP=f**(-.65 if f<1 else -.6)*(.94 if t else 1); return super().plan(l,v,t,f)
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        r=super()._stack(l,hv,t,ty,th,c,under,open_l)
        if hv and hv in 'ㅗㅛ' and last(l) in FLAT and l!='ㄲ': r['stub']*=1.15
        if hv and hv in 'ㅡㅜㅠ' and last(l) in 'ㅇㅎ': r['g']*=.70 if hv=='ㅡ' else .82      # 동그라미는 바닥이 둥글어 가로줄에 더 다가앉는다
        if ty=='U': r['stub']=max(.8*th,min(.98*c,s.UL*s.H))
        if ty=='MU' and not under: r['stub']=max(r['stub'],s.WI[last(l)=='ㅎ'])
        if under: r['stub']=max(r['stub'],min(1.25*c,.28*s.H)) if not t else max(r['stub'],min(.72*c,.15*s.H))
        if t and hv and hv in 'ㅜㅠ' and not under: r['stub']=max(r['stub'],min(.70*c,.158*s.H),2.5*th); r['g2']+=s.FALL[0]+(14 if first(t)=='ㅇ' else 0)      # 운과 은, 울과 을이 작은 크기에서 갈리게
        if ty=='MT' and s.v_=='ㅟ': r['stub']=max(r['stub'],min(s.WIT[0]*c,s.WIT[1]*s.H))
        if ty=='MT' and s.v_=='ㅚ': r['t']*=s.WIT[2]
        if under: r['stub']+=16      # ㅜ의 꼬리와 ㅓ의 가시 사이
        if t=='ㅋ': r['t']+=20
        if t and hv=='ㅛ' and l=='ㅍ': r['l']-=min(.18*c,.9*th); r['stub']+=s.slit*.9      # 푠: ㅍ을 눌러 ㅛ의 가시와 층을 나눈다
        if t and hv and hv in 'ㅜㅠ' and first(t) in 'ㅊㅎ': r['g2']+=s.slit*.8
        if hv and hv in 'ㅗㅛ' and l in 'ㅆㅉ': r['stub']=max(r['stub'],s.slit+min(s.SSO[0]*c,s.SSO[1]*s.H))
        if last(l) in 'ㅊㅎ': r['l']+=min(.16*c,30)
        if any(j in 'ㅊㅎ' for j in DBL.get(t,t)): r['t']+=min(.34*c,62)
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+(th if hv else 0); return r
    IN={'ㄱ':11.5,'ㅋ':12.5,'ㅅ':8.5,'ㅈ':9.5,'ㅊ':10,'ㅎ':12,'ㅍ':12,'ㄴ':15.5}
    def _cols(s,o,f):
        W,X0=s.W,s.X0; u=W/100; l,t,vv,hv,th,ty=o['l'],o['t'],o['vv'],o['hv'],o['th'],o['ty']; j=last(l); T=s.tv*max(f,.93); o['cap']=T; o['into']=0; P=s.tv*(.962 if t else 1)*min(1.03,max(.97,f**.3))      # P: 기둥. 나란히 서는 기둥은 글자마다 굵기가 같아야 한다
        tone=lambda j,k:s.RING*min(1,f**.4) if j=='ㅇ' else min(T*k,s.CAPS.get(last(j),1e9) if j!='ㅃ' else 68 if vv else 86)      # 닿자의 세로획. 동그라미는 짙기를 거의 따라가지 않고 획이 많은 글자에서만 조금 얇아진다
        if vv:
            two=vv in 'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'; inn=vv in 'ㅓㅕㅔㅖ'; win=s.window(o) if inn and not hv else None; n=2 if vv in 'ㅕㅖㅑㅒ' else 1
            for k in range(50):
                sc=1-k*.012; tv=P*max(sc,.94)*((.70 if hv else .74) if two else 1); end=u*(99 if right else 95.5 if two else 91)
                arm=u*((s.REACH[1] if n==2 else 19.5) if right else 0 if not inn else (s.REACH[3] if n==2 else s.NE[0] if l=='ㄴ' and not hv else s.REACH[2]) if two else s.REACH[0] if n==2 else 17.5)*(1-k*.004)*(.94 if l=='ㅃ' else 1); br=max(s.TWG[vv in 'ㅔㅖ']*sc,tv*.74) if two else 0
                s2=end-tv-(arm if right else 0); s1=s2-br-tv if two else s2
                g=max(s.slit*1.3,s.GAP*W*s.NEAR[j]*(.8 if two else 1)*sc); into=0
                if inn and not o['under']:
                    g=s.slit*(1.2 if j in 'ㅁㅂㅇ' else .8)
                    if win and win[1]-win[0]>=60*n+(s.slit if n==2 else 0): into=s.INTO.get(j,0)*u*(.8 if two or n==2 else 1)*((.38 if t else .8) if n==2 else 1)
                lim=s1-(arm if inn and not o['under'] else 0)-g+into*(1-s.ext); ext=into*s.ext
                left=LEFT[first(l)]*u*(.25 if l=='ㅃ' else .6 if two or l in DBL else 1)+(2*u if hv and l not in DBL else 0)+(2.8*u if l in 'ㅁㅂ' and vv in 'ㅐㅒ' and not hv else 0)
                w=lim-left; tc=min(tone(l,.92),w/(s.vi(l)+VHO(l)*s.grx*(.96 if two or l=='ㄸ' else 1.2)))
                if tc>=s.thin*P: break
            o.update(tv=tv,s1=X0+s1,s2=X0+s2,arm=arm+ext,two=two,xe=X0+end,into=into,win=win,cx0=X0+left,cx1=X0+lim,tc=tc,hx0=X0,hx1=X0+s1-s.slit*(s.FALL[1] if not o['under'] else .95))
        else:
            i=(5 if l in 'ㅆㅉ' else 10 if l=='ㄲ' else 8.5) if l in DBL else s.IN.get(j,17); w=W-2*i*u
            o.update(tv=T,cx0=X0+i*u,cx1=X0+W-i*u,tc=min(tone(l,.92),w/(s.vi(l)+VHO(l)*s.grx)),hx0=X0,hx1=X0+W,xe=X0+W-i*u)
        if t:
            a=(5 if t=='ㅆ' else 7.5) if t in DBL else {'ㅅ':12,'ㅈ':12,'ㅊ':12,'ㅎ':13,'ㅍ':14,'ㄴ':14,'ㄱ':14 if vv else 12.5,'ㅋ':14 if vv else 13}.get(t,16.5)
            if vv: x1=o['s2']+o['tv']+{'ㅅ':3.5,'ㅈ':3,'ㅊ':3,'ㄴ':3,'ㅆ':4,'ㅄ':4,'ㄳ':4}.get(t,.5)*u; x0=X0+a*u if vv in 'ㅏㅑ' else X0+(a+(3 if t not in DBL else 0))*u; x1=min(x1,X0+W)
            else: x0,x1=X0+a*u,X0+W-a*u
            o.update(fx0=x0,fx1=x1,tf=min(tone(t,.9),(x1-x0)/(s.vi(t)+VHO(t)*s.grx)))
    def draw(s,o):
        s.o_=o; s.k_=min(1,o['c']/300*.55+.45); s.yeo=bool(o['into']) and o['vv'] in 'ㅕㅖ'; s.yet=bool(o['vv']) and o['vv'] in 'ㅕㅖ' and not s.yeo; th=o['th']; l,t=o['l'],o['t']; C=(o['cx0'],o['c0'],o['cx1'],o['c1']); out=s.jamo(l,C,o['tc'],th,o['ty'])
        if o['vv']: Y=s.Y0+s.H-7; s.tipx=max([x for p in out for c in p.contours for x,y in flatten(c) if Y-72<y],default=-1e9)      # 기둥 머리와 같은 높이에 선 어깨 가시의 오른쪽 끝
        if o['hv']: out+=s.beam(o,C)
        if o['vv']: out+=s.stem(o,C)
        if t: out+=s.jamo(t,(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],th,'T')
        return s.union(out)
    def union(s,ps):
        """겹친 획을 하나로. 불 연산은 만 번에 한 번쯤 안쪽 선을 남기므로(뾠의 ㅅ), 한 번 더 풀어 넓이가 그대로인지 보고 아니면 조각을 조금 비켜 다시 한다"""
        for d in(0,.06,-.09,.15,-.23):
            r=super().union([p.transform(1,0,0,1,d*(k%2),-d*(k%2)) for k,p in enumerate(ps)] if d else ps); q=Path(r); q.simplify(fix_winding=True)
            if len(list(q.contours))==len(list(r.contours)) and abs(sum(c.area for c in q.contours)-sum(c.area for c in r.contours))<30: break
        return r
    def alone(s,j,f=1):
        s.k_=1; s.yeo=s.yet=False; s.tipx=-1e9; s.solo=True; s.o_={'hv':'','t':''}
        try: return super().alone(j,f)
        finally: s.solo=False
    k_=1; tipx=-1e9; solo=yeo=yet=False      # yeo: 앞닿자 속으로 ㅕㅖ의 가시 둘이 들어온다. yet: 들어오지는 않고 바로 옆에 선다(려 텨)
    def z1(s,room=1e9): return max(26,min(64*s.k_,room))       # 잔가시
    KOH=.86,1.2      # 받침 없는 ㅋ 아래의 ㅗㅛ(ㅘㅙㅚ도): 가시가 올라가는 몫(다른 글자는 rise), 홀로 선 코의 밑동 배율. 코와 크가 작은 크기에서 갈리게
    NE=20.5,35      # 네의 가시: 길이와 올리는 몫. 내의 치켜든 바늘과 높이가 갈리게
    CROWN=.42,215,2.5,.6,32,.07; RUNG=.55; TWG=76,64; HET=.9,1.15,.16,.72,.46; POST=.55,.36,.09; DROP=.51,.32,.09; HOOK=.16,.05,.55,.60; SSO=.6,.16; KBAR=.52,.0,1.14
    def z2(s,h,th,k=None,mx=None,n=None): k,mx,n=k or s.CROWN[0]-s.CROWN[5]*min(1,max(0,(500-h)/120)),mx or s.CROWN[1],n or s.CROWN[2]; return min(h*.44,max(n*th,min(mx,h*k)))      # 가운데 가시: ㅊㅎ의 꼭지. 아무리 납작해도 가로획의 두 배 반은 솟는다. ㅎ은 헷갈릴 짝이 없으니 조금 낮춰 동그라미에 키를 준다
    def zh(s,h,th): return s.z2(h,th,.28,170,2.2)
    def gape(s,h): return min(50,32+(h-400)*.09) if h>=400 else max(14,h*.08)      # ㅎ의 가로 가지와 동그라미 사이
    def peak(s,c,y,Y,tv,th):
        """꼭지 가시: 가지에서 오목하게 솟아 가는 몸으로 서다가 끝에서 바늘이 된다. 두 옆이 끝까지 오목하고, 낮은 가시는 그만큼 가늘고 덜 기운다"""
        h=Y-y; a=min(tv*s.CROWN[3],h*.50); q=min(s.CROWN[4],a*.6,h*.155); m=y+min(a*.95,h*.38); g=Y-m; X=c+min(10,h*.07); L,R=(c-q,m),(c+q,m); u,v=(unit(((X-p[0])*1.14,g)) for p in(L,R))
        return ((c-a,y),[cv((c-a,y),(1,0),L,u,.60,.52),('C',add(L,u,g*.36),(X-(X-L[0])*.24,Y-g*.36),(X,Y)),('C',(X+(R[0]-X)*.24,Y-g*.36),add(R,v,g*.36),R),cv(R,(-v[0],-v[1]),(c+a,y),(1,0),.52,.60)])
    # ───── 가지
    def pin(s,x0,T,th,q,xb=1e9):
        """왼쪽에서 바늘로 들어오는 들머리. 끝점과 윗변 곡선, 그리고 아랫변에서 끝점으로 돌아오는 두 토막. xb: 아랫변이 곧을 수 있는 오른쪽 끝"""
        t=min(th,s.TIP); P=(x0,T-th*.22); e=min(q*1.9,xb-x0); return P,('C',(x0+q*.35,P[1]+t*.12),(x0+q*.8,T),(x0+q*1.5,T)),[('L',(x0+e,T-th)),('C',(x0+e*.58,T-th),(x0+e*.21,P[1]-t*.46),P)]
    def hz(s,x0,x1,y,h=None,th=None,up=(),dn=(),q=1,end='맺음',xa=None):
        """가로 가지. 왼쪽은 바늘로 들어오고 오른쪽 끝에 잔가시가 선다. up, dn: 위아래로 돋은 가시의 곡선들. y는 가운데"""
        th=th or s.th; t=th/2; w=x1-x0; h=min(s.z1() if h is None else h,w*.3); T,B=y+t,y-t; q=min(70,w*.2)*q; t0=min(th,s.TIP)/2
        P,c0,back=s.pin(x0,T,th,q); o=[('M',P),c0]
        for b in up: o+=[('L',b[0])]+b[1]
        if end=='맺음':
            A=(x1-h*.40,T+h); xa=x1-h*2.1 if xa is None else xa; R=(x1,B+t0*.35)
            o+=[('L',(xa,T)),cv((xa,T),(1,0),A,unit((.32,1)),.62,.42),('C',(A[0]+h*.03,T+h*.42),(x1-h*.2,R[1]+t0*1.15),R),('C',(x1-h*.3,B+t*.02),(x1-h*.7,B),(x1-h*1.3,B))]
        else:      # 기둥 앞에서 바늘로 치켜든다
            L=min(w*.5,h*3.2); E=(x1,T+h); o+=[('L',(x1-L,T)),('C',(x1-L*.55,T),(x1-L*.2,T+h*.38),E),('C',(x1-L*.24,T+h*.12),(x1-L*.6,B),(x1-L*1.12,B))]
        for b in dn: o+=[('L',b[0])]+b[1]
        return shape(*o,*back)
    HEAD=.10,.0,.16      # 부리 끝을 내리는 몫, 오른쪽 귀를 내리는 몫, 단면이 파이는 몫
    def head(s,x0,x1,y1,b):
        """부리 끝에서 오른쪽 귀까지, 오목하게 벤 단면"""
        w=x1-x0; p,c,d=s.HEAD; P=(x0-b,y1-b*p); C=(x1,y1-w*c); return P,C,('C',(x0-b*.42,P[1]-b*.13),(x0+w*.42,y1-w*(c+d*1.12)),C)      # 부리 끝에서 윗변은 13도, 아랫변은 27도로 벌어진다. 더 붙으면 두 변이 엇갈린다
    def under(s,x0,y1,b,kb):
        """기둥의 왼쪽 옆에서 부리 끝으로 돌아 올라가는 곡선"""
        P=(x0-b,y1-b*s.HEAD[0]); return ('C',(x0,y1-kb*.50),(x0-b*.31,P[1]-b*.35),P)
    def vt(s,x0,x1,y0,y1,b,R=(),L=(),er=3.3,el=1.9):
        """세로 가지. 머리에 왼쪽으로 돋은 부리, 발끝은 바늘. R, L: 오른쪽(위에서 아래로), 왼쪽(아래에서 위로)에 돋은 가시"""
        w=x1-x0; h=y1-y0; er=min(w*er,h*.6); el=min(w*el,h*.42); F=(x0+w*min(.36,el/w*.3),y0); kb=min(b*1.5,h*.32); P,C,c=s.head(x0,x1,y1,b)
        o=[('M',P),c]
        for r in R: o+=[('L',r[0])]+r[1]
        if len(R)==2 and R[1][1][1][-1][1]-y0<w*1.45: E=R[1][1][0][-1]; o[-1]=cv(E,unit((-1,-s.HOOK[0])),F,unit((-s.HOOK[1],-1)),*s.HOOK[2:])      # ㅑ의 아래 가시가 발끝과 가까우면 한 곡선으로 발끝까지 훑어 내린다
        else: o+=[('L',(x1,y0+er)),('C',(x1,y0+er*.56),(F[0]+w*.20,y0+er*.22),F)]
        low=L and L[0][0][1]-y0<w*1.45; E=L[0][1][0][-1] if low else 0
        if low: o+=[cv(F,unit((-.10,1)),E,unit((-1,.10)),.74,.46),L[0][1][1]]; L=L[1:]
        else: o+=[('C',(F[0]-w*.09,y0+el*.28),(x0,y0+el*.6),(x0,y0+el))]
        for r in L: o+=[('L',r[0])]+r[1]
        o+=[('L',(x0,y1-kb)),s.under(x0,y1,b,kb)]; return shape(*o)
    # ───── 홀자
    def post_(s,x,y,Y,w,to=0):
        """가로 가지의 윗변(Y>y)이나 아랫변에서 돋은 큰 가시. to: 위 글자에 박히는 끝의 너비(0이면 바늘)"""
        d=1 if Y>y else -1; h=abs(Y-y); lean=min(12,h*.07) if not to else 0; a=b=min(w*.62,h*.85)
        if d>0:
            if to: return ((x-a,y),[('C',(x-a*.5,y),(x-to/2-a*.06,y+h*.42),(x-to/2,Y)),('L',(x+to/2,Y)),('C',(x+to/2+b*.06,y+h*.42),(x+b*.5,y),(x+b,y))])
            return ((x-a,y),thorn((x-a,y),(1,0),(x+lean,Y),(lean*1.5,h),(x+b,y),s.POST[:2],s.POST[2]))
        low=h<=150 or s.v_=='ㅟ' and bool(s.o_['t'])
        if low: a=b=min(w*.62,h*s.SPUR[0])      # 받침 위의 짧은 가시는 덜 파서 가운데까지 살을 남긴다
        return ((x+b,y),thorn((x+b,y),(-1,0),(x+lean,Y),(lean*1.5,-h),(x-a,y),*((s.SPUR[1:],) if low else (s.DROP[:2],s.DROP[2]))))
    def sink(s,C,x,e,j):
        """동그라미 밑으로 들어가는 기둥이 바깥선을 지나 들어갈 깊이"""
        w,h=s.osize(C if j=='ㅇ' else (C[0]+(C[2]-C[0])*.07,C[1],C[2]-(C[2]-C[0])*.07,C[3]-s.zh(C[3]-C[1],s.th)-s.th-s.gape(C[3]-C[1])),'B',j=='ㅎ'); d=min(.96,(abs(x-(C[0]+C[2])/2)+e)/(w/2)); return h/2*(1-math.sqrt(1-d*d))
    def osize(s,b,pos,hh=0): h=b[3]-b[1]; return min(b[2]-b[0],h*(1.05 if pos in('R','RT','A') else (1.52 if h<240 else max(1.38,1.52-(h-240)*.0035)) if hh else 1.38 if pos[:1]=='T' else max(1.2,min(1.38,1.38-(h-310)*.0014)))),h      # hh: ㅎ의 동그라미. 납작할 때 조금 더 넓게 앉아 속을 지킨다
    def sole(s,b,tv): return min((b[3]-b[1])*.12,46)      # ㅁㅂ의 바닥 가지가 발끝보다 올라앉은 높이
    def reach(s,o,C,x,tv):
        """받침 없는 ㅋ 아래에서는 가시를 가운데 가지 바로 밑까지 올린다"""
        if o['l']!='ㅋ' or o['t']: return super().reach(o,C,x,tv)
        r,s.rise=s.rise,s.KOH[0]
        try: return super().reach(o,C,x,tv)
        finally: s.rise=r
    def beam(s,o,C):
        l,t,hv,vv,th=o['l'],o['t'],o['hv'],o['vv'],o['th']; x0,x1=o['hx0'],o['hx1']; y=(o['b0']+o['b1'])/2; T,B=o['b1'],o['b0']; w=x1-x0; j=last(l); G=j in 'ㄱㅋ' and l not in DBL
        room=(o['c0']-o['b1'])*.95+th if hv not in 'ㅗㅛ' or vv else 1e9; h=min(78*s.k_,max(30,room)); end='맺음'
        if vv: end='치켜'; h=min(44,max(20,room*.8))
        up,dn=[],[]
        if hv!='ㅡ':
            mid=(C[0]+C[2])/2 if vv else (x0+x1)/2; one=hv in 'ㅗㅜ'; bw=o['cap']*(1.5*(s.WI[2] if hv=='ㅜ' and vv=='ㅣ' else s.KOH[1] if l=='ㅋ' and hv=='ㅗ' and not t and not vv else 1) if one else 1.08 if hv=='ㅛ' and j in FLAT else 1.2)
            if one: xs=[mid]
            else: e=(.122 if j in 'ㅇㅎ' else .118 if j in 'ㅁㅂ' else .138) if hv=='ㅛ' else .16; xs=[x0+w*(.498-e),x0+w*(.498+e)]
            if hv in 'ㅗㅛ' and G: e=C[2]-o['tc']*1.35-C[0]; xs=[C[0]+e*.5] if one else [C[0]+e*.17,C[0]+e*.62]
            if l=='ㄲ' and hv=='ㅗ': xs=[C[0]+(C[2]-C[0])*.585]
            if l=='ㄲ' and hv=='ㅛ': xs=[C[0]+(C[2]-C[0])*.355,C[0]+(C[2]-C[0])*.625]
            low=j=='ㅍ' and hv=='ㅛ' and t      # 푠: 가시가 ㅍ의 바닥에 박히지 않고 그 밑에 선다
            if o['under']: xs=[x0+(o['s1']-o['arm']-s.slit-x0)*.52]
            if o['under'] and t and first(t) in 'ㄴㅂ': xs=[max(xs[0],o['fx0']+o['tf']*1.62)]      # 받침의 머리를 비켜 선다
            each=hv=='ㅛ' and l in 'ㄸㅃ'
            if each: m,n=s.split(l,C,o['tc'],o['ty']); xs=[(C[0]+m)/2+o['tc']*.12,(n+C[2])/2+o['tc']*.12]
            for x in xs:
                if hv in 'ㅗㅛ':
                    flat=j in FLAT and (l not in DBL or each) and not s.solo and not low; Y=s.reach(o,C,x-20,40)
                    if l=='ㅋ' and one and t: Y=C[3]-(C[3]-C[1])*s.KBAR[0]; flat=True      # 콘: ㅋ의 가운데 가지까지 올려 박아 큰과 갈리게 한다
                    elif low: Y=C[1]-s.slit*.55
                    elif l=='ㄲ' and hv=='ㅛ': Y=T+min(150,(C[3]-T)*.34)
                    elif flat: Y=C[1]+(s.sole(C,o['tc']) if j in 'ㅁㅂ' else s.sink(C,x,th*.8,j) if j in 'ㅇㅎ' else 0)+th*(.18 if t and hv=='ㅛ' and j=='ㅎ' else .45)
                    elif l=='ㄲ' and one: Y=C[1]+(C[3]-C[1])*.42
                    elif l in 'ㅆㅉ': Y=C[1]-s.slit*.55
                    elif j in 'ㅅㅈㅊ': hh=C[3]-C[1]-(s.z2(C[3]-C[1],th) if j=='ㅊ' else 0); Y=C[1]+((C[3]-C[1])*.2 if one else max(-s.slit*.8,hh*(.26 if j=='ㅅ' else .24)-s.slit*1.15))
                    up.append(s.post_(x,T,Y if flat else max(Y,T+44),bw,th*1.6 if flat else 0))
                else: Y=(o['f1']+s.slit*(1.5 if first(t) in 'ㅊㅎ' else 1 if o['under'] and first(t) in 'ㅅㅆㅂㄴ' else s.FALL[1]) if t else o['u0']); dn.append(s.post_(x,B,min(Y,B-46),bw))
        return [s.hz(x0,x1,y,h,th,up,dn[::-1],1,end)]
    def window(s,o):
        """곁줄기가 파고들 자리. ㄴㄷㅌ은 치켜든 꼬리 위로, ㅅㅈㅊ은 다리 위로"""
        j=last(o['l']); th=o['th']; y0,y1=o['c0'],o['c1']; h=y1-y0; sl=s.slit; K=min(h*(.36 if o['vv'] not in 'ㅕㅖ' else .19),170)
        if j=='ㄴ': return y0+K+sl*1.6,y1
        if j=='ㄷ': return y0+K+sl*1.6,y1-min(64,h*.24)-th-sl*1.1
        if j=='ㅅ': return y0+h*.3,y1
        if j=='ㅌ': return None
        if j in 'ㅈㅊ': return y0+h*.26,y1-h*(.1 if j=='ㅈ' else .25)-th-sl
        return super().window(o)
    def armpos(s,o,C,y0,y1):
        """받침 위의 기둥은 발끝이 바늘이라 눈에 보이는 가운데가 더 높다"""
        q=super().armpos(o,C,y0,y1)
        if o['under']: q=[a-14 for a in q]
        if o['t'] and not o['under'] and o['vv'] in 'ㅏㅑㅐㅒ': q=[a+(y1-y0)*.05 for a in q]
        if o['t'] and o['vv']=='ㅒ': h=y1-y0; e=y0+h*.37-min(q); d=max(0,max(q)+max(0,e)-(y0+h*.66)); q=[max(q)+max(0,e)-d,min(q)+max(0,e)]
        if len(q)==2:      # 가시 둘: 되도록 벌린다. 위는 부리 밑까지, 아래는 발끝이 가늘어지기 앞까지, 앞닿자 속으로 들 때는 그 틈 안에서
            m=(q[0]+q[1])/2; d=max(abs(q[0]-q[1]),s.WIDE[0],0 if o['t'] else (y1-y0)*s.WIDE[2])/2; hi,lo=y1-102-s.tv*s.PAIR[0]-6,y0+s.tv*s.WIDE[1]
            if o['into'] and o.get('win'): a,b=o['win']; hi,lo=min(hi,b-12),max(lo,a+12)
            d=min(d,max(0,hi-lo)/2); m=min(max(m,lo+d),hi-d); return [m+d,m-d]
        if o['vv']=='ㅔ' and o['l']=='ㄴ' and not o['hv']: q=[a+s.NE[1] for a in q]
        e=max(q)-(y1-s.tv*1.95)      # 부리 밑 곡선에 가시 밑동이 겹치지 않게
        return [a-e for a in q] if e>0 and not o['under'] else q
    def stem(s,o,C):
        vv,tv,th=o['vv'],o['tv'],o['th']; t=o['t']; s1,s2,arm=o['s1'],o['s2'],o['arm']; sl=s.slit; y0=s.Y0; y1=s.Y0+s.H-7
        if t:
            y0=o['f1']+sl*.6
            if t=='ㄴ' and o['fx1']>=s2: y0=o['f0']+th+sl+(o['f1']-o['f0']-th)*.4
        two=o['two']; ins=s.H*.028 if two and not t else 0; b=min(68,max(32,s1-s.tipx-20)); q=[] if vv=='ㅣ' else s.armpos(o,C,y0,y1); n=len(q); gap=abs(q[0]-q[1]) if n==2 else 1e9
        lo=min(q)-y0 if q else 1e9; p=min(tv*.8,gap*.42); r=min(tv*1.05,gap*.5,lo*.72); K,e=(.68,.4),.09      # 가시 밑동: 위쪽과 아래쪽
        if n==2: P=s.PAIR; T=s.tv; p,r=min(T*P[0],gap*.36),min(T*P[1],gap*.42,lo*.62); K,e=(P[3],P[4]),P[2]
        elif vv=='ㅔ': P=s.HET; p,r,K,e=tv*P[0],min(tv*P[1],lo*.72),(P[3],P[4]),P[2]
        def rt(x,y): return ((x,y+p),thorn((x,y+p),(0,-1),(o['xe'],y+arm*.05),(1,.1),(x,y-r),K,e))
        def lf(x,y): return ((x,y-r),thorn((x,y-r),(0,1),(x-arm,y+arm*.05),(-1,.1),(x,y+p),K,e))
        if not two:
            R=[rt(s2+tv,y) for y in q] if vv in 'ㅏㅑ' else []; L=[lf(s2,y) for y in q[::-1]] if vv in 'ㅓㅕ' else []; el=min(1.9,(lo-r)/tv*.96) if L else 1.9
            er=min(3.3,(min(q)-r-y0)/tv*.96) if R else 3.3; return [s.vt(s2,s2+tv,y0,y1,b,R,L,er,el)]
        g=s2-s1-tv; L=[lf(s1,y) for y in q[::-1]] if vv in 'ㅔㅖ' else []; fr=(lo-th*.42-16)/tv if vv in 'ㅐㅒ' else 9; fl=fr-ins/tv      # 가로 가지 밑에서야 발끝이 가늘어진다
        out=[s.vt(s2,s2+tv,y0,y1,min(68,g*.60),(),(),3.3,min(1.9,fr)),s.vt(s1,s1+tv,y0+ins,y1-ins*.5,min(b,tv*.7),(),L,min(3.3,fl),min(1.9,(lo-r-ins)/tv*.96) if L else 1.9)]
        return out+[s.rung(s1+tv,y,s2,th) for y in q] if vv in 'ㅐㅒ' else out
    def rung(s,x0,y,x1,ha):
        t=ha*s.RUNG; f=t+11; c=(x0+x1)/2; return shape(('M',(x0-6,y+f+4)),('C',(x0+4,y+t+2),(c-10,y+t),(c,y+t)),('C',(c+10,y+t),(x1-4,y+t+2),(x1+6,y+f+4)),('L',(x1+6,y-f-4)),('C',(x1-4,y-t-2),(c+10,y-t),(c,y-t)),('C',(c-10,y-t),(x0+4,y-t-2),(x0-6,y-f-4)))
    # ───── 닿자
    def T_(s,b,tv): return min(tv,(b[3]-b[1])*.42,(b[2]-b[0])*.32)
    def bk0(s,tv,h): return min(tv*.62,h*.2,56)
    RS=('R','RT','M','MT','MU')      # 옆에 기둥이 서는 자리
    def jg(s,b,tv,th,pos,fl=None):
        """왼쪽에서 바늘로 들어와 어깨에 가시를 세우고 발톱처럼 내려간다"""
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,h*.42,w*(.40 if pos[-1:]=='2' else .32)); k=min(s.z1(),h*.24) if fl is None else fl; T=y1-k; B=T-th; X=x1-k*.2; q=min(70,w*.2)
        dx={'R':.9,'RT':.8,'M':.36,'MU':.36,'MT':.3,'R2':.72,'RT2':.6}.get(pos,.2 if pos[:1]!='T' else .1)*(w-tv); H=B-y0; dx=min(dx,H*1.15)
        F=(X-tv*.8-dx,y0); A=(x1,y1); bt=math.degrees(math.atan2(H,X-tv*.5-F[0])); ao,ai=bt*.66,bt*.96
        O=cv(A,unit((-.10,-1)),F,dirn(180+ao),.60,.5); r=min(H*.34,w*.16)*(0 if pos[:1]=='R' else 1); aim=tv*(s.TWIN if pos in('R2','RT2') else .80 if pos[:1]=='R' else .88)
        def inn(z):      # z: 어깨에서 다리가 갈라지는 너비. 비스듬히 누울수록 넓어야 같은 굵기로 보인다
            Q=(X-tv*z,B); ch=math.degrees(math.atan2(H,Q[0]-F[0])); a=max(min(ai,ch-6),ao+13) if r else ai; aq=ch+(ch-a)*1.25 if r else 90; return cv(F,dirn(a),Q,dirn(aq),.5,.5) if ch-a>2 else ('C',lerp(F,Q,.33),lerp(F,Q,.67),Q)
        G=(A,)+O[1:]; z=solve_(lambda z:girth(G,(F,)+inn(z)[1:]),aim,.9,1.55); I=inn(z); Q=I[-1]; s._leg=(A,)+O[1:],(F,)+I[1:]; J=fore((F,)+I[1:],1-min(.6,r*1.5/clen((F,)+I[1:]))) if r else 0; I=('C',)+J[1:] if r else I
        def leg(y,z=0):
            c=s._leg[z]; lo,hi=0,1
            for _ in range(22):
                m=(lo+hi)/2; a=at(c,m)[1]
                if (a>y)==(z==0): lo=m
                else: hi=m
            return at(c,lo)[0]
        s.legx=leg; s.leg=lambda y:(leg(y,0)+leg(y,1))/2
        xa=X-tv*.62-k*1.25; P,c0,back=s.pin(x0,T,th,q,Q[0]-r*1.35-6)
        return [shape(('M',P),c0,('L',(xa,T)),cv((xa,T),(1,0),A,unit((.4,1)),.62,.42),O,I,*([cv(J[3],unit(sub(J[3],J[2])),(Q[0]-r*1.35,B),(-1,0),.66,.62)] if r else []),*back)]
    def jk(s,b,tv,th,pos):
        g=s.jg(b,tv,th,pos); x0,y0,x1,y1=b; w=x1-x0; m=y1-(y1-y0)*s.KBAR[0]; e=s.leg(m); return g+[s.hz(x0+w*s.KBAR[1],e,m,0,th*s.KBAR[2],(),(),1,'민')]
    def claw(s,x,x1,y0,tv,th,k,h,up,X):
        """ㄴㄷㄹㅌ의 바닥: 기둥 발치에서 돌아 나가 오른쪽 끝을 바늘로 치켜든다. 안쪽 모서리에서 시작해 바깥 왼쪽 옆까지"""
        r=min(tv*.62,h*.24); y=y0+th; R=min(h*.4,tv*1.25)
        if up:      # 옆에 기둥: 길게 비스듬히 오르는 큰 가시. ㅕㅖ 앞에서는 아래 가시 밑으로 비켜 든다
            x1-=(x1-x)*s.DUCK[0]+max(0,400-h)*s.DUCK[1] if s.yeo else (x1-x)*s.DUCK[4]*s.yet; E=(x1,y0+k); w=x1-x; return [('L',(x+tv,y+r)),('C',(x+tv,y+r*.4),(x+tv+r*.45,y+1),(x+tv+r*1.25,y+3)),cv((x+tv+r*1.25,y+3),unit((1,.05)),E,dirn(math.degrees(math.atan2(E[1]-y,E[0]-x-tv))*1.0+22),.62,.42),('C',(x1-w*.1,y0+k*.46),(x+w*.66,y0),(x+tv*1.25,y0)),('C',(x+tv*.55,y0),(X,y0+R*.35),(X,y0+R))]
        room=x1-x-tv; r=min(r,room*.3); q=k*min(1,(room-r*1.15)/(k*2.3)*.97)
        return [('L',(x+tv,y+r)),cv((x+tv,y+r),(0,-1),(x+tv+r*1.15,y),(1,0),.6,.6),('L',(x1-q*2.3,y)),('C',(x1-q*1.3,y),(x1-q*.36,y+(k-th)*.42),(x1,y0+k)),('C',(x1-q*.12,y0+k*.42),(x1-q*.7,y0),(x1-q*1.6,y0)),('L',(x+tv*1.05,y0)),('C',(x+tv*.42,y0),(X,y0+R*.36),(X,y0+R))]
    def curl(s,b,pos): h=b[3]-b[1]; return (min(h*(s.DUCK[2] if s.yeo else s.DUCK[3] if s.yet else .36),(b[2]-b[0])*.3),1) if pos.rstrip('2') in s.RS else (min(s.z1()*1.35,h*.5),0)
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; tv=s.T_(b,tv); b_=s.bk0(tv,h); x=x0+b_*.7; k,up=s.curl(b,pos); P,C,hd=s.head(x,x+tv,y1,b_); kb=min(b_*1.5,h*.32)
        return [shape(('M',P),hd,*s.claw(x,x1,y0,tv,th,k,h,up,x),('L',(x,y1-kb)),s.under(x,y1,b_,kb))]
    DD=.25,.42,1.1      # ㄸ의 앞 ㄷ: 윗가시의 몫, 끝을 비스듬히 벤 몫, 밑이 말리는 몫
    def jd(s,b,tv,th,pos,fl=None,cut=0):
        """윗가지의 왼쪽 끝이 그대로 기둥의 부리가 된다. cut: ㄸ의 앞 ㄷ처럼 가시를 낮추고 끝을 비스듬히 벨 때의 본디 가시 키"""
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,h*.42,w*(.40 if pos[-1:]=='2' else .32)); k=min(s.z1(),h*.24) if fl is None else fl; T=y1-k; B=T-th; b_=s.bk0(tv,h); x=x0+b_*.7; e=x1-w*(.045 if not s.yeo else .15); K,up=s.curl(b,pos); K=min(K,(T-y0)*.42); P=(x-b_,T+th*.1); kb=b_*1.2
        A=(e-k*.4,y1); xa=e-k*2.1; R=(e,B+th*.18); tail=[('C',(A[0]+k*.03,T+k*.42),(e-k*.2,T-th*.25),R),('C',(e-k*.3,B),(e-k*.7,B),(e-k*1.3,B))]
        if cut: q=cut*s.DD[2]; A=(e-cut*s.DD[1],y1); xa=A[0]-k*2.4; R=(e,B+th*.10); tail=[('C',(A[0]+k*.2,T-th*.12),(e-(e-A[0])*.42,B+th*.42),R),('C',(e-q*.2,B),(e-q*.5,B),(e-q,B))]
        return [shape(('M',P),('C',(x-b_*.5,T-b_*.06),(x-b_*.1,T),(x+tv*.4,T)),('L',(xa,T)),cv((xa,T),(1,0),A,unit((.32,1)),.62,.42),*tail,('L',(x+tv,B)),*s.claw(x,x1,y0,tv,th,K,T-y0,up,x),('L',(x,T-kb)),('C',(x,T-kb*.5),(x-b_*.3,T-b_*.36),P))]
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; k=min(s.z1(),h*.2); tv=s.T_(b,tv); b_=s.bk0(tv,h); m=(y0+y1-k)/2+th*.35
        return s.jd(b,tv,th,pos,k)+[s.twg(x0+b_*.7+tv,x1-w*.1,m,min(k*.8,h*.11),th,min((y1-k-m)*.36,w*.12))]
    def twg(s,x0,x1,y,h,th,r):
        """기둥에서 오른쪽으로 갈라져 나온 가지. 윗귀에 살이 붙는다"""
        t=th/2; T,B=y+t,y-t; A=(x1-h*.40,T+h); xa=x1-h*2.1; R=(x1,B+t*.35); return shape(('M',(x0-4,T+r)),('L',(x0,T+r)),('C',(x0,T+r*.42),(x0+r*.48,T),(x0+r*1.15,T)),('L',(max(xa,x0+r*1.2),T)),cv((max(xa,x0+r*1.2),T),(1,0),A,unit((.32,1)),.62,.42),('C',(A[0]+h*.03,T+h*.42),(x1-h*.2,y+t*.5),R),('C',(x1-h*.3,B+t*.02),(x1-h*.7,B),(x1-h*1.3,B)),('L',(x0-4,B)))
    def jr(s,b,tv,th,pos):
        """ㄱ과 ㄷ을 이은 것. 가운데 가지는 오른쪽 기둥을 지나 바늘로 조금 나온다"""
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,h*.32,w*.3); k=min(s.z1(),h*.17); T=y1-k; B=T-th; m=y0+(T-y0)*.52; b_=s.bk0(tv,h)*.8; x=x0+b_*.7; K,up=s.curl(b,pos); K=min(K,(m-y0)*.62); q=min(70,w*.2); t=th/2; X=x1-w*(.075 if pos in('RT','MT') else .035)-k*.2; d=min(w*.05,tv*.3); r=min((B-m-t)*.42,w*.16)
        A=(X+k*.2,y1); xa=X-tv*.62-k*1.25; I=X-tv; P0,c0,back=s.pin(x0+w*.01,T,th,q)
        up_=shape(('M',P0),c0,('L',(xa,T)),cv((xa,T),(1,0),A,unit((.4,1)),.62,.42),('C',(A[0]-k*.16,y1-k*.42),(X,T+k*.05),(X,T-(T-m)*.15)),('C',(X,T-(T-m)*.55),(X-d*.7,m+t+14),(X-d,m)),('L',(X-tv*.84-d,m)),('C',(X-tv*.88-d*.8,m+t+14),(I,B-r*1.3),(I,B-r)),('C',(I,B-r*.42),(I-r*.48,B),(I-r*1.15,B)),*back)
        P=(x-b_,m+t-b_*.02); kb=min(b_*1.3,(m-y0)*.4); E=(x1,m+t*.35); tv2=tv*.96; e=min(34,w*.07)
        return [up_,shape(('M',P),('C',(x-b_*.5,m+t-b_*.06),(x-b_*.1,m+t),(x+tv*.4,m+t)),('L',(E[0]-e*1.6,m+t)),('C',(E[0]-e,m+t),(E[0]-e*.5,m+t*.9),E),('C',(E[0]-e*.6,m-t*.4),(E[0]-e*1.4,m-t),(E[0]-e*2.6,m-t)),('L',(x+tv2,m-t)),*s.claw(x,x1,y0,tv2,th,K,m-y0,up,x),('L',(x,m+t-kb)),('C',(x,m+t-kb*.5),(x-b_*.3,m+t-b_*.26),P))]
    def eye(s,x0,y0,x1,y1,k=.42,d0=0,d1=0):
        """네모난 속공간. 왼쪽 위와 오른쪽 아래는 뾰족하고 오른쪽 위와 왼쪽 아래는 둥글다. d0, d1: 아래로 가며 왼쪽 변, 오른쪽 변이 안으로 드는 몫"""
        w,h=x1-x0,y1-y0; r=min(w,h)*k; rx,ry=min(r*1.15,w*.5),min(r,h*.5); a=unit((-d1,-h)); c=unit((-d0,h)); A,B,C,D=(x0,y1),(x1,y1),(x1-d1,y0),(x0+d0,y0)
        return shape(('M',A),('L',add(B,(-1,0),rx)),('C',add(B,(-1,0),rx*.42),add(B,a,ry*.42),add(B,a,ry)),('L',C),('L',add(D,(1,0),rx)),('C',add(D,(1,0),rx*.42),add(D,c,ry*.42),add(D,c,ry)))
    def jm(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=s.T_(b,tv); k=min(s.z1(),h*.22); T=y1-k; B=T-th; b_=s.bk0(tv,h); x=x0+b_*.7; X=x1-k*.2; z=s.sole(b,tv); Y=y0+z; i=min(w*.035,18,h*.05); A=(x1,y1); xa=X-tv*.62-k*1.25; P=(x-b_,T+th*.1); kb=min(b_*1.2,h*.3); a=x+i; c=X-i; e=min(26,w*.06)
        R0=(X,T-h*.14); dr=unit(sub((c,Y+th*1.7),R0)); L0=(x,T-kb); dl=unit(sub(L0,(a,Y+th*1.5)))
        out=shape(('M',P),('C',(x-b_*.5,T-b_*.02),(x-b_*.1,T),(x+tv*.4,T)),('L',(xa,T)),cv((xa,T),(1,0),A,unit((.4,1)),.62,.42),('C',(A[0]-k*.16,y1-k*.42),add(R0,dr,-k*.05-h*.14),R0),*s.feet(a,c,Y,y0,tv,th,z,e,dl,dr),('L',L0),('C',add(L0,dl,kb*.5),(x-b_*.3,T-b_*.22),P))
        return [op(out,s.eye(x+tv,Y+th,X-tv,B,.4,i*.9,i*.9),PathOp.DIFFERENCE)]
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=s.T_(b,tv); b_=min(s.bk0(tv,h),(w-2*tv)*(.28 if pos[-1:]=='2' else .4)); x=x0+b_*.7; z=s.sole(b,tv); Y=y0+z; kb=min(b_*1.5,h*.3); e=min(26,w*.06); c=x1-e*.6; m=Y+th+(y1-Y-th)*.46; yl=y1-h*.02
        P,C,hd=s.head(x,x+tv,yl,b_); Q,D,he=s.head(c-tv,c,y1,b_)
        r=min(c-x-2*tv,y1-m)*.3; out=shape(('M',P),hd,('L',(x+tv,m+th/2+r)),cv((x+tv,m+th/2+r),(0,-1),(x+tv+r*1.1,m+th/2),(1,0),.58,.58),('L',(c-tv,m+th/2)),('L',(c-tv,y1-kb)),s.under(c-tv,y1,b_,kb),he,*s.feet(x,c,Y,y0,tv,th,z,e),('L',(x,yl-kb)),s.under(x,yl,b_,kb))
        return [op(out,s.eye(x+tv,Y+th,c-tv,m-th/2,.4),PathOp.DIFFERENCE)]
    def feet(s,a,c,Y,y0,tv,th,z,e,dl=(0,1),dr=(0,-1)):
        """네모의 아래 두 귀: 오른쪽 아래는 오른쪽으로, 왼쪽 아래는 아래로 돋은 잔가시"""
        return [('L',(c,Y+th*1.7)),('C',add((c,Y+th*1.7),dr,th*.8),(c+e*.2,Y+th*.62),(c+e,Y+th*.5)),('C',(c+e*.2,Y+th*.2),(c-tv*.3,Y),(c-tv*.7,Y)),('L',(a+tv*.95,Y)),('C',(a+tv*.6,Y),(a+tv*.3,Y-z*.35),(a+tv*.16,y0)),('C',(a+tv*.08,y0+z*.4),add((a,Y+th*1.5),dl,-th*1.3),(a,Y+th*1.5))]
    def sweep_(s,ax,x0,y0,y1,tv,b):
        """ㅅ의 왼 가지: 부리 달린 머리에서 왼쪽 아래로 휘어 바늘로 끝난다"""
        h=y1-y0; P,C,hd=s.head(ax-tv*.5,ax+tv*.5,y1,b); F=(x0,y0); bt=math.degrees(math.atan2(h,ax-x0)); kb=min(b*1.3,h*.3); I0=(ax-tv*.5,y1-kb); I=cv(F,dirn(bt*.90),I0,unit((.03,1)),.46,.5); G=(F,)+I[1:]
        mk=lambda z:cv(C,unit((-.05,-1)),F,dirn(180+bt*(.62-(z-.5)*.16)),z,.46); O=mk(solve_(lambda z:girth((C,)+mk(z)[1:],G),tv*.84,.46,.84))      # 비스듬히 누운 다리가 기둥만큼 굵어 보일 때까지 바깥 옆을 부풀린다
        s._leg=(C,)+O[1:],(F,)+I[1:]; return shape(('M',P),hd,O,I,s.under(ax-tv*.5,y1,b,kb))
    def barb(s,k,E,tv,bw=1.38,kk=(.62,.22),bend=11):
        """왼 가지의 옆구리에서 돋아 오른쪽 아래로 뻗는 큰 가시. k: 돋는 자리"""
        O=s._leg[0]; L=clen(O); z=bw*tv/L/2; k0,k1=max(.02,k-z),min(.97,k+z); U,V=at(O,k0),at(O,k1); M=lerp(U,V,.5); a=unit(sub(E,M)); q=thorn(U,tan(O,k0),E,rot(a,-bend),V,kk,.09,tan(O,k1)); n=(-a[0]*tv*.3,-a[1]*tv*.3)
        return shape(('M',U),*q,('L',add(V,n)),('L',add(U,n)))
    def legs_(s,x0,y0,x1,y1,tv,ax,k=.42):
        h=y1-y0; b=min(tv*.62,h*.2,50); return [s.sweep_(ax,x0,y0,y1,tv,b),s.barb(k,(x1,y0+h*.015),tv)]
    def js(s,b,tv,th,pos): x0,y0,x1,y1=b; w=x1-x0; tv=min(tv,w*.24,(y1-y0)*.36); return s.legs_(x0,y0,x1,y1,tv,x0+w*.52)
    def jj(s,b,tv,th,pos,fl=None):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,w*.22,h*.34); k=min(s.z1(),h*.2) if fl is None else fl
        g=s.jz(x0+w*.05,x0,y0,x1-w*.07,y1,tv,th,k); return g+[s.barb(.47,(x1,y0+h*.015),tv)]
    def jz(s,xs,x0,y0,x1,y1,tv,th,k,up=()):
        """ㅈ: 가로 가지의 오른쪽 어깨에서 그대로 꺾여 왼쪽 아래로 흐르는 한 획"""
        T=y1-k; B=T-th; X=x1-k*.2; q=min(70,(x1-xs)*.2); H=B-y0; F=(x0,y0); A=(x1,y1); bt=math.degrees(math.atan2(H,X-tv*.6-x0)); fl=max(0,1-H/(X-x0)); ao=bt*.70; O=cv(A,unit((-.16-fl*.7,-1)),F,dirn(180+ao),.5,.5); s._leg=(A,)+O[1:],None
        lo,hi=0,1
        for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if at(s._leg[0],m)[1]>B else (lo,m)
        a,d=at(s._leg[0],lo),tan(s._leg[0],lo); wp=tv*(.96-.2*fl); I0=(a[0]-wp/max(.45,-d[1]),B); I=cv(F,dirn(ao+max(7,bt*.26)),I0,unit((-d[0]*.8,-d[1])),.45,.45); s._leg=(A,)+O[1:],(F,)+I[1:]; xa=min(X-tv*.62-k*1.25,I0[0]+wp*.6)
        P,c0,back=s.pin(xs,T,th,q); o=[('M',P),c0]
        for z in up: o+=[('L',z[0])]+z[1]
        return [shape(*o,('L',(xa,T)),cv((xa,T),(1,0),A,dirn(min(68,math.degrees(math.atan2(1,.16+fl*.7))-14)),.62,.42),O,I,*back)]
    def jch(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,w*.22,h*.32); q=s.z2(h,th); k=min(s.z1()*.9,q*.42); T=y1-q; c=x0+w*.5; return s.jz(x0+w*.05,x0,y0,x1-w*.07,T+k,tv,th,k,[s.peak(c,T,y1,min(tv,w*.24),th)])+[s.barb(.47,(x1,y0+h*.015),tv)]
    def split(s,j,b,tv,pos=''):
        if j in 'ㅄㄸ': m=b[0]+(b[2]-b[0]-s.slit)*(.465 if j=='ㅄ' else .43); return m,m+s.slit      # ㄸ: 앞 ㄷ이 좁아야 두 ㄷ이 한 글자로 모인다
        if j=='ㅃ': m=(b[0]+b[2])/2-s.slit*.36; return m,m+s.slit*.72
        return super().split(j,b,tv,pos)
    def double(s,j,b,tv,th,pos):
        if j=='ㄲ' and pos[:1]=='B' and s.o_['hv']=='ㅛ': m,n=s.split(j,b,tv,pos); return s.jg((b[0],b[1]+(b[3]-b[1])*.24,m,b[3]),tv,th,pos+'2')+s.jg((n,b[1]+(b[3]-b[1])*.10,b[2],b[3]),tv,th,pos+'2')      # 꾜: 다리를 걷어 두 가시가 설 자리를 낸다
        if j=='ㄸ': m,n=s.split(j,b,tv,pos); k=min(s.z1(),(b[3]-b[1])*.24); f=k*s.DD[0]; return s.jd((b[0],b[1],m,b[3]-k+f),tv,th,pos+'2',f,k)+s.jd((n,b[1],b[2],b[3]),tv,th,pos+'2')      # 앞 ㄷ이 뒤 ㄷ과 똑같이 솟으면 t 둘로 읽힌다
        return super().double(j,b,tv*({'ㅄ':.86,'ㄼ':.88,'ㄻ':.9,'ㄿ':.9}.get(j,1)),th,pos)      # 기둥이 셋 넷 서는 겹받침은 기둥을 가늘게
    def ss(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; m=x0+w*.5; tv=min(tv,w*.135); g=w*.015
        def edge(y):      # 오른 글자의 왼 가지에서 왼쪽 옆의 x
            c=s._leg[1]; lo,hi=0,1
            for _ in range(20): z=(lo+hi)/2; lo,hi=(z,hi) if at(c,z)[1]<y else (lo,z)
            d=tan(c,lo); return at(c,lo)[0]-19/max(.5,abs(d[1]))
        if j=='ㅆ': q=s.legs_(m-g*1.4,y0,x1,y1,tv,m+(x1-m)*.50); Y=y0+h*.13; e=edge(Y); a=s.sweep_(x0+(m-x0)*.60,x0,y0,y1,tv,min(tv*.62,h*.2,50)); return [a,s.barb(.42,(e,Y),tv)]+q
        k=min(s.z1(),h*.2)*.9; wa=m-x0; n=m+g*1.4; wb=x1-n; c=s.jz(n+wb*.04,m-g*1.4,y0,x1-wb*.07,y1,tv,th,k); c.append(s.barb(.47,(x1,y0+h*.015),tv)); Y=y0+h*.13; e=edge(Y); a=s.jz(x0+wa*.06,x0,y0,m-g*.6,y1,tv,th,k); return a+[s.barb(.5,(e,Y),tv)]+c
    PS=27      # 눈의 두 끝이 벌어지는 각
    def jo(s,b,tv,th,pos,tilt=17,hh=0):
        """양옆이 초승달인 동그라미. 속은 두 끝이 뾰족한 눈"""
        x0,y0,x1,y1=b; h=y1-y0; w,_=s.osize(b,pos,hh); c=(x0+x1)/2; x0,x1=c-w/2,c+w/2; tv=min(tv*(1.0 if pos in('R','RT') else 1.06),w*(.27 if w>330 or pos in('R','RT') else .25)); m=(y0+y1)/2; a,q=w/2,h/2; ai,qi=a-tv,q-th*.95; e=.6
        out=ring(c,m,a,q); p=Path(); P=p.getPen(); P.moveTo(out[0][0]); [P.curveTo(*x[1:]) for x in out]; P.closePath()
        d=tilt*min(1,h/w); ps=s.PS; f=lambda q:add((c,m),rot((q[0]*ai,q[1]*qi),d)); qi/=max(1,math.cos(math.radians(d))+ai/qi*math.sin(math.radians(d))*.15); g=lambda z:('C',*[f(q) for q in z[1:]])
        N,Z,Ea,Wa=(0,1),(0,-1),(1,0),(-1,0); I=shape(('M',f(N)),g(cv(N,dirn(180+ps),Wa,(0,-1),.58,.55)),g(cv(Wa,(0,-1),Z,dirn(-ps),.55,.58)),g(cv(Z,dirn(ps),Ea,(0,1),.58,.55)),g(cv(Ea,(0,1),N,dirn(180-ps),.55,.58)))
        return [op(p,I,PathOp.DIFFERENCE)]
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; w=x1-x0; q=s.zh(h,th); T=y1-q; c=(x0+x1)/2; k=min(s.z1()*.85,q*.42); return [s.hz(x0,x1,T-th/2,k,th,[s.peak(c,T,y1,min(tv,w*.24),th)])]+s.jo((x0+w*.07,y0,x1-w*.07,T-th-s.gape(h)),tv,th,pos,hh=1)
    def jp(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(s.T_(b,tv),w*.22); k=min(s.z1(),h*.22); T=y1-k; t=th/2; o=w*.215; qq=min(70,w*.94*.2)*.5
        def leg(xt,xb,wt,wb,z=0): A,B=T-th+3,y0+th; r=min((A-B)*.26,w*.1) if z else rb; a,c,e,d=xt-wt/2,xb-wb/2,xb+wb/2,xt+wt/2; P=(x0+w*.03,T-th*.12); kb=min((a-P[0])*1.05,(A-B)*.34); return shape(*([('M',P),('C',(P[0]+(a-P[0])*.5,T-th*.72),(a+(c-a)*.02,A-kb*.32),(a+(c-a)*kb/(A-B),A-kb))] if z else [('M',(a,A))]),('L',(c,B-8)),('L',(e+r*1.15,B-8)),('L',(e+r*1.15,B)),('C',(e+r*.48,B),(e+(d-e)*r*.40/(A-B),B+r*.40),(e+(d-e)*r/(A-B),B+r)),('L',(d,A)),*([('L',(d,T)),('L',(bx+12,T)),('C',(bx-(bx-P[0])*.3,T),(P[0]+(bx-P[0])*.4,T-th*.03),P)] if z else []))
        a,c=x0+o+tv/2,x1-o-tv/2; d=w*.025; bx=a-tv*.5; hb=min(k,h*.16); rb=min((x1-hb*.4-(c-d+tv*.4))*.42,(T-th-y0-th)*.3); return [s.hz(bx,x1-w*.03,T-t,k,th,(),(),.01),s.hz(x0,x1,y0+t,hb,th,(),(),1,'맺음',c-d+tv*.4+rb*1.15),leg(a,a+d,tv,tv*.8,1),leg(c,c-d,tv,tv*.8)]
# ───── 로마자. 굵은 기둥과 가는 가지에 한글과 같은 부리, 맺음, 치켜든 바늘을 달고, 속공간은 ㅇ의 눈처럼 11시와 5시가 뾰족하다
def vel(a,b): s,c=math.sin,math.cos; return (2+2**.5*(s(a)-s(b)/16)*(s(b)-s(a)/16)*(c(a)-c(b)))/(3*(1+.5*(5**.5-1)*c(a)+.5*(3-5**.5)*c(b)))
def ol(*N):
    """윤곽. 마디는 (x,y) 모난 곳, (x,y,각) 매끈한 곳, (x,y,드는 각,나는 각) 뾰족한 곳이고 각이 None이면 곧은 선. 마디 사이의 수는 다음 토막의 팽팽함"""
    K_=[]; te=1; T=[]
    for n in N:
        if isinstance(n,(int,float)): te=n; continue
        K_.append((n[0],n[1])+((None,None) if len(n)==2 else (n[2],n[2]) if len(n)==3 else tuple(n[2:4]))); T.append(te); te=1
    T[0]=te if te!=1 else T[0]; o=[('M',K_[0][:2])]; n=len(K_)
    for i in range(1,n+1):
        a,b=K_[i-1],K_[i%n]; P,Q=a[:2],b[:2]; A,B=a[3],b[2]; L=math.dist(P,Q); r=T[i%n]
        if L<.01: continue
        if A is None and B is None: o.append(('L',Q)); continue
        c=math.degrees(math.atan2(Q[1]-P[1],Q[0]-P[0])); A=c if A is None else A; B=c if B is None else B; f=lambda x:math.radians((x+180)%360-180); x,y=f(A-c),f(c-B); h,k=vel(x,y)*L/r,vel(y,x)*L/r; z=math.sin(x+y)
        if x*y>0 and min(abs(x),abs(y))>.12 and z*math.sin(x)>0: h,k=min(h,.94*L*math.sin(y)/z),min(k,.94*L*math.sin(x)/z)      # 두 접선이 만나는 곳을 넘지 않게
        o.append(('C',add(P,dirn(A),h),add(Q,dirn(B),-k),Q))
    return shape(*o)
def extra(H):
    """옛 낱자. ㅿ은 한 붓으로 닫은 세모라 귀마다 가시가 네모와 같은 쪽으로 돌고(위는 왼쪽, 오른쪽 아래는 오른쪽, 왼쪽 아래는 아래), ㆁ은 고리의 결을 따라 꼭지 가시가 돋는다"""
    s=H; W,X0,Y0,Hh=s.W,s.X0,s.Y0,s.H; tv,th=s.tv,s.th; mx,my=X0+W/2,Y0+Hh*.505; ag2=lambda p,q:math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    def xat(c,y):      # 곡선 위에서 높이가 y인 곳의 x
        lo,hi=(0,1) if c[0][1]<c[3][1] else (1,0)
        for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if at(c,m)[1]<y else (lo,m)
        return at(c,lo)[0]
    def tri(x0,y0,x1,y1,tv,th):
        w,h=x1-x0,y1-y0; b=min(tv*.55,w*.11); ax=x0+w*.51; hw=tv*.5; kb=min(b*1.5,h*.3); z=min(30,h*.045); Y=y0+z; T=Y+th; e=min(46,w*.1); P,C,hd=s.head(ax-hw,ax+hw,y1,b); L0=(ax-hw,y1-kb); F=(x0,y0); E=(x1,Y+th*.55)
        A=(x0+w*.05,Y+th*1.3); D=(x1-e*1.15,Y+th*1.5); bt=math.degrees(math.atan2(L0[1]-A[1],L0[0]-A[0])); br=math.degrees(math.atan2(y1-D[1],D[0]-C[0])); l=(A,)+cv(A,dirn(bt*.93),L0,unit((.03,1)),.5,.5)[1:]; r=(C,)+cv(C,unit((.10,-1)),D,dirn(-br*.955),.5,.5)[1:]
        k,f=math.sin(math.radians(bt)),math.sin(math.radians(br)); tl,tr=tv*.80/k,tv*.94/f; lo,hi=T,L0[1]
        for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if xat(r,m)-xat(l,m)>tl+tr else (lo,m)
        V=(xat(l,lo)+tl,lo); G=(xat(l,T)+tv*.60/k,T); K=(xat(r,T)-tv*.88/f,T); g=min(w*.09,h*.08); al=ag2(G,V); ar=ag2(V,K)
        out=shape(('M',P),hd,('C',*r[1:]),cv(D,dirn(-br*.955),E,dirn(-14),.62,.5),cv(E,dirn(202),(x1-e*2.3,Y),(-1,0),.5,.5),('L',(x0+w*.15,Y)),cv((x0+w*.15,Y),(-1,0),F,dirn(180+52),.6,.45),cv(F,dirn(80),A,dirn(bt*.93),.5,.5),('C',*l[1:]),s.under(ax-hw,y1,b,kb))
        U,G1=add(G,(1,0),g*1.2),add(G,dirn(al-4),g*1.7); eye=shape(('M',V),cv(V,dirn(ar+5),K,dirn(ar-5),.5,.5),('L',U),cv(U,(-1,0),G1,dirn(al-4),.5,.72),cv(G1,dirn(al-4),V,dirn(al+4),.5,.5))      # 속은 동그라미의 눈처럼 위와 오른쪽 아래가 뾰족하고 왼쪽 아래가 둥글다
        return op(out,eye,PathOp.DIFFERENCE)
    def yes(x0,y0,x1,y1,tv,th,q=.25):
        Y=y1; y1-=(y1-y0)*q; o=s.jo((x0,y0,x1,y1),tv,th,'A'); w,_=s.osize((x0,y0,x1,y1),'A'); c=(x0+x1)/2; d=min(tv*.98,w*.145); O=ring(c,(y0+y1)/2,w/2,(y1-y0)/2)
        def on(x):      # 고리 바깥선에서 x에 있는 점과 그 결(왼쪽에서 오른쪽으로)
            for u in O:
                if min(u[0][1],u[3][1])>=(y0+y1)/2-1 and min(u[0][0],u[3][0])<=x<=max(u[0][0],u[3][0]):
                    lo,hi=(0,1) if u[0][0]<u[3][0] else (1,0)
                    for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if at(u,m)[0]<x else (lo,m)
                    v=tan(u,lo); return at(u,lo),(v if v[0]>0 else (-v[0],-v[1]))
        (A,ta),(B,tb)=on(c-d),on(c+d); h=Y-y1; X=c+min(12,h*.07); n=min(s.CROWN[4],d*.42,h*.17); m=y1+min(d*.75,h*.36); g=Y-m; L,R_=(c-n,m),(c+n,m); u,v=(unit(((X-p[0])*1.14,g)) for p in(L,R_))
        return o+[shape(('M',A),cv(A,ta,L,u,.60,.52),('C',add(L,u,g*.36),(X-(X-L[0])*.24,Y-g*.36),(X,Y)),('C',(X+(R_[0]-X)*.24,Y-g*.36),add(R_,v,g*.36),R_),cv(R_,(-v[0],-v[1]),B,tb,.52,.60),('L',(c+d*.5,y1-th*.5)),('L',(c-d*.5,y1-th*.5)))]
    def hh(x0,y0,x1,y1,tv,th): h=y1-y0; w=x1-x0; k=min(s.z1(),h*.13); T=y1-k; return [s.hz(x0,x1,T-th/2,k,th)]+s.jo((x0+w*.05,y0,x1-w*.05,T-th-s.gape(h)),tv,th,'A')
    a,c,e,f=mx-W*.4,my-Hh*.37,mx+W*.4,my+Hh*.37; G={'ㅿ':[tri(a,c,e,f,tv,th)],'ㆁ':yes(a,c-Hh*.03,e,f+Hh*.05,tv,th),'ㆆ':hh(a,c-Hh*.02,e,f+Hh*.03,tv,th)}
    a,e=mx-W*.46,mx+W*.46; g=W*.03; l,r,t2=(a,c,mx-g,f),(mx+g,c,e,f),tv*.86; short=lambda b,k:(b[0],my-(b[3]-b[1])/2*k,b[2],my+(b[3]-b[1])/2*k); T3=tri(*r,t2,th)      # 겹글자
    G.update({'ㆂ':yes(*short(l,.94),t2,th,.20)+s.js(r,t2,th,'A2'),'ㆃ':yes(*short(l,.94),t2,th,.20)+[T3],'ㅨ':s.jn(l,t2,th,'A2')+[T3],'ㅬ':s.jr(l,t2,th,'A2')+[T3],'ㅰ':s.jm(l,t2,th,'A2')+[T3],'ㅭ':s.jr(l,t2,th,'A2')+hh(*r,t2*.95,th)})
    return {k:s.union(v) for k,v in G.items()}
def latin(H):
    C,X=CAP,XH; S,t,s,u=104,41,97,37; O=11; L={}; Z=union; cut=lambda a,*b:minus_(a,b); mv=lambda p,x,y=0:p.transform(1,0,0,1,x,y); half=lambda p,w,h:p.transform(-1,0,0,-1,w,h); fx=lambda p,w:p.transform(-1,0,0,1,w,0)
    def minus_(a,b):
        for q in b: a=op(a,q,PathOp.DIFFERENCE)
        return a
    ag=lambda p,q:math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    def hd(p,q,l,r,a,b,k=1.5):
        """왼쪽 변(방향 l)으로 올라와 머리를 돌아 오른쪽 변(방향 r)으로 내려간다. p, q: 머리의 두 귀. a, b: 왼쪽, 오른쪽 가시 길이(0이면 민 귀)"""
        o=[(*add(p,dirn(l),-a*k),l),.86,(p[0]-a,p[1]-a*.1,160,-20)] if a else [(*p,None,-6 if b else None)]
        return o+([(q[0]+b,q[1],10,200),.86,(*add(q,dirn(r),b*k),r)] if b else [(*q,14 if a else None,None)])
    def ft(p,q,l,r,a,b,k=1.5,c=7):
        """오른쪽 변으로 내려와 발을 돌아 왼쪽 변으로 올라간다"""
        o=[(*add(q,dirn(r),-b*k),r),.86,(q[0]+b,q[1],-20,180-c)] if b else [(*q,None,180-c if a else None)]
        return o+([(p[0]-a,p[1],180+c,20),.86,(*add(p,dirn(l),a*k),l)] if a else [(*p,180+c if b else None,None)])
    def st(t0,t1,yt,b0,b1,yb,T=(60,46),B=(50,56),k=1.5,cup=7):
        """기둥 하나를 한 윤곽으로. T, B: 머리와 발의 왼쪽, 오른쪽 가시"""
        l,r=ag((b0,yb),(t0,yt)),ag((t1,yt),(b1,yb)); return ol(*hd((t0,yt),(t1,yt),l,r,*T,k),*ft((b0,yb),(b1,yb),l,r,*B,k,cup))
    def vee(a0,a1,b0,b1,y,V,A=(56,46),B=(48,50),yb=None):
        """굵은 사선과 가는 사선이 바늘 끝 V에서 만난다"""
        yb=y if yb is None else yb; l=ag(V,(a0,y)); r=ag((b1,yb),V); K_=meet((a1,y),dirn(l),(b0,yb),dirn(r)); return ol(*hd((a0,y),(a1,y),l,l+180,*A),K_,*hd((b0,yb),(b1,yb),r+180,r,*B),V)
    def eye(x0,y0,x1,y1,tv,th,tilt=17,ps=27,k=.60):
        """ㅇ과 같은 고리: 겉은 동그라미, 속은 두 끝이 뾰족한 눈"""
        w,h=x1-x0,y1-y0; c=((x0+x1)/2,(y0+y1)/2); a,q=w/2-tv,h/2-th; d=tilt*min(1,h/w); q/=max(1,math.cos(math.radians(d))+a/q*math.sin(math.radians(d))*.15); f=lambda z:add(c,rot((z[0]*a,z[1]*q),d)); g=lambda z:('C',*[f(k) for k in z[1:]]); N,B,E,W=(0,1),(0,-1),(1,0),(-1,0)
        return shape(('M',f(N)),g(cv(N,dirn(180+ps),W,(0,-1),k+.03,k)),g(cv(W,(0,-1),B,dirn(-ps),k,k+.03)),g(cv(B,dirn(ps),E,(0,1),k+.03,k)),g(cv(E,(0,1),N,dirn(180-ps),k,k+.03)))
    def ov(x0,y0,x1,y1): p=Path(); P=p.getPen(); q=ring((x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2); P.moveTo(q[0][0]); [P.curveTo(*c[1:]) for c in q]; P.closePath(); return p
    def oh(x0,y0,x1,y1,tv,th,tilt=16): return cut(ov(x0,y0,x1,y1),eye(x0,y0,x1,y1,tv,th,tilt,25,.65))
    def rg(x0,y,x1,t=t,f=12): t/=2; f+=t; c=(x0+x1)/2; e=min(34,(x1-x0)*.3); return ol((x0-8,y+f+4),(x0,y+f,-70),(x0+e,y+t,0),(x1-e,y+t,0),(x1,y+f,70),(x1+8,y+f+4),(x1+8,y-f-4),(x1,y-f,110),(x1-e,y-t,180),(x0+e,y-t,180),(x0,y-f,250),(x0-8,y-f-4))      # 두 기둥 사이의 가로 가지. 양끝이 기둥으로 번진다
    def arm(x0,x1,y,h,d=1,t=t,f=0):
        """기둥에서 오른쪽으로 난 가지. d=1: 아랫가지(ㄷ의 바닥처럼 끝을 치켜든다), d=-1: 윗가지(ㅡ의 맺음을 뒤집어 아래로), 0: 가운데"""
        if d==1: return ol((x0-6,y),(x1-h*1.5,y,0),(x1,y+h,78,248),(x1-h*1.5,y+t,183),*([(x0+f,y+t,180),(x0,y+t+f,90)] if f else [(x0,y+t)]),(x0-6,y+t+f))
        if d==-1: return ol((x0-6,y),(x0-6,y-t-f),(x0,y-t-f),*([(x0,y-t-f,None,90),(x0+f*1.1,y-t,0)] if f else [(x0,y-t)]),(x1-h*1.55,y-t,0),(x1-h*.18,y-t-h,-76,88),(x1,y+4,62,196),(x1-h*.9,y,180))
        return ol((x0-6,y+t/2),(x1-h*2.0,y+t/2,0),(x1-h*.42,y+t/2+h,72,-84),(x1,y-t*.1,-50,192),(x1-h*1.2,y-t/2,180),(x0-6,y-t/2))
    def claw(U,du,V,dv,E,ax,k=(.60,.24),n=14): q=thorn(U,dirn(du),E,dirn(ax),V,k,.09,dirn(dv)); a=unit(sub(lerp(U,V,.5),E)); return shape(('M',U),*q,('L',add(V,a,n)),('L',add(U,a,n)))      # n: 가지 속으로 박히는 깊이
    def bowl(x0,y0,x1,y1,m,tv,th,f=.30,px=.64):
        """기둥 오른쪽에 붙은 배. 속공간은 왼위가 뾰족하고 5시가 뾰족하다. m: 오른쪽 끝의 높이"""
        w=x1-x0; h=y1-y0; e=x0+w*f; out=ol((x0-6,y0),(x0-6,y1),(e,y1,0),(x1,m,-90),(e,y0,180)); q=x1-tv; S_=(x0+(q-x0)*px,y0+th*.96); i=ol((x0,y1-th,None,0),(q,m+h*.02,-90),(*S_,ag((q,m),S_)%360-19,177),(x0+30,y0+th*1.15,180),(x0,y0+th*1.15+26,90)); return out,i
    # ── 큰 글자
    L['A']=Z([st(236,350,C,508,622,0,(58,0),(50,58)),st(262,298,C-64,66,110,0,(0,0),(50,50)),rect(160,206,452,206+t)])
    o1,i1=bowl(S,356,530,C,532,97,t,f=.36); o2,i2=bowl(S,0,594,394,196,104,t,f=.34); L['B']=cut(Z([st(0,S,C,0,S,0,(60,0),(52,0)),o1,o2]),i1,i2)
    def cee(w,h,tv,th):
        """C의 윤곽. 위 끝은 아래로 돋은 가시, 아래 끝은 치켜든 바늘"""
        m=h/2; q=w/2; return ol((0,m,90),(q*1.03,h,0),(w*.80,h*.935,-33,38),(w*.90,h*1.008,58,250),(w*.875,h*.66,267,97),(w*.60,h-th-3,180),(w*.42,h-th*1.35,186,222),(tv,m*1.02,-90),(w*.56,th*1.05,-9),(w*.93,h*.235,50,232),(q*1.02,0,180))
    L['C']=mv(cee(696,C+2*O,109,t),0,-O)
    o1,i1=bowl(S,0,684,C,350,111,t,f=.34,px=.62); L['D']=cut(Z([st(0,S,C,0,S,0,(60,0),(52,0)),o1]),i1)
    L['E']=Z([st(0,S,C,0,S,0,(60,0),(52,0)),arm(S,486,C,118,-1),arm(S,404,362,62,0),arm(S,524,0,132,1,f=26)])
    L['F']=Z([st(0,S,C,0,S,0,(60,0),(52,58)),arm(S,478,C,118,-1),arm(S,400,345,62,0)])
    w,h=700,C+2*O; m=h/2; g=ol((0,m,90),(w*.515,h,0),(w*.80,h*.935,-33,38),(w*.90,h*1.008,58,250),(w*.875,h*.66,267,97),(w*.60,h-t-3,180),(w*.42,h-t*1.35,186,222),(109,m*1.02,-90),(w*.585,t*1.0,-8,25),(534,164,90),(534,260),(638,260),(638,150,-90),(w*.52,0,180)); L['G']=Z([mv(g,0,-O),st(534,638,312,534,638,150,(62,52),(0,0))])
    L['H']=Z([st(0,S,C,0,S,0,(60,44),(50,50)),st(502,502+S,C,502,502+S,0,(52,48),(50,56)),rg(S,364,502)])
    def hook(x0,x1,y,yb,tip,th,q=.55):
        """기둥 아래에서 왼쪽으로 돌아 바늘로 치켜든 꼬리(J j y)"""
        w=x1-x0; return [(x1,y,-90),(tip[0]+(x1-tip[0])*q,yb,180),(*tip,104,-66),(tip[0]+(x0-tip[0])*.66,yb+th,2),(x0,y+w*.3,90)]
    L['I']=st(0,S,C,0,S,0); L['J']=Z([st(150,150+S,C,150,150+S,230,(60,46),(0,0)),ol((150,250),(150+S,250),*hook(150,150+S,170,-O,(0,134),t))])
    L['K']=Z([st(0,S,C,0,S,0,(60,44),(50,50)),st(474,521,C,52,99,226,(54,50),(0,0)),claw((334,498),229,(172,315),229,(648,-4),-52)])
    L['L']=Z([st(0,S,C,0,S,0,(60,46),(52,0)),arm(S,506,0,150,1,f=26)])
    L['M']=Z([vee(8,138,622,664,C,(390,-16),(60,0),(0,0),C-8),st(50,92,C-52,38,80,0,(0,0),(50,50)),st(630,630+S,C,630,630+S,0,(0,52),(50,56))])
    L['N']=Z([vee(8,140,540,583,C,(583,-18),(60,0),(50,50)),st(54,97,C-60,54,97,0,(0,0),(50,50))])
    L['O']=oh(0,-O,722,C+O,102,t)
    o1,i1=bowl(S,296,568,C,504,109,t,f=.36); P_=Z([st(0,S,C,0,S,0,(60,0),(52,58)),o1]); L['P']=cut(P_,i1)
    o1,i1=bowl(S,314,568,C,512,107,t,f=.36); L['R']=cut(Z([st(0,S,C,0,S,0,(60,0),(52,54)),o1,claw((470,372),205,(214,322),180,(676,-4),-50)]),i1)
    L['Q']=Z([L['O'],claw((520,28),205,(350,-11),180,(792,-150),-26,(.55,.3))])
    def ess(w,h,tv,th,b):
        """b: 등의 굵기"""
        f=lambda x,y,*a:(w*x,h*y,*a); q=tv; g=b/h/2; return ol(f(.045,.735,90),f(.47,1,0),f(.79,.935,-35,40),f(.90,1.012,58,250),f(.875,.70,267,98),f(.55,1-th/h,180),(w*.045+q*.80,h*.765,-90),f(.56,.4985+g,-20),f(1,.262,-90),f(.50,0,180),f(.20,.060,143,218),f(.075,-.012,238,70),f(.095,.31,87,-82),f(.45,th/h,0),(w-q*.86,h*.225,90),f(.44,.4985-g,160))
    L['S']=mv(ess(504,C+2*O,102,t,112),0,-O)
    L['T']=Z([st(259,259+S,C-10,259,259+S,0,(0,0),(54,58)),arm(300,622,C,124,-1),fx(arm(300,622,C,124,-1),622)])
    L['U']=Z([st(0,S,C,0,S,240,(60,46),(0,0)),st(528,571,C,528,571,240,(50,50),(0,0)),ol((0,260),(S,260),(S,220,-90),(398,37,2,32),(528,240,90),(528,260),(571,260),(571,230,-90),(294,-O,180),(0,220,90))])
    L['V']=vee(0,114,550,595,C,(311,-18))
    L['W']=Z([vee(0,112,432,474,C,(280,-18),(56,46),(0,0),C-66),vee(380,492,878,923,C,(660,-18),(52,0))])
    L['X']=Z([st(16,136,C,494,614,0,(54,48),(48,58)),st(510,557,C,50,97,0,(50,50),(50,50))])
    def wye(a0,a1,b0,b1,y,s0,s1,ym,yb,A=(56,46),B=(48,50),F=(54,58)):
        l=ag((s0,ym),(a0,y)); r=ag((b1,y),(s1,ym)); K_=meet((a1,y),dirn(l),(b0,y),dirn(r)); return ol(*hd((a0,y),(a1,y),l,l+180,*A),K_,*hd((b0,y),(b1,y),r+180,r,*B),(s1,ym),*ft((s0,yb),(s1,yb),90,-90,*F),(s0,ym))
    L['Y']=wye(0,118,542,588,C,250,354,322,0)
    def zed(w,y,d,th,h1,h2): return Z([poly((w-d,y),(w,y),(d,0),(0,0)),poly((w*.4,y-th),(w*.4,y),(w,y),(w-(w-d)*th/y,y-th)),fx(arm(w*.42,w-8,y,h1,-1,th),w),arm(d*.5,w+20,0,h2,1,th)])
    L['Z']=zed(562,C,130,t,124,138)
    # ── 작은 글자
    A_=736; o=10
    rotn=lambda N,w,h:[n if isinstance(n,(int,float)) else (w-n[0],h-n[1],*[None if a is None else a+180 for a in n[2:]]) for n in N]      # 마디를 반 바퀴 돌린다
    def arch(x0,x1,B,w=s,h=X,y=330,F=None):
        """기둥에서 가늘게 갈라져 나와 어깨에서 굵어지며 내려가는 다리"""
        m=x0+(x1-x0)*.52; return ol((x0-8,y+30,None,54),(m,h+o,0),(x1,h*.66,-90),*(F or ft((x1-w,0),(x1,0),90,-90,*B)),(x1-w,h*.62,90),(m-w*.36,h+o-u*1.25,180),(x0-8,y,238,None))
    n_=472; L['h']=Z([st(0,s,A_,0,s,0,(54,0),(42,42)),arch(s,n_,(42,46))]); L['n']=Z([st(0,s,X,0,s,0,(50,0),(42,42)),arch(s,n_,(42,46))])
    L['m']=Z([st(0,s,X,0,s,0,(50,0),(42,38)),arch(s,434,(38,38)),arch(434,780,(38,46))])
    L['u']=Z([half(arch(s,n_,0,F=rotn(hd((0,X),(s,X),90,-90,50,0),n_,X)),n_,X),st(n_-s,n_,X,n_-s,n_,0,(50,0),(0,50))])
    L['i']=st(0,s,X,0,s,0,(50,0),(42,46)); L['l']=st(0,s,A_,0,s,0,(54,0),(42,46))
    L['o']=oh(0,-o,494,X+o,93,u); L['c']=mv(cee(424,X+2*o,99,u),0,-o)
    x1=488; m=X/2; bw=ol((s-8,376,None,48),(s+(x1-s)*.52,X+o,0),(x1,m,-90),(s+(x1-s)*.42,-o,180),(s-20,34,150,None),(s-20,376)); bi=ol((s,348,None,50),(s+(x1-s)*.40,X+o-u*1.3,0),(x1-102,m+6,-90),(s+(x1-102-s)*.62,u-o,222,172),(s,u+74,90))
    def bee(top): return cut(ol(*top,(s,376,None,48),(s+(x1-s)*.52,X+o,0),(x1,m,-90),(s+(x1-s)*.40,-o,180),(s*.66,8,160),(4,-34,240,82),(0,44,90)),bi)      # b: 왼쪽 아래 귀에 아래로 돋은 가시. 반 바퀴 돌리면 q
    L['p']=cut(Z([st(0,s,X,0,s,-206,(50,0),(42,46)),bw]),bi); L['b']=bee(hd((0,A_),(s,A_),90,-90,54,0)); L['q']=half(bee(rotn(ft((x1-s,-206),(x1,-206),90,-90,42,46),x1,X)),x1,X); L['d']=cut(Z([st(x1-s,x1,A_,x1-s,x1,0,(54,0),(0,54)),half(bw,x1,X)]),half(bi,x1,X))
    q=ol((0,X/2-6,90),(246,X+o,0),(462,272,-90,None),(462,256),(101,256),(101,X/2-14,-90),(292,u+1,-7),(452,132,50,231),(248,-o,180)); L['e']=cut(q,ol((104,256+u,None,86),(196,X-27,48,-10),(360,338,-90),(357,256+u,None,None)))
    x1=396; x0=x1-s; q=ol((44,X-138,None,95),(24,X+5,113,-58),(80,X-28,-38,34),(206,X+o,0),(x1,330,-90),*ft((x0,0),(x1,0),90,-90,0,54),(x0,330,90),(200,X+o-u-2,180),(44,X-138,262,None)); bo=ol((x0+6,300,None,195),(0,122,-90),(140,-o,0),(x0+6,92,48,None)); bi=ol((x0,300-u,None,195),(97,128,-90),(170,38,-4),(x0,100,50,None)); L['a']=cut(Z([q,bo]),bi)
    L['f']=Z([st(90,90+s,560,90,90+s,0,(0,0),(46,56)),ol((90,540),(90,560,90),(286,A_+o,0),(414,640,-72,112),(300,A_+o-u-2,180),(90+s,560,-90),(90+s,540)),H.hz(0,340,X-u/2,40,u)])
    L['t']=Z([ol((66,X-20,90),(152,X+168,72,-96),(163,X-10,-90),(163,152,-90),(244,u+3,0),(358,128,58,240),(216,-o,180),(66,128,90)),H.hz(-18,310,X-u/2,40,u)])
    def seed(c,y,w=124,h=130):
        """점. ㅇ의 눈을 채운 씨앗"""
        return eye(c-w/2,y,c+w/2,y+h,0,0,17,30)
    L['i']=Z([L['i'],seed(s/2+2,X+108)]); L['j']=Z([st(120,120+s,X,120,120+s,0,(50,0),(0,0)),ol((120,10),(120+s,10),*hook(120,120+s,-60,-216,(-10,-104),u)),seed(120+s/2+2,X+108)])
    L['k']=Z([st(0,s,A_,0,s,0,(54,0),(42,42)),st(374,416,X,48,90,150,(44,42),(0,0)),claw((264,334),226,(144,218),226,(506,-2),-50)])
    L['r']=Z([st(0,s,X,0,s,0,(50,0),(42,48)),ol((s-8,352,None,54),(240,X+8,0),(344,X+2,-10,250),(326,X-142,265,98),(222,X-34,183),(s-8,316,238,None))])
    L['s']=mv(ess(370,X+2*o,s*.92,u,90),0,-o)
    L['v']=vee(0,105,434,475,X,(252,-16),(48,40),(42,44)); L['w']=Z([vee(0,103,340,378,X,(228,-16),(48,40),(0,0),X-52),vee(300,403,690,731,X,(526,-16),(46,0),(42,44))])
    L['x']=Z([st(12,121,X,388,497,0,(46,40),(40,48)),st(396,440,X,44,88,0,(42,44),(42,42))])
    V=(252,-16); q=vee(0,105,434,475,X,V,(48,40),(42,44)); a=ag((475,X),V); xr=lambda y:V[0]+(y-V[1])*(475-V[0])/(X-V[1]); L['y']=Z([q,ol((xr(64)-40,64),(xr(64),64),(xr(-104),-104,a),(92,-216,180),(-16,-122,108,-62),(98,-216+u+2,-2),(xr(-92)-40,-92,a+180))])      # 꼬리는 가는 사선이 그대로 뻗어 내려가 굽은 것이다
    L['z']=zed(424,X,114,u,96,104)
    # g: 위는 작은 고리, 오른쪽에 돋은 귀, 아래는 눕힌 고리
    q=Z([oh(22,146,360,X+o,76,u),claw((286,446),-32,(332,388),-62,(468,X+20),16,(.5,.4)),ol((104,196),(38,98,-90),(92,8,-38,216),(-8,-122,-90),(206,-224,0),(450,-66,90),(302,72,180),(176,80,176),(114,120,90),(158,172)),]); L['g']=cut(q,ol((114,8,222),(62,-118,-90),(214,-224+u,0),(376,-74,90),(276,0,176),(114,8,170,None)))
    # ── 숫자
    L['0']=oh(0,-O,532,C+O,89,t); L['1']=ol((116,C-168,90),(6,C-92,172,0),(116+99,C,40,None),*ft((116,0),(116+99,0),90,-90,62,66))
    L['2']=Z([ol((46,C-196,None,95),(26,C+4,112,-58),(98,C-44,-40,33),(262,C+O,0),(492,520,-90),(118,t,220,None),(118,0),(0,0,None,44),(393,516,90),(250,C+O-t-2,180),(46,C-196,262,None)),arm(100,522,0,142,1)])
    L['3']=ol((52,C-176,None,95),(34,C+4,112,-58),(100,C-42,-40,33),(250,C+O,0),(454,540,-90),(302,382,196,-6),(498,196,-90),(236,-O,180),(0,118,120,-44),(224,t-O,-2),(397,196,90),(222,346,178),(122,366,170,-6),(218,388,3),(357,542,90),(240,C+O-t-2,180),(52,C-176,262,None))
    L['4']=Z([st(322,420,C,322,420,0,(0,0),(54,58)),poly((334,C),(290,C),(-30,164),(60,164),(43,164+t),(322,669),(334,669)),arm(60,536,164+t/2,48,0),rect(0,164,340,164+t)])
    L['5']=Z([arm(108,460,C,86,-1),ol((92,C),(136,C),(114,384,None,38),(268,440,0),(504,214,-90),(230,-O,180),(0,118,120,-44),(218,t-O,-2),(402,208,90),(242,440-t-3,180),(66,320,216,None))])
    q=Z([ol((0,236,90),(330,C+O-1,8),(480,C-56,-42,150),(332,C-31,188),(101,290,-97),(60,232),(0,232)),oh(0,-O,510,446,90,t),ol((255,-O,180),1.06,(0,240,90),(46,240,-90),(255,20,0))]); L['6']=q; L['9']=half(q,510,C)
    L['7']=Z([fx(arm(200,500,C,128,-1),500),ol((290,C-t),(290,C),(500,C),(500,C-10,-100),(146,-8,238,62),(388,C-t,58,None))]); L['8']=Z([oh(28,342,476,C+O,81,t),oh(0,-O,504,382,89,t)]); TH=t
    for c in '0123456789': L[c]=(L[c],16 if c=='1' else 11,16 if c=='1' else 11)      # 숫자는 폭이 좁고 키가 커서 조금 성기게
    # ── 부호. 점은 ㅇ의 눈을 채운 씨앗, 줄은 양끝이 바늘
    M_=H.Y0+H.H/2; T_,B_=H.Y0+H.H,H.Y0; DY=300
    def dash(w,y,k=40,q=None):
        """가로 가지에서 맺음을 뺀 줄. 두 끝이 한글 가로획의 들머리와 같은 바늘이고 반 바퀴 돌려도 같다"""
        q=min(70,w*.2) if q is None else q; t=k/2; T,B=y+t,y-t; return shape(('M',(0,y+t*.55)),('C',(q*.35,y+t*.8),(q*.8,T),(q*1.5,T)),('L',(w-q*1.9,T)),('C',(w-q*1.1,T),(w-q*.4,y+t*.35),(w,y-t*.55)),('C',(w-q*.35,y-t*.8),(w-q*.8,B),(w-q*1.5,B)),('L',(q*1.9,B)),('C',(q*1.1,B),(q*.4,y-t*.35),(0,y+t*.55)))
    def nd(p,q,k): a=math.radians(ag(p,q)); return dash(math.dist(p,q),0,k,80).transform(math.cos(a),math.sin(a),-math.sin(a),math.cos(a),*p)      # 비스듬히 선 같은 줄
    def tail(x,y): return Z([seed(x+62,y),ol((x+122,y+70,-92),(x+6,y-126,216,34),(x+66,y+8,84),(x+66,y+70))])      # 쉼표
    dot=lambda c,y:seed(c,y); L['.']=seed(62,-8); L[',']=tail(0,-8); L[':']=Z([seed(62,-8),seed(62,X-120)]); L[';']=Z([tail(0,-8),seed(62,X-120)]); L['·']=seed(62,M_-65); L['•']=seed(100,M_-104,200,208); L['…']=Z([seed(62+x,-8) for x in(0,250,500)])
    q1=ol(*hd((0,C),(72,C),88,-92,18,0),(38,C-262,-94,94)); L["'"]=q1; L['"']=Z([q1,mv(q1,150)]); q2=mv(tail(0,0),0,C-130); q3=half(q2,124,2*C-130); L['’']=q2; L['‘']=q3; L['”']=Z([q2,mv(q2,186)]); L['“']=Z([q3,mv(q3,186)])
    L['`']=ol((0,C-10,None,12),(84,C+4,-28),(186,C-156,-58,134),(66,C-76,152),(0,C-10,112,None))
    L['!']=Z([ol(*hd((0,C),(104,C),88,-92,44,0),(56,196,-95,95)),seed(58,-8)])
    L['?']=Z([ol((40,C-190,None,95),(20,C+4,112,-58),(90,C-44,-40,33),(232,C+O,0),(442,528,-90),(290,340,-134),(226,190,-98,94),(236,318,58),(342,522,90),(222,C+O-t-2,180),(40,C-190,262,None)),seed(230,-8)])
    L['-']=dash(300,DY-30,50); L['–']=dash(500,DY,46); L['—']=dash(900,DY,46); L['_']=rect(0,-154,520,-114)
    tilde=lambda y:ol((0,y-66,None,66),(140,y+66,0),(262,y+24,-32),(362,y-14,0),(500,y+66,64,246),(360,y-66,180),(238,y-24,148),(138,y+14,180),(0,y-66,244,None)); L['~']=tilde(DY)
    L['/']=nd((0,B_),(360,T_),46); L['\\']=fx(L['/'],360); L['|']=nd((26,B_-20),(26,T_+20),46)
    L['(']=ol((196,T_,None,214),(0,M_,-90),(196,B_,-34,142),(70,M_,90),(196,T_,38,None)); L[')']=fx(L['('],196)
    L['[']=Z([rect(0,B_,52,T_),arm(52,208,T_,58,-1),arm(52,214,B_,66,1)]); L[']']=fx(L['['],210)
    up=ol((230,T_,None,190),(92,T_-150,-90),(92,M_+120,-90),(0,M_,220,None),(60,M_),(146,M_+110,90),(146,T_-160,90),(230,T_,24,None)); L['{']=Z([up,up.transform(1,0,0,-1,0,2*M_)]); L['}']=fx(L['{'],230)
    m=C/2-20; plus=Z([dash(500,m,48),dash(500,0,48).transform(0,1,-1,0,250,m-250)]); L['+']=plus; L['=']=Z([dash(500,m+84,48),dash(500,m-84,48)]); L['±']=Z([mv(plus,0,70),dash(500,m-250,48)]); L['÷']=Z([dash(500,m,48),seed(250,m+92),seed(250,m-222)])
    d=dash(560,0,50); L['×']=Z([d.transform(.7071,.7071,-.7071,.7071,250-198,m-198),d.transform(.7071,-.7071,.7071,.7071,250-198,m+198)])
    def ang(w,h,y,k):
        """꺾쇠. 귀에서 가장 굵고 두 끝으로 갈수록 바늘이 된다"""
        P,Q=(w,y+h/2),(w,y-h/2); a=ag((0,y),P); d=ag(P,(k,y))%360-a-180; i,j=a+180+d*.45,a+180+d*1.6; return ol((0,y,None,a-1),(*P,a+1,i),(k,y,j,180-j),(*Q,180-i,179-a),(0,y,181-a,None))
    L['<']=ang(430,470,m,92); L['>']=fx(L['<'],430); L['‹']=ang(190,330,DY-20,72); L['›']=fx(L['‹'],190); L['«']=Z([L['‹'],mv(L['‹'],170)]); L['»']=fx(L['«'],360); L['〈']=ang(230,T_-B_,M_,64); L['〉']=fx(L['〈'],230); L['《']=Z([L['〈'],mv(L['〈'],150)]); L['》']=fx(L['《'],380)
    L['^']=mv(ang(230,380,0,76).transform(0,-1,1,0,190,0),0,C)
    L['#']=Z([nd((126,-20),(186,C+20),62),nd((334,-20),(394,C+20),62),dash(520,466,44),dash(520,232,44)])
    ob=lambda x,y,w=266,h=358,a=61,b=32:oh(x,y,x+w,y+h,a,b); L['%']=Z([ob(0,C-345),ob(420,-O),nd((118,-30),(566,C+30),44)])
    W_=lambda *k:(lambda u:next(a[1]+(b[1]-a[1])*(lambda z:z*z*(3-2*z))((u-a[0])/(b[0]-a[0])) for a,b in zip(k,k[1:]) if a[0]<=u<=b[0]+1e-9))      # 자리마다의 굵기를 매끈하게 잇는다
    L['&']=Z([ol((144,560,-90),(252,362,-55),(480,112,-45),(756,-6,-10,168),(560,142,134),(322,424,126),(230,566,90),(230,572),(144,572)),st(606,636,400,470,500,120,(50,46),(0,0)),
        ol((144,560,90),(268,C+O,0),(394,586,-90),(326,428,231),(222,342,217),(110,190,-90),(258,24,0),(470,120,44,None),(500,120,None,225),(236,-O,180),(0,180,90),(190,360,28),(296,452,52),(328,586,90),(266,C-t+8,180),(230,560,-90))])
    L['$']=Z([mv(ess(496,C+2*O,90,t-3,94),4,-O),nd((256,-106),(256,C+106),42)]); L['₩']=Z([L['W'],mv(dash(1022,340,42),-50)]); L['¥']=Z([L['Y'],mv(dash(500,300,41),52),mv(dash(500,186,41),52)]); L['€']=Z([mv(L['C'],60),dash(470,408,41),dash(440,292,41)])
    L['£']=Z([ol((0,0,None,34),(134,250,90),(116,500,90),(330,C+O,0),(476,C-60,-36,40),(500,C+6,56,250),(480,C-190,266,98),(334,C+O-t-2,180),(220,520,-90),(232,270,-90),(116,30,214,None),(116,0)),mv(dash(360,338,36),10),arm(90,524,0,138,1)])
    q=ol((296,552,-86,84),(310,634,96),(186,739,180),(14,606,-90),(178,420,-36),(274,306,-90),(186,198,206,14),(346,318,90),(200,468,144),(82,612,90),(186,712,0),(281,622,-79)); L['§']=Z([q,half(q,352,2*M_-10)])
    rim=lambda q,k=40:cut(ov(0,0,q,q),ov(k,k*.8,q-k,q-k*.8)); L['©']=mv(Z([rim(760),mv(cee(350,400,66,26),208,180)]),0,-30)
    sr=cut(Z([st(0,64,390,0,64,0,(30,0),(28,30)),ol((56,174),(56,390),(150,390,0),(300,284,-90),(150,174,180)),claw((236,206),205,(116,176),180,(356,-2),-50)]),ol((64,364,None,0),(236,286,-90),(180,200,222,172),(64,240,90))); L['®']=mv(Z([rim(760),mv(sr,226,186)]),0,-30); sp=cut(Z([st(0,64,390,0,64,0,(30,0),(28,30)),ol((56,174),(56,390),(150,390,0),(300,284,-90),(150,174,180))]),ol((64,364,None,0),(236,286,-90),(180,200,222,172),(64,240,90))); L['℗']=mv(Z([rim(760),mv(sp,240,186)]),0,-30)
    tm=Z([st(120,176,322,120,176,0,(0,0),(24,26)),arm(140,292,330,56,-1,24),fx(arm(140,292,330,56,-1,24),296),mv(Z([vee(0,60,262,284,330,(166,-4),(28,0),(0,0)),st(22,44,300,16,38,0,(0,0),(22,22)),st(268,324,330,268,324,0,(0,24),(24,26))]),370)]); L['™']=mv(tm,0,C-330)
    L['°']=oh(0,C-256,262,C+6,58,26); L['。']=oh(0,-46,250,196,54,26); L['、']=ol((0,190,None,-28),(182,40,-84),(150,-40,230,112),(92,66,130),(0,190,148,None))
    # @: 가는 고리 속의 a
    q=ol((560,200,130,-50),(676,146,0),(816,360,90),(430,731,180),(-4,284,-90),(424,-166,0),(710,-54,50,222),(430,-137,180),(52,284,90),(430,702,0),(766,372,-90),(676,174,180)); k=.70; ia=L['a'].transform(k,0,0,k,246,150); L['@']=Z([q,ia])
    # ── 도형과 화살표. 변은 안으로 살짝 휘고 귀는 가시처럼 뾰족하다
    def conc(P,e):
        """여러모꼴의 변을 e만큼 안으로 휜다(시계 반대 방향)"""
        o=[('M',P[0])]
        for a,b in zip(P,P[1:]+P[:1]): u=unit(sub(b,a)); n=(-u[1],u[0]); o.append(('C',add(lerp(a,b,.33),n,e*4/3),add(lerp(a,b,.67),n,e*4/3),b))
        return shape(*o)
    sq=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; w=760; y0=M_-w/2; L['●']=ov(0,y0,w,y0+w); L['○']=cut(ov(0,y0,w,y0+w),eye(0,y0,w,y0+w,54,34,17,0)); w=740; y0=M_-w/2; bx=conc(sq(0,y0,w,y0+w),16); L['■']=bx; L['□']=cut(bx,H.eye(62,y0+48,w-62,y0+w-48,.16))
    w=840; q=740; y0=M_-q/2; tr=lambda i=0:[(i*1.75,y0+i),(w-i*1.75,y0+i),(w/2,y0+q-i*2.0)]; L['▲']=conc(tr(),18); L['△']=cut(L['▲'],conc(tr(54),12)); vf=lambda p:p.transform(1,0,0,-1,0,2*M_); L['▼']=vf(L['▲']); L['▽']=vf(L['△'])
    di=lambda r:[(400,M_-r),(400+r,M_),(400,M_+r),(400-r,M_)]; L['◆']=conc(di(400),26); L['◇']=cut(L['◆'],conc(di(400-76),20))
    def stt(R,r,e): return conc([(450+(R if i%2==0 else r)*math.cos(math.radians(90+36*i)),M_-24+(R if i%2==0 else r)*math.sin(math.radians(90+36*i))) for i in range(10)],e)
    L['*']=mv(conc([((158 if i%2==0 else 40)*math.cos(math.radians(90+30*i)),(158 if i%2==0 else 40)*math.sin(math.radians(90+30*i))) for i in range(12)],5),0,C-140); L['★']=stt(470,190,14); L['☆']=cut(L['★'],stt(470-140,190-54,8))
    hh=ol((390,M_-390,None,128),(0,M_+150,90),(200,M_+340,0),(390,M_+190,-66,None)); L['♥']=Z([hh,fx(hh,780),rect(388,M_-300,392,M_+180)])
    ar=Z([dash(800,M_,42),ol((860,M_,None,166),(560,M_+190,128,-52),(628,M_,-90),(560,M_-190,232,52),(860,M_,14,None))]); L['→']=ar; L['←']=fx(ar,860); L['↑']=ar.transform(0,1,-1,0,M_+190,M_-430); L['↓']=vf(L['↑'])
    d=dash(860,0,48); L['※']=Z([d.transform(.7071,.7071,-.7071,.7071,400-304,M_-304),d.transform(.7071,-.7071,.7071,.7071,400-304,M_+304)]+[seed(400+x,M_-65+y) for x,y in((0,262),(0,-262),(262,0),(-262,0))])
    # ── 낫표와 꺾쇠표. 글자 높이에 맞춘다
    def nook(x,y,w,h,a,b): return shape(('M',(x,y)),('L',(x+w,y)),('C',(x+w-60,y-b*.55),(x+w-110,y-b),(x+w-170,y-b)),('L',(x+a,y-b)),('L',(x+a,y-h+190)),('C',(x+a,y-h+120),(x+a*.55,y-h+60),(x,y-h)))      # 두 끝이 바깥 변에서 바늘로 끝나는 ㄱ자
    p=nook(0,T_,360,500,54,36); L['「']=p; L['」']=half(p,360,T_+B_); p=Z([nook(0,T_,420,520,30,28),nook(70,T_-70,350,430,40,30)]); L['『']=p; L['』']=half(p,420,T_+B_)
    L['【']=ol((0,B_),(0,T_),(290,T_,None,190),1.18,(74,M_,-90),1.18,(290,B_,-10,None)); L['】']=fx(L['【'],290)      # 가장 굵은 데가 ㅏ의 기둥과 같도록 안쪽을 깊이 판다
    L['〔']=ol((0,T_-190),(216,T_,None,230),(50,T_-250,-90),(50,B_+250,-90),(216,B_,-50,None),(0,B_+190)); L['〕']=fx(L['〔'],216)
    # ── 이어 붙이면 이음매가 남는 글자는 따로 그린다: 로마자 확장, 그리스 글자, 셈 기호
    def more():
        M={}; e6=lambda w=510:Z([ol((0,236,90),(330,C+O-1,8),(480,C-56,-42,150),(332,C-31,188),(101,290,-97),(60,232),(0,232)),ol((255,-O,180),1.06,(0,240,90),(46,240,-90),(255,20,0))]).transform(-1,0,0,1,w,0)
        def bow(x1,tv=102): return ol((s-8,376,None,48),(s+(x1-s)*.52,X+o,0),(x1,X/2,-90),(s+(x1-s)*.42,-o,180),(s-20,34,150,None),(s-20,376)),ol((s,348,None,50),(s+(x1-s)*.40,X+o-u*1.3,0),(x1-tv,X/2+6,-90),(s+(x1-tv-s)*.62,u-o,222,172),(s,u+74,90))      # p의 배와 속
        def ee(d): return ol((d,X/2-6,90),(d+244,X+o,0),(d+458,272,-90,None),(d+458,256),(d+101,256),(d+101,X/2-14,-90),(d+290,u+1,-7),(d+450,132,50,231),(d+246,-o,180)),ol((d+104,256+u,None,86),(d+196,X-27,48,-10),(d+356,338,-90),(d+353,256+u,None,None))      # e의 겉과 속
        M['ß']=ol((0,528,90),(206,A_+o,0),(402,570,-90),(292,404,196,-6),(478,198,-90),(296,-o,180),(152,82,122,-42),(288,u-o+2,0),(380,198,90),(242,366,178),(170,385,170,-6),(238,406,3),(309,570,90),(204,A_+o-u-2,180),(s,540,-90),*ft((0,0),(s,0),90,-90,42,30))
        M['ẞ']=ol((0,474,90),(242,C+O,0),(474,538,-90),(338,384,196,-6),(564,196,-90),(344,-O,180),(178,104,122,-42),(336,t-O+1,0),(453,196,90),(288,344,178),(202,366,170,-6),(284,388,3),(371,538,90),(240,C+O-t-2,180),(S,484,-90),*ft((0,0),(S,0),90,-90,52,34))
        d=322; E_=lambda d:[arm(d+S,d+476,C,118,-1),arm(d+S,d+398,362,62,0),arm(d+S,d+514,0,132,1,f=26)]
        M['Æ']=Z([st(d-28,d+22,C,58,104,0,(54,0),(50,50)),rect(152,206,d+6,206+t),st(d,d+S,C,d,d+S,0,(0,0),(46,0))]+E_(d))
        d=334; M['Œ']=Z([cut(ol((0,C/2,90),(d*.86,C+7,0),(d+40,C-2,-6,None),(d+40,2,None,186),(d*.86,-7,180)),ol((d,C-t+4,None,180),(d*.62,C-t*1.3,186,222),(103,C*.51,-90),(d*.90,t-6,0),(d,t-4,3,None))),st(d,d+S,C,d,d+S,0,(0,0),(0,0))]+E_(d))
        x0,x1=299,396; p,i=ee(x0-2); M['æ']=cut(Z([ol((44,X-138,None,95),(24,X+5,113,-58),(80,X-28,-38,34),(206,X+o,0),(x1,330,-90),(x1,200),(x0,200),(x0,330,90),(200,X+o-u-2,180),(44,X-138,262,None)),ol((x0+6,300,None,195),(0,122,-90),(140,-o,0),(x0+54,124,50,None),(x0+54,300)),p]),ol((x0,300-u,None,195),(97,128,-90),(168,38,-4),(x0,100,50,None)),i)
        p,i=ee(354); M['œ']=cut(Z([ov(0,-o,452,X+o),p]),eye(0,-o,452,X+o,93,u,16,25,.65),i)
        M['Ø']=Z([L['O'],nd((110,-42),(612,C+42),38)]); M['ø']=Z([L['o'],nd((58,-42),(436,X+42),34)])
        p,i=bowl(S,150,558,C-132,(C+18)/2,107,t,f=.36); M['Þ']=cut(Z([st(0,S,C,0,S,0,(60,46),(52,58)),p]),i); p,i=bow(488); M['þ']=cut(Z([st(0,s,A_,0,s,-206,(54,0),(42,46)),p]),i)
        M['Ð']=Z([L['D'],mv(dash(300,352,t),-86)])
        M['ð']=Z([oh(0,-o,490,X-12,93,u),ol((490,224,90),(352,574,130),(96,A_-2,168,-20),(284,580,-46),(396,270,-88),(396,224)),nd((186,544),(452,660),36)])
        M['∂']=Z([e6(),oh(0,-O,510,446,90,t)])
        M['δ']=Z([oh(0,-o,490,X-12,93,u),ol((490,224,90),(424,374,131),(214,612,90),(290,A_+o-u-3,0),(438,A_-86,-62,113),(270,A_+o,180),(116,606,-90),(206,450,-40,None),(300,430,-20),(406,350,-58),(448,224,-90,None))])
        # 그리스 작은 글자
        p,i=bow(488); M['α']=cut(Z([half(p,488,X),ol(*hd((488-s,X),(488,X),90,-90,0,30),(488,150,-90),(546,u+2,0),(626,116,58,240),(520,-o,180),(488-s,124,90))]),half(i,488,X))
        M['β']=cut(ol((0,528,90),(206,A_+o,0),(402,574,-90),(296,406,196,-6),(482,200,-90),(270,-o,180),(s,30,150,None),*ft((0,-206),(s,-206),90,-90,42,46)),ol((s,540,90),(204,A_+o-u-2,0),(309,574,-90),(238,410,183),(168,388,201,-20),(240,367,-3),(383,204,-90),(312,u-o+6,222,174),(s,u+72,90)))
        M['γ']=wye(0,105,434,475,X,198,295,92,-206,(48,40),(42,44),(46,50))
        M['ε']=fx(ol((46,X-112,None,95),(28,X+5,112,-58),(84,X-28,-40,33),(200,X+o,0),(362,356,-90),(246,254,196,-6),(392,130,-90),(190,-o,180),(0,96,120,-44),(182,u-o+2,-2),(300,130,90),(180,222,178),(98,240,170,-6),(176,258,3),(276,354,90),(192,X+o-u-2,180),(46,X-112,262,None)),392)
        tl=[(346,8,-20),(404,-66,-90),(262,-206,226,48),(306,-88,74),(236,-o-2,178)]      # 바닥에서 오른쪽으로 돌아 아래로 떨어지는 꼬리(ζ ξ ς)
        M['ζ']=Z([fx(arm(100,400,A_,92,-1,u+3),430),ol((0,206,90),(268,A_-u-2,48,None),(300,A_),(430,A_),(430,A_-6,None,220),(98,214,-90),(222,46,-8),*tl)])
        M['ξ']=ol((0,196,90),(216,398,16,None),(200,412),(54,560,90),(256,A_+o,0),(362,A_-34,-34,38),(404,A_+6,58,250),(396,A_-116,266,96),(276,A_+o-u-2,180),(148,566,-90),(262,434,-4),(352,412,-14,190),(262,392,176),(98,208,-90),(222,46,-8),*tl)
        M['η']=Z([st(0,s,X,0,s,0,(50,0),(42,42)),arch(s,n_,None,F=ft((n_-s,-206),(n_,-206),90,-90,42,46))])
        M['μ']=Z([st(0,s,X,0,s,-206,(50,0),(42,42)),L['u']])
        lg=lambda x,y:ol((x,y),(x+s,y),(x+s,140,-90),(x+s+60,u+3,0),(x+s+138,120,58,240),(x+134,-o,180),(x,122,90))      # 끝이 바늘로 치켜든 다리
        M['π']=Z([st(82,82+s,X-20,82,82+s,0,(0,0),(42,42)),lg(330,X-20),dash(560,X-24,46)]); M['τ']=Z([lg(150,X-20),dash(420,X-24,46)])
        M['σ']=Z([oh(0,-o,488,X-2,93,u),ol((230,X-u-3),(230,X-2),(438,X-2,0),(566,X+52,74,250),(498,X-u-3,180))])
        M['ς']=ol((0,226,90),(238,X+o,0),(346,X-22,-34,38),(384,X+14,58,250),(374,X-112,267,97),(254,X+o-u-2,180),(170,X-34,190,224),(99,240,-90),(222,46,-8),*tl)
        M['υ']=ol(*hd((0,X),(s,X),90,-90,50,0),(s,178,-90),(246,u-o+1,0),(379,262,90),(330,X-34,116),(300,X+6,122,-22),(476,252,-90),(236,-o,180),(0,176,90))
        w_=ol((0,206,90),(150,X+8,38,214),(97,212,-90),(196,u-o+1,0),(278,140,82),(300,330,92,-88),(338,140,-82),(440,u-o+1,0),(529,226,90),(476,X+8,146,-38),(626,226,-90),(452,-o,180),(308,64,122,238),(178,-o,180)); M['ω']=w_
        # 그리스 큰 글자와 셈 기호
        M['Γ']=Z([st(0,S,C,0,S,0,(60,0),(52,58)),arm(S,482,C,118,-1)]); M['Δ']=cut(poly((0,0),(668,0),(328,C+18)),poly((66,t+3),(536,t+3),(296,C-118)))
        M['Π']=Z([st(0,S,C,0,S,0,(60,0),(50,50)),st(478,478+S,C,478,478+S,0,(0,50),(50,56)),rect(S-10,C-t,488,C)])
        def sig(w,h,y=0):
            """왼쪽 귀 둘이 닫힌 ∑. 굵은 사선이 내려오고 가는 사선이 돌아간다"""
            V=(w*.70,h*.505); l=(V[0]-128,V[1]); k=meet((0,h),sub(V,(128,h)),(0,t*.7),sub(V,(58,t))); return mv(Z([poly((0,h),(130,h),V,(66,t),(66,0),(0,0),(0,t*.7),k),arm(90,w,h,118,-1),arm(50,w+18,0,132,1)]),0,y)
        M['Σ']=sig(530,C); M['∑']=sig(566,C+120,-60); p=M['Π']; M['∏']=mv(p.transform(1.05,0,0,(C+120)/C,0,0),0,-60)
        M['Ω']=Z([cut(cut(ol((246,18,None,142),(22,396,90),(362,C+O,0),(702,396,-90),(478,18,218,None)),ol((282,18,None,146),(130,410,90),(296,C+O-t-6,34,-14),(594,396,-90),(442,18,214,None))),rect(-9,-99,900,18)),arm(446,720,0,88,1),fx(arm(446,720,0,88,1),724)])
        M['√']=Z([ol((0,338,None,20),(142,392,None,None),(268,122),(520,C+52),(800,C+52,0),(884,C+30,-20,186),(800,C+52-t-3,180),(552,C+52-t-3),(257,-54),(84,330),(0,338,190,None))])
        # ℓ: 왼쪽 바늘로 들어와 한 바퀴 감고, 굵은 기둥으로 내려와 오른쪽 바늘로 나간다. 속은 ㅇ의 눈처럼 위가 둥글고 아래가 뾰족하다
        p=Z([ol((238,A_+o,180),(60,A_-196,-90),(60,150,-90),(204,-o,0),(392,166,60,236),(224,u-o+3,180),(60+s,168,90),(60+s,A_-190,90),(238,A_+o-u,0)),ol((236,A_+o-u,None,0),(300,A_-148,-90),(0,150,232,38),(300+u+13,A_-156,90),(236,A_+o,180,None))])
        M['ℓ']=p.transform(1,0,.10,1,0,0); M['µ']=M['μ']
        return M
    L.update(more())
    # ── 그림 글자. 선은 바늘로 들어오는 가지, 끝은 가시, 덩이는 ㅇ의 눈을 채운 씨앗이다
    def pics():
        M={}; m=M_;
        def tick(P,I,V,E): return ol((*P,152,-14),(*I,-58,37),(*E,53,243),(*V,217,118))      # 짧은 가지가 꺾이면서 긴 가시로 자란다
        M['✓']=tick((0,m+34),(262,m-138),(250,m-256),(740,m+396)); M['✔']=tick((0,m+62),(290,m-110),(272,m-362),(800,m+426))
        t=tick((168,m+66),(398,m-92),(384,m-262),(872,m+470)); M['☑']=Z([cut(mv(L['□'].transform(.96,0,0,.96,0,m*.04),0,-40),poly((372,m-60),(980,m+720),(980,m+410),(480,m-230))),t])
        # 음표: 씨앗 머리, 부리 달린 기둥, 가시로 휘는 꼬리
        T,B,w=m+446,m-300,64; pole=lambda x,b=54:ol(*hd((x-w,T),(x,T),90,-90,b,0),(x,B),(x-w,B)); hd_=lambda x:ol((x-262,B-92,172,104),(x-128,B+94,12),(x,B+4,-90),(x-126,B-118,186))
        M['♩']=Z([hd_(270),pole(270)])
        M['♪']=Z([hd_(270),pole(270),ol((262,T-4),(270,T-4,None,-80),(504,m+72,-84),(434,m-116,236,74),(396,m+106,118),(270,m+190,160,None),(262,m+190))])
        M['♬']=Z([hd_(270),hd_(692),ol(*hd((206,T),(270,T),90,-90,54,0),(270,B),(206,B)),rect(628,B,692,T-30),ol((206,T-96),(262,T-12),(270,T,None,2),(560,T+16,5),(706,T+108,50,-84),(692,T-20,-90,None),(692,T-66)),poly((206,T-216),(692,T-186),(692,T-122),(206,T-152))])
        M['♫']=Z([hd_(270),hd_(692),ol(*hd((206,T),(270,T),90,-90,54,0),(270,B),(206,B)),rect(628,B,692,T-30),ol((206,T-96),(262,T-12),(270,T,None,2),(560,T+16,5),(706,T+108,50,-84),(692,T-20,-90,None),(692,T-66))])
        M['♭']=Z([st(0,62,T,0,62,m-330,(50,0),(0,0)),cut(ol((0,m-392),(0,m-60),(62,m-30,None,60),(192,m+58,0),(334,m-78,-90),(0,m-410,214,None)),ol((62,m-104,None,78),(146,m+4,0),(226,m-86,-90),(62,m-300,222,None)))])
        # 전화기: 들어 올린 손잡이와 종 모양 몸통. 숫자판은 ㅇ의 속
        def grip(d=0): return ol((d*1.1,m+118+d*1.5,None,82),(150+d*.3,m+400-d,34),(430,m+440-d,0),(710-d*.3,m+400-d,-34),(860-d*1.1,m+118+d*1.5,-82,None),(664+d*.9,m+136+d,None,96),(588+d*.5,m+266+d,180),(272-d*.5,m+266+d,180),(196-d*.9,m+136+d,-96,None))
        def bell(d=0): return ol((58+d*1.8,m-430+d,None,62),(262+d*.8,m+206-d,78,None),(598-d*.8,m+206-d,None,-78),(802-d*1.8,m-430+d,-62,None))
        M['☎']=Z([grip(),cut(bell(),eye(306,m-250,554,m-2,0,0,17,30)),eye(382,m-174,478,m-78,0,0,17,30)])
        M['☏']=Z([cut(grip(),grip(46)),cut(bell(),bell(48)),cut(ov(314,m-232,546,m-6),eye(314,m-232,546,m-6,50,40,17,27))])
        # 김 세 줄기와 대접
        fume=lambda x,y,h:ol((x-10,y,None,58),(x+16,y+h*.30,96),(x-34,y+h*.62,92),(x+22,y+h,58,232),(x+30,y+h*.64,-92),(x+78,y+h*.32,-88),(x-10,y,226,None))
        M['♨']=Z([ol((0,m+66,116,-92),(420,m-432,0),(840,m+66,92,244),(420,m-322,180)),fume(176,m-150,520),fume(390,m-190,640),fume(604,m-150,520)])
        # 봉투
        w,h=860,600; y0=m-h/2; M['✉']=Z([cut(conc(sq(0,y0,w,y0+h),14),H.eye(58,y0+46,w-58,y0+h-46,.12)),ol((20,y0+h-20),(74,y0+h-20,None,-38),(430,y0+252,-32,32),(w-74,y0+h-20,38,None),(w-20,y0+h-20),(w-20,y0+h-60,None,220),(430,y0+184,212,148),(20,y0+h-60,140,None))])
        # 손: 검지는 가시, 접은 손가락 사이는 가는 바늘
        hand=ol((176,m-250),(176,m+130,None,64),(330,m+250,38,None),(404,m+368,58,-72),(410,m+190,-96,None),(560,m+178),(700,m+176,-3),(900,m+118,-22,196),(690,m+66,182,None),(572,m+63),(330,m+57),(572,m+45,None,-12),(618,m+0,-90),(566,m-46,188,None),(350,m-50),(564,m-64,None,-12),(606,m-106,-90),(554,m-150,188,None),(358,m-154),(550,m-168,None,-12),(586,m-214,-90),(520,m-262,180),(330,m-262,180))
        p=Z([hand,conc(sq(0,m-300,128,m+190),12)]); M['☞']=p; M['☜']=fx(p,900)
        # 겹화살표: 두 줄이 화살촉의 오목한 뒤쪽에 박힌다
        hd2=ol((860,m,None,164),(540,m+226,126,-54),(622,m,-90),(540,m-226,234,54),(860,m,16,None)); two=lambda a,b:[mv(dash(b-a,m,42),a,z) for z in(62,-62)]
        cap=lambda p:cut(p,rect(640,-999,2999,2999)); M['⇒']=Z([hd2]+[cap(q) for q in two(0,900)]); M['⇐']=fx(M['⇒'],860); q=mv(hd2,120,0); M['⇔']=Z([q,fx(q,980)]+[rect(224,m+z-21,756,m+z+21) for z in(62,-62)])
        return M
    PICS=pics(); L.update(PICS)
    # ∝: ∞의 작은 고리에서 두 가지가 뻗어 가시로 빠진다
    y=270; L['∝']=(Z([oh(28,342,476,C+O,81,TH).transform(0,1,-1,0,C+O,18),shape(('M',(347,y+106)),('C',(379,y+190),(462,y+238),(656,y+252)),('C',(548,y+210),(414,y+140),(384,y-10)),('C',(414,y-140),(548,y-210),(656,y-252)),('C',(462,y-238),(379,y-190),(347,y-106)))]),46,30)
    # ── 글자 밑에 돋은 가시. Ç의 것은 왼쪽으로, Ą의 것은 오른쪽으로 감긴다
    hook_=ol((56,8,None,190),(21,-28,-72),(70,-104,-92),(-66,-190,198,24),(15,-112,89),(-58,8,172,None)); ced=lambda x,y=0,k=1:mv(hook_.transform(k,0,0,k,0,0),x,y); ogo=lambda x,y=0,k=1:mv(hook_.transform(-k,0,0,k,0,0),x,y)
    for a,c,f,x,y,k in(('Ç','C',ced,372,-5,1),('ç','c',ced,224,-5,.9),('Ş','S',ced,250,-5,1),('ş','s',ced,186,-5,.9),('Ţ','T',ced,311,5,1),('ţ','t',ced,200,-4,.9),('Ą','A',ogo,604,4,1),('ą','a',ogo,372,3,.9),('Ę','E',ogo,364,8,1),('ę','e',ogo,262,-2,.9),('Į','I',ogo,76,4,1),('į','i',ogo,70,3,.9),('Ų','U',ogo,322,-5,1),('ų','u',ogo,n_-26,3,.9)): L[a]=Z([L[c],f(x,y,k)])
    L['¸']=ced(62); L['˛']=ogo(62)
    # ── 글자사이. 큰 글자는 조금 성기게, 빗금과 골뱅이와 줄표는 옆 글자에 닿지 않게
    for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&ẞÆŒØÞÐΓΔΠΣΩÇŞŢĄĘĮŲ': L[c]=(L[c],7,7)
    L['?']=(L['?'],10,26)      # 열린 모양이라 저절로 잡힌 여백이 8뿐이다. ?? ?) y?가 붙지 않게 !만큼 띄운다
    for c,a in {'/':28,'\\':28,'@':14,'–':8,'—':8,'₩':24,'€':14,'¥':14,**{c:30 for c in '●○■□▲△▼▽◆◇★☆♥※→←↑↓'+''.join(PICS)}}.items(): L[c]=(L[c],a,a)
    return L
if __name__=='__main__':
    H=Thorn(); proof(H,[(330,'가시 돋은 명조'),(330,'장미 덩굴 옷'),(330,'뺑 흙 쐐 를'),(120,'다람쥐 헌 쳇바퀴에 타고파 흙값'),(56,'나는 오늘도 새로운 글꼴을 만들었다 활자의 회색조가 고르지')],TMP+'/f5.png')
