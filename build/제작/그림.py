"""1, 3, 7번의 그림 글자(✓ ♪ ☎ ♨ ✉ ☞). 그 벌의 붓, 줄, 띠로 그린다. fN.py의 extra가 먼저이고, 여기 것은 비어 있을 때만 들어간다"""
import math
import core
from pathops import Path,PathOp
from vec import op,orient,rect,ell
def J(*ps):
    ps=[p for p in ps if p is not None and len(list(p.segments))]; r=ps[0]
    for p in ps[1:]: r=op(r,p,PathOp.UNION)
    return orient(r)
def cut(p,*q):
    for x in q: p=op(p,x,PathOp.DIFFERENCE)
    return orient(p)
def pile(*ps):
    r=Path(); [p.draw(r.getPen()) for p in ps]; return r
def pics(s):
    G={}
    for f in({1:brush,3:wire,7:ribbon}.get(s.n),sexes,script):
        try: G.update(f(s) if f else {})
        except Exception as e: print('  그림 멈춤',s.n,f.__name__,repr(e)[:160])
    return G
def script(s):
    """ℓ. l과 갈리도록 한 번 감아 올린다. 2, 6번은 fN.py에 있다"""
    n,H,m=s.n,s.H,s.m; bb=lambda p:p.bounds
    def tall(c,k,A):
        """소문자 e의 윗몸을 위로 늘이고 눕힌다. 획의 굵기는 그대로다"""
        p=s.g(c); b=bb(p); D=A-b[3]; q=Path(); P=q.getPen(); f=lambda z:(z[0]+(z[1]+(D if z[1]>b[1]+(b[3]-b[1])*k else 0))*.16,z[1]+(D if z[1]>b[1]+(b[3]-b[1])*k else 0))
        for v,a in p.segments: getattr(P,{'endPath':'closePath'}.get(v,v))(*[f(z) for z in a])
        return orient(q)
    if n==1:
        H.fi=math.radians(H.deg); H.o=None; K=m.Pen(H,122,54); return {'ℓ':m.tidy(orient(core.union(K.on(m.trail((24,196,44,.72),(318,586,82),(226,752,188),(104,520,-95),(100,176,-88),(236,22,2),(402,176,62,.7))))),tiny=4)}
    if n==3: H.set(48,70); return {'ℓ':m.knit(H,[(-34,92),(300,486,'b',150),(300,766,'b',106),(88,766,'b',106),(88,16,'b',116),(300,16,'b',116),(366,146)])}
    if n==4:
        w=446; p=m.puff([[(0,790,2.1),(0,0,2.1),(w-30,0,1),(w-30,150,1),(206,150),(206,268),(w,452,1.9),(w,790,2.1)],[(196,430),(w-172,500),(w-172,640),(196,640)]],180,rnd=.34); return {'ℓ':orient(p.transform(1,0,.13,1,0,0))}
    if n==8: return {'ℓ':tall('e',.62,808)}
    if n==5:
        import f1; J1=f1.Brush(); J1.fi=math.radians(24); J1.o=None; K=f1.Pen(J1,88,34); return {'ℓ':f1.tidy(orient(core.union(K.on(f1.trail((14,176,46,.8),(312,560,80),(226,748,186),(112,520,-94),(106,170,-88),(222,2,2),(374,158,60,.8))))),tiny=4)}
    if n==7:
        T=100; g=H.g; q2=math.sqrt(.5); R=172; a=m.Loop(H,T,0,306,350,790,R=R); b=m.Loop(H,T,0,-8,360,790,R=R); c=a.c['BR']; p0=(c[0]+R*q2,c[1]-R*q2)
        return {'ℓ':pile(*a.band('TL','TR'),*a.band('TR','BR','B'),*[z for z in (op(q,rect(-999,-999,T+g,1999),PathOp.DIFFERENCE) for q in m.strips([['L',p0,(p0[0]-500,p0[1]-500)]],T,[(0,T)],('j',g/2),'|')) if len(list(z.contours))],*b.band('BL','TL','B'),*b.band(('b',372),'BL',ca='v'))}
    return {}
def sexes(s):
    """♀ ♂. 고리는 그 벌의 ㅇ에서, 자루와 가지는 그 벌의 획으로"""
    n,H,m=s.n,s.H,s.m; P=core.poly; bb=lambda p:p.bounds
    def fit(p,w,h,x,y): b=bb(p); return orient(p.transform(w/(b[2]-b[0]),0,0,h/(b[3]-b[1]),x-(b[0]+b[2])/2*w/(b[2]-b[0]),y-(b[1]+b[3])/2*h/(b[3]-b[1])))
    if n==1:
        H.fi=math.radians(H.deg); H.o=None; Q=m.Pen(H,116,60); K=m.Pen(H,116,58); U=lambda *q:m.tidy(orient(core.union([p for x in q for p in x])),tiny=4)
        return {'♀':U(Q.o(268,318,682,786),K.v(415,-92,352,a=0,b=5),K.h(276,690,104)),'♂':U(Q.o(74,-92,528,388),K.go((452,300),(752,664),k=.92),K.h(470,860,716),K.v(742,404,756,a=0,b=5))}
    if n==2:
        from 채움 import thick      # ㅇ은 이 크기에서 구멍이 막히므로 테가 얇은 ○를 줄여 가지만큼 굵힌다
        O=s.g('○'); a=thick(fit(O,412,402,475,562),24); b=thick(fit(O,456,442,290,142),24)
        return {'♀':J(a,P((410,-98),(546,-92),(538,400),(420,396)),P((262,60),(690,76),(684,200),(268,186))),'♂':J(b,P((430,300),(520,214),(800,640),(700,700)),P((512,632),(898,652),(904,790),(518,784),),P((762,376),(896,368),(904,790),(764,700)))}
    if n==5:
        ring=lambda x,y,r:fit(H.__class__().alone('ㅇ'),2*r,2*r,x,y)
        def arm(a,b,w=33,e=62,z=None):
            """가운데가 가늘고 양 끝이 가시처럼 벌어지는 막대"""
            L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L); z=e if z is None else z; q=lambda t,d:(a[0]+u[0]*t*L-u[1]*d,a[1]+u[1]*t*L+u[0]*d); return core.shape(('M',q(0,-e)),('C',q(.06,-w),q(.2,-w),q(.5,-w)),('C',q(.8,-w),q(.94,-w),q(1,-z)),q(1.0,z),('C',q(.94,w),q(.8,w),q(.5,w)),('C',q(.2,w),q(.06,w),q(0,e)))
        return {'♀':J(ring(475,560,226),arm((475,-96),(475,352),33,60),arm((286,120),(664,120),25,52)),'♂':J(ring(310,184,262),arm((470,344),(850,724),32,36,32),arm((540,754),(886,754),32,58,32),arm((850,404),(850,786),36,62,36))}
    if n==6:
        ring=lambda x,y,r:fit(s.g('○'),2*r,2*r,x,y); g=25; R=lambda *a:rect(*a)
        return {'♀':pile(ring(485,560,232),R(425,-104,545,560-232-g),R(262,40,425-g,152),R(545+g,40,708,152)),'♂':pile(ring(318,162,262),cut(P((482,404),(560,326),(760,526),(760,682)),ell(318,162,262+g,262+g)),R(520,684,760,808),cut(R(785,400,905,808),R(0,0,1,1)))}
    if n==7:
        F,B,g=H.F,H.B,H.g; T=104; W=lambda *z:pile(*[p for x in z for p in x]); ring=lambda x,y,r:H.ring(x-r,y-r,x+r,y+r,T); q=[('L',(240,120),(1000,880))]; b=[]
        for a in m.strips([['L',(240-T*.35,120+T*.35),(1000-T*.35,880+T*.35)]],T,[(0,T)],'|','|'): b=[cut(a,ell(310,162,260+g*1.6,260+g*1.6),rect(-99,780-T-g,1999,1999),rect(880-T-g,-999,1999,1999))]
        return {'♀':W(ring(475,556,234),B(475-T/2,-98,475+T/2,556-234-g),[F(250,40,475-T/2-g,40+T,'v','|'),F(475+T/2+g,40,700,40+T,'|','v')]),'♂':W(ring(310,162,260),b,[F(500,790-T,890,790,'v','T')],B(890-T,380,890,790-T-g,'v','|'))}
    if n==8:
        w=71; o=core.Path(); max(s.g('0').contours,key=lambda c:abs(c.area)).draw(o.getPen()); ring=lambda W,Hh,x,y:cut(fit(o,W,Hh,x,y),fit(o,W-2*w,Hh-2*w+10,x,y)); return {'♀':J(ring(262,430,205,626),rect(205-w/2,-124,205+w/2,430),rect(70,110,340,110+62)),'♂':J(ring(262,520,158,136),P((196,380),(262,380),(352,730),(286,730)),rect(150,778,383,844),rect(383-w,520,383,844))}
    return {}
# ───── 1 귀얄체: 납작붓 하나를 15도로 쥐고. 점은 눌러 찍고, 가로는 얇고 세로는 굵다
def brush(s):
    m,H=s.m,s.H; H.fi=math.radians(H.deg); H.o=None; T=m.trail; Pen=lambda a,b:m.Pen(H,a,b); G={}
    def U(*q): return m.tidy(orient(core.union([p for x in q for p in x])),tiny=4)
    P,L=Pen(158,59),Pen(112,50); dab=lambda x,y:Pen(236,104).go((x-22,y-34),(x+22,y+34))
    # 표시
    tick=lambda p,x=0,y=0,k=1:p.go((x+110*k,y+450*k,-38),(x+330*k,y+110*k,(-62,40)),(x+850*k,y+770*k,58,.9))
    G['✓']=U(tick(Pen(118,54),0,-60)); G['✔']=U(tick(Pen(208,100),-6,-62))
    bx=U(L.edges((130,-30),(130,630),(790,630),(790,-30),ring=True)); t=tick(Pen(150,72),222,44,.77); q=sorted(bx.contours,key=lambda c:abs(c.area))[0].bounds; G['☑']=pile(cut(bx,op(thickly(U(t),34),rect(430,-300,1200,1200),PathOp.INTERSECTION),rect(q[2]-3,q[3]-150,q[2]+260,q[3])),U(t))      # 빈 테는 오른쪽 위에서만 낸다. 왼 막대는 그대로
    # 음표
    stem=lambda x,y0,y1:P.v(x,y0,y1,k=.5,a=3,b=0)
    G['♩']=U(dab(420,24),stem(462,40,790))
    flag=lambda x,y:P.go((x,y-36,-12,.55),(x+196,y-226,-62,1),(x+150,y-476,-112,.3))
    G['♪']=U(dab(330,24),stem(372,40,790),flag(410,790))
    bm=Pen(158,92); G['♬']=U(dab(170,-6),dab(680,34),stem(212,10,700),stem(722,50,740),bm.go((289,694),(725,732)),bm.go((289,548),(725,586))); G['♫']=U(dab(170,-6),dab(680,34),stem(212,10,700),stem(722,50,740),bm.go((289,694),(725,732)))
    G['♭']=U(P.v(270,-70,790,k=.62,a=4,b=0),P.on(T((330,300,48,.5),(520,420,0,.9),(668,270,-90,1),(330,-52,-146,.6))))
    # 전화
    grip=lambda p:p.on(T((128,500,82),(270,720,18),(476,742,0),(690,724,-18),(824,500,-82)))
    body=core.shape(('M',(306,532)),(650,560),('C',(668,392),(744,268),(872,176)),(866,-58),(742,-94),(80,-84),(84,120),('C',(212,226),(290,364),(306,532)))
    o=U(P.o(296,2,656,372)); C=sorted(o.contours,key=lambda c:-abs(c.area)); hole=Path(); C[0].draw(hole.getPen())
    G['☎']=pile(cut(body,hole),U(Pen(132,66).go((462,150),(492,226))))
    G['☎']=pile(G['☎'],U(grip(Pen(236,150))))
    G['☏']=U(grip(Pen(236,150)),L.edges((352,500),(604,500),(790,140),(790,-40),(150,-40),(150,140),ring=True),L.o(352,30,604,290))
    # 온천
    bw=Pen(176,120); G['♨']=U(bw.on(T((132,322,-96,1),(476,-22,2,.96),(836,344,86,1))),*[Pen(118,50).go((x+34,776,-108,.6),(x-14,640,-86,1),(x+30,500,-84,1),(x-8,350,-104,.6)) for x in(280,476,672)])
    # 편지
    G['✉']=U(L.edges((92,40),(92,634),(846,634),(846,40),ring=True),L.go((110,610),(470,300),(840,622)))
    # 손가락
    F=Pen(150,100)
    def hand(f):
        X=lambda x:x if f>0 else 950-x; W=lambda y,a,b,k=1:F.go((X(a),y,None,k,k),(X(b),y+(10 if f>0 else -10),None,k,k))
        v=lambda x,w,y0,y1,p=P:p.v(x if f>0 else 950-x-w,y0,y1,k=w/p.tv,a=4,b=4)
        return U(v(40,104,-20,560),v(178,210,10,560),W(478,330,830),W(344,330,600),W(212,330,580),W(82,330,530),F.go((X(300),540),(X(480),680)))
    G['☞']=hand(1); G['☜']=hand(-1)
    # 화살표: 홑화살표(f1.py)와 같은 촉에 줄만 한 번에 긋는다
    Q,N=Pen(130,84),Pen(116,60); ln=lambda p,x0,x1,y,a=0,b=0:p.on(p.row(x0,x1,y,a,b)); hr=lambda d=0:P.edges((516+d,520),(690+d,312),(516+d,92)); hl=P.edges((250,520),(76,300),(250,84)); W=s.w('→'); V=Pen(112,60)
    s.put('⇒',U(ln(N,10,600,392,1),ln(N,10,600,220,1),hr()),W); s.put('⇔',U(ln(N,160,690,392),ln(N,160,690,220),hl,hr(92)),W*1.12); s.put('↔',U(ln(Q,110,742,304),hl,hr(92)),W*1.12)
    s.put('↕',U(V.go((300,640,-90),(300,80,-90)),P.edges((84,482),(300,700),(516,482)),P.edges((84,224),(300,6),(516,224))),s.w('↑'))
    return G
# ───── 3 실뜨기체: 줄 하나를 구부려서. 까만 그림은 같은 줄을 안쪽으로 한 번 더 감는다
def wire(s):
    m,H=s.m,s.H; w=48; q=84; H.set(w,70); k=lambda *L,**o:m.knit(H,*L,**o); U=lambda *z:H.union(list(z)); G={}; mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    ring=lambda x,y,r:m.stroke(m.oval(x,y,r,r),w,closed=True,ang=91); C=lambda P:('C',[mid(P[-1],P[0])]+P+[mid(P[-1],P[0])]); fl=lambda p:orient(p.transform(-1,0,0,1,950,0))
    G['♭']=k([(330,790),(330,-66,'b',36),(650,190,'b',110),(650,430,'b',120),(420,430,'b',120),(330,330)],tuck=[(0,1,0)])
    # 전화. 까만 쪽은 수화기와 몸통 안에 줄을 한 겹 더 두른다
    x0,x1=59,891; hs=[(x0,512,'b',36),(x0+178,512,'b',36),(x0+178,604,'b',30),(x1-178,604,'b',30),(x1-178,512,'b',36),(x1,512,'b',36),(x1,766,'b',150),(x0,766,'b',150)]
    bd=[(96,-66,'b',50),(854,-66,'b',50),(854,150,'b',90),(664,330,'b',90),(664,496,'b',40),(286,496,'b',40),(286,330,'b',90),(96,150,'b',90)]
    bi=[(182,20,'b',26),(768,20,'b',26),(768,112,'b',56),(580,284,'b',130),(580,412,'b',26),(370,412,'b',26),(370,284,'b',130),(182,112,'b',56)]
    grip=lambda n:U(k(C(hs)),*([k([(x0+q+6,560),(x0+q+6,766-q,'b',66),(x1-q-6,766-q,'b',66),(x1-q-6,560)])] if n else []))
    G['☏']=pile(grip(0),k(C(bd)),ring(475,150,104)); G['☎']=pile(grip(1),k(C(bd)),k(C(bi)),ring(475,132,58))
    # 온천
    st=lambda x:[(x+36,776),(x-44,650,'b',84),(x+44,500,'b',84),(x-30,366)]
    G['♨']=pile(k([(66,310),(66,-66,'b',372),(884,-66,'b',372),(884,310)]),*[k(st(x)) for x in(290,475,660)])
    # 손. 줄 하나가 엄지를 넘고 검지를 돌아 접은 손가락 셋을 오간다
    h=[(210,560),(330,560,'b',60),(450,740,'b',40),(520,690,'b',34),(452,560,'b',30),(886,560,'b',50),(886,446,'b',50)]; y=446
    for i in range(3): y1=y-q*(1 if i else 0); h+=[]
    ys=[446,362,278,194,110,26,-58]; h+=[(430,446,'b',42),(430,362,'b',42),(650,362,'b',42),(650,278,'b',42),(430,278,'b',42),(430,194,'b',42),(640,194,'b',42),(640,110,'b',42),(430,110,'b',42),(430,26,'b',42),(610,26,'b',42),(610,-58,'b',42),(210,-58)]
    G['☞']=pile(k([(92,-58),(92,560)]),k(h)); G['☜']=fl(G['☞'])
    return G
# ───── 7 댕기체: 가로와 / 는 앞면(검정), 세로와 \\ 는 뒷면(줄무늬). 꺾이는 데서 접힌다
def ribbon(s):
    m,H=s.m,s.H; F,B,g=H.F,H.B,H.g; G={}; P=core.poly; Q=lambda *z:pile(*[p for x in z for p in x]); L=lambda T,*b,R=None:m.Loop(H,T,*b,R=R); q2=math.sqrt(.5)
    keep=lambda ps,x:[r for r in (op(p,x,PathOp.INTERSECTION) for p in ps) if len(list(r.contours))]; off=lambda ps,x:[r for r in (op(p,x,PathOp.DIFFERENCE) for p in ps) if len(list(r.contours))]; mir=lambda ps,w=950:[orient(p.transform(-1,0,0,1,w,0)) for p in ps]
    def vee(x,y0,y1,T,sl): h=y1-y0; w=2*sl*h+T*math.hypot(1,sl); return m.turn(H.lam(0,0,w,h,T,0,0,9),x+w,y1),w
    def tick(x,y0,y1,yc,T,sl): v,w=vee(x,y0,y1,T,sl); return off(v,rect(x-99,yc,x+w/2-T*.2,y1+99))      # V의 왼팔을 yc에서 자른다
    G['✓']=Q(tick(-130,0,700,330,96,.62)); G['✔']=Q(tick(-190,-20,720,350,190,.62))
    t=tick(20,110,760,400,112,.6); sil=[thickly(p,26) for p in t]; G['☑']=Q(off(H.jm((75,-60,775,640),104,104,'A'),J(*sil)),t)
    # 음표: 머리는 접은 앞면, 기둥은 뒷면
    W=92; head=lambda x,y,w=196,h=150,k=64:P((x-g-w,y),(x-g,y+k),(x-g,y+k+h),(x-g-w,y+h)); stem=lambda x,y0,y1:B(x,y0,x+W,y1)
    G['♩']=Q([head(486,-80)],stem(486,-34,790)); fl=lambda x,y,T=112:[orient(p) for p in keep(m.strips([['L',(x-200,y+200*1.3),(x+306,y-306*1.3)]],T,H.lines(T),'|','v'),rect(x,y-999,x+999,y+999))]
    G['♪']=Q([head(400,-80)],stem(400,-34,790),fl(400+W+g,790)); T=112; a,b=250,760
    G['♬']=Q([head(a,-80,176),head(b,-80,176)],stem(a,-34,790-T-g),stem(b,-34,790-T-g),[F(a,790-T,b+W,790),F(a+W+g,790-2*T-g*2.2,b-g,790-T-g*2.2)]); G['♫']=Q([head(a,-80,176),head(b,-80,176)],stem(a,-34,790-T-g),stem(b,-34,790-T-g),[F(a,790-T,b+W,790)])
    x=300; T=104; R=176; l=L(T,x,196,700,566,R=R); c=l.c['BR']; p0=(c[0]+R*q2,c[1]-R*q2); G['♭']=Q(B(x-W,-90,x,790),off(l.band(('t',x+g),'TR'),rect(-99,-999,x+g,999)),l.band('TR','BR','B'),off(m.strips([['L',p0,(p0[0]-620,p0[1]-620)]],T,[(0,T)],('j',g/2),'|'),rect(-999,-1999,x+g,1999)))
    # 전화: 수화기는 양 끝을 아래로 접은 띠, 몸은 앞면 한 장에 뒷면 날개 둘
    hs=[F(52,640,898,790,'T','T')]+B(52,474,212,640-g)+B(738,474,898,640-g)
    pn=P((318,560),(632,560),(632,-92),(318,-92)); r=118; dial=ell(475,176,r,r); wing=B(318-g-196,-92,318-g,424,'|','L'); ring=lambda x,y,r,T:H.ring(x-r,y-r,x+r,y+r,T)
    G['☎']=Q(hs,[cut(pn,dial),ell(475,176,46,46)],wing,mir(wing)); T=88
    G['☏']=Q(hs,m.frame(H,[(100,-92),(850,-92),(850,140),(632,556),(318,556),(100,140)][::1],T,'FBBFBB'),ring(475,150,104,62))
    # 온천: 김 세 줄기는 댕기 뒷면의 세 줄
    T=132; l=L(T,48,-98,902,780,R=404); zig=lambda x,w=46,d=74:P(*[(x+(d if i%2 else 0),y) for i,y in enumerate((336,482,628,774))],*[(x+w+(d if i%2 else 0),y) for i,y in enumerate((336,482,628,774))][::-1])
    G['♨']=Q(l.band('BR','BL'),l.band(('r',344),'BR','B'),l.band('BL',('l',344),'B'),[zig(x) for x in(255,415,575)])
    # 편지: 앞면 덮개와 바닥, 양옆은 뒷면
    x0,x1,y0,y1=48,902,0,660; T=100; v,w=vee(0,0,292,88,.86); b=m.box(v); k=(x1-x0-2*T-2*g)/w; G['✉']=Q(H.jm((x0,y0,x1,y1),T,T,'A'),[z.transform(k,0,0,1,475-(b[0]+b[2])/2*k,y1-T-g-292) for z in v])
    # 손: 손목은 뒷면, 손가락은 앞면. 검지 끝은 위 귀를 접었다
    y=[(430,566),(284,414),(146,268),(8,130)]; hd=[F(190,a,z,b,'|',e) for (a,b),z,e in zip(y,(906,640,622,588),'TTTB')]; wr=B(44,8,174,566); up=keep(m.strips([['L',(160,360),(700,900)]],T*1.16,[(0,T*1.16)],'|','|'),rect(-99,566+g,999,730))
    G['☞']=Q(wr,hd,up); dn=keep(m.strips([['L',(250,900),(790,360)]],T*1.16,H.lines(T*1.16),'|','|'),rect(-99,566+g,1999,730)); G['☜']=Q(mir(wr),mir(hd),dn)
    return G
def thickly(p,d):
    from 채움 import thick
    return thick(p,d)
