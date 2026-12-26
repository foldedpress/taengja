"""2wave 굽기.
  python make.py 3                 3번을 통째로 굽는다(한글 11172자, 로마자, 부호, 커닝) -> ../글꼴/
  python make.py 3 view out.png 330 '글줄' '글줄' ...      크기 330으로 몇 줄만 미리 본다. 크기는 줄 앞에 '120:'처럼 따로 줄 수 있다
  python make.py 3 sheet           살펴볼 견본 다섯 장을 TMP/3_a.png ~ 3_e.png로
  python make.py 3 verify          한글 전체를 두 번(조금 비켜서) 그려 견주어 깨진 글자를 찾는다
  python make.py 3 tone            표본 글자의 짙기와 고르기
  python make.py 3 have            latin()에 빠진 글자
  python make.py 3 quick           한글은 이미 구운 파일에서 그대로 가져오고 로마자, 부호, 커닝만 다시 굽는다(20초쯤). 한글을 고쳤으면 쓰지 않는다
외곽선은 구울 때 다듬기.py가 다듬는다. fN.py에 CLEAN=None을 두면 곧은 변 위의 군더더기 점만 빼고, CLEAN=dict(...)를 두면 clean()의 값을 바꾼다
로마자와 부호는 fN.py의 latin(H) -> {글자: 모양 또는 (모양, 왼쪽 더하기, 오른쪽 더하기)}. 글자사이는 여기서 옆모습을 재어 자동으로 준다(모양의 x 자리는 아무 데나 좋다)"""
import sys,os,math,time,statistics as st,importlib
from multiprocessing import Pool
from core import *
from han import *
from vec import flatten,FAIL
from 다듬기 import tidy_cs,lean_cs
import 기능
from 채움 import fill,SAME as GREEK,ACC
def pen(p,w,m):
    """다듬어서 외곽선 글로"""
    k=getattr(m,'CLEAN',{}); return cs(p,w) if p is None else lean_cs(p,w) if k is None else tidy_cs(p,w,**k)
FONTS={1:('f1','Brush'),2:('f2','Cut'),3:('f3','Wire'),4:('f4','Puff'),5:('f5','Thorn'),6:('f6','Stencil'),7:('f7','Ribbon'),8:('f8','Tower')}
SAMPLE='나는오늘도새로운글꼴을만들었다활자의회색조가고르지않으면한벌처럼보이지않는다빨래를널고창문을열자서울의겨울바람이훌쩍들어왔다꽃잎같은종이와흙냄새뷁쮏값앉읽짧넓그이스기으사거리에서조용히걷는사람텔레비전속우주선월요일병원확률쌀뜻했겠습니다합룰들튤립커피토끼코끼리유리창'
SAMPLE=''.join(dict.fromkeys(SAMPLE)); COMP='ㄱㄲㄳㄴㄵㄶㄷㄸㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅃㅄㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
def load(n): m=importlib.import_module(FONTS[n][0]); return m,getattr(m,FONTS[n][1])()
def ink(p):
    """잉크 넓이"""
    return abs(sum(a[0]*b[1]-b[0]*a[1] for c in p.contours for f in [flatten(c)] for a,b in zip(f,f[1:]+f[:1])))/2
NEED='!"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~‘’“”…·•–—«»‹›×÷±°₩€£¥§©®™※○●□■△▲▽▼◇◆☆★→←↑↓♥「」『』〈〉《》【】〔〕、。'
def have(n): m,H=load(n); L=dict(m.latin(H) if hasattr(m,'latin') else {},**(m.extra(H) if hasattr(m,'extra') else {})); print('%d번 갖춘 글자 %d, 빠진 글자 %s'%(n,len(L),''.join(c for c in NEED if c not in L) or '없음'))
def syl(H,i,T,f=None):
    """짙기를 T에 가깝게 옮긴 글자. H.tone=(세기, 아랫한도, 윗한도)"""
    l,v,t=CHO[i//588],JUNG[i//28%21],JONG[i%28]; e,lo,hi=H.tone; p=H.syl(l,v,t)
    if not e: return p
    f=min(hi,max(lo,(T/ink(p))**e)); return p if abs(f-1)<.004 else H.syl(l,v,t,f)
def mean(H): return st.mean(ink(H.syl(*dc(c))) for c in SAMPLE)
# ───── 로마자 글자사이: 옆모습이 곧으면 S, 둥글거나 비면 그만큼 덜 준다
def side(p,y0,y1,D,n=48):
    b=p.bounds; F=[flatten(c) for c in p.contours]; L,R=[],[]
    for i in range(n):
        y=y0+(y1-y0)*(i+.5)/n; xs=[a[0]+(d[0]-a[0])*(y-a[1])/(d[1]-a[1]) for k in F for a,d in zip(k,k[1:]+k[:1]) if (a[1]>y)!=(d[1]>y)]
        L.append(min(D,min(xs)-b[0]) if xs else D); R.append(min(D,b[2]-max(xs)) if xs else D)
    return sum(L)/n,sum(R)/n
def space(ch,p,m):
    """글자의 (왼쪽 여백, 오른쪽 여백). m.SB: 곧은 옆의 여백, m.CAP, m.XH"""
    S=m.SB; b=p.bounds; cap,xh=m.CAP,m.XH; D=getattr(m,'DEPTH',max(60,cap*.16)); k=getattr(m,'OPT',.82)
    if ch.isalpha() and ch.islower(): y0,y1=(0,xh) if ch not in 'gpqyj' else (max(b[1],-120) if ch in 'gy' else 0,xh)
    elif ch.isalnum(): y0,y1=0,cap
    else: y0,y1=b[1],b[3]; S=S*(1.15 if ch in '.,:;!\'"‘’“”·…' else 1)
    if y1-y0<8: return S,S
    f=.55 if ch in '₩€£¥฿₫₱₹' else .6 if ch in '+−=<>×÷±≈≠≤≥~^*#%&@$§©®™•·-–—‰' else .12      # 셈 부호와 돈 부호는 옆이 비었어도 여백을 남긴다
    l,r=side(p,y0,y1,D); l,r=max(S*f,S-l*k),max(S*f,S-r*k)
    if ch in '〈《〉》':      # 바깥이 뾰족한 괄호. 커닝을 읽지 않는 프로그램에서도 》〈가 서로 닿아 보이지 않게 여백을 더한다. 한글 곁에서는 hankern이 더한 만큼을 되돌린다
        i=ch in '〉》'; e=max(0,S*.5-(l,r)[i]); EDGE[ch]=e; l,r=(l,r+e) if i else (l+e,r)
    return l,r
EDGE={}
def glyph(ch,v,m):
    """latin()이 준 것을 (모양, 폭)으로"""
    p,dl,dr=v if isinstance(v,tuple) else (v,0,0)
    if p is None: return None,dl
    p=orient(p); b=p.bounds; l,r=space(ch,p,m); l+=dl; r+=dr; return p.transform(1,0,0,1,l-b[0],0),b[2]-b[0]+l+r
SPACES=lambda H,m:{0x20:m.SP,0xA0:m.SP,0x2000:H.ADV/2,0x2001:H.ADV,0x2002:H.ADV/2,0x2003:H.ADV,0x2004:H.ADV/3,0x2005:H.ADV/4,0x2006:H.ADV/6,0x2008:m.SP*.6,0x2009:m.SP*.5,0x200A:m.SP*.25,0x200B:0,0x200C:0,0x200D:0,0x202F:m.SP*.5,0x205F:m.SP*.8,0x2060:0,0x3000:H.ADV,0xFEFF:0}
def latin(n,m,H): return {ord(c):glyph(c,v,m) for c,v in (m.latin(H) if hasattr(m,'latin') else {}).items()}
_S={}
def _init(n): m,H=load(n); _S.update(n=n,m=m,H=H)
def _bake(a):
    i,T,*z=a; H=_S['H']; H.salt=z[0] if z else ''; p=syl(H,i,T); return 0xAC00+i,pen(p,H.ADV,_S['m']).program,round(H.ADV),FAIL[1],H.salt
def _mask(p,H,s=.09,dx=0,dy=0):
    import numpy as np
    from PIL import Image,ImageDraw,ImageChops
    W,Hh=int((H.ADV+80)*s),int(1180*s); im=Image.new('1',(W,Hh),0)
    for c in p.contours:
        k=[((x-dx+40)*s,(y-dy+260)*s) for x,y in flatten(c)]
        if len(k)>2: m=Image.new('1',im.size,0); ImageDraw.Draw(m).polygon(k,fill=1); im=ImageChops.logical_xor(im,m)
    return np.asarray(im)
def _verify(i):
    H=_S['H']; l,v,t=CHO[i//588],JUNG[i//28%21],JONG[i%28]; X,Y=H.X0,H.Y0; a=_mask(H.syl(l,v,t),H); H.X0,H.Y0=X+.37,Y-.23; b=_mask(H.syl(l,v,t),H,dx=.37,dy=-.23); H.X0,H.Y0=X,Y
    d=a!=b; d=d[1:,1:]&d[:-1,1:]&d[1:,:-1]&d[:-1,:-1]; d=d[2:,2:]&d[:-2,:-2]&d[2:,:-2]&d[:-2,2:]; return i,int(d.sum())
def pool(n,k=None): return Pool(k or int(os.environ.get('W2P',2)),_init,(n,))
def quick(n): return bake(n,keep=True)
def baked(m):
    """이미 구운 파일의 한글"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    from base import OUT
    f=TTFont(os.path.join(OUT,m.EN.replace(' ','')+'-'+getattr(m,'STYLE','Regular')+'.otf')); gs=f.getGlyphSet(); cm=f.getBestCmap(); g={}; a={}
    for c in range(0xAC00,0xD7A4): w=f['hmtx'][cm[c]][0]; t=T2CharStringPen(w,None); gs[cm[c]].draw(t); g[c]=t.getCharString(); a[c]=w
    return g,a
def turns(E,g):
    from 재기 import FREQ
    c={int(k[3:7],16) for k in E}; o=[ord(x) for x in FREQ if ord(x) in c]; o+=sorted(c-set(o)); return 기능.calt(o,[기능.gn(x) for x in sorted(g) if 0xAC00<=x<=0xD7A3 or 0x3131<=x<=0x3163 or 0x21<=x<0x7F or x in(0x20,0x2026,0x201C,0x201D,0x2018,0x2019)])
def baked_alts(m):
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    from base import OUT,face
    f=face(os.path.join(OUT,m.EN.replace(' ','')+'-'+getattr(m,'STYLE','Regular')+'.otf')); gs=f.getGlyphSet(); o={}
    for k in f.getGlyphOrder():
        if k[-3:-1]=='.a' and k[:3]=='uni' and len(k)==10: w=f['hmtx'][k][0]; t=T2CharStringPen(w,None); gs[k].draw(t); o[k]=(t.getCharString(),w)
    return o
def bake(n,only=None,keep=False):
    from base import build,VER
    import hankern
    t0=time.time(); m,H=load(n); T=mean(H) if H.tone[0] and not keep else 0; I=range(11172) if only is None else sorted({ord(c)-0xAC00 for c in only+hankern.COMMON if '가'<=c<='힣'}); g={}; a={}; bad=0
    from fontTools.misc.psCharStrings import T2CharString
    if keep: g,a=baked(m); I=[]
    ALT=getattr(m,'ALT',()); E={}; two=set(기능.ks())      # 같은 글자가 잇따를 때 돌려 쓸 그림. fN.py의 ALT는 소금 글자들이고, 그림은 H.salt로 달라진다
    if keep and ALT: E=baked_alts(m)
    J=[] if E or not ALT else range(11172) if only is None else I
    if J and not T and H.tone[0]: T=mean(H)
    with pool(n) as P:
        for c,pr,w,f,z in P.imap_unordered(_bake,[(i,T) for i in I]+[(i,T,z) for z in ALT for i in J if chr(0xAC00+i) in two],chunksize=64):
            q=T2CharString(); q.program=pr; bad+=f>0
            if z: E['uni%04X.a%d'%(c,ALT.index(z)+1)]=(q,w)
            else: g[c]=q; a[c]=w
    print('한글 %d자 %.0f초'%(len(g),time.time()-t0),flush=True); G=latin(n,m,H)
    for c,v in fill({chr(c):v for c,v in G.items() if v[0] is not None},H,m,n).items(): G.setdefault(ord(c),v)      # 나머지 글자
    H=load(n)[1]
    if not only: 기능.quotes(G,H,m)
    for j in COMP: G[ord(j)]=(H.alone(j),H.ADV)
    for k,z in enumerate(ALT):      # 낱자도 되풀이되면(ㅋㅋㅋ, ㅎㅎㅎ, ㅠㅠ) 다른 그림으로
        H.salt=z
        for j in COMP: E['uni%04X.a%d'%(ord(j),k+1)]=(pen(H.alone(j),H.ADV,m),round(H.ADV))
    if ALT: H.salt=''; E=dict(sorted(E.items()))      # 여러 프로세스가 끝나는 차례와 상관없이 늘 같은 차례로 담는다
    if not only:
        for c,j in 기능.loose(): G[c]=G[ord(j)]      # 풀어 쓴 한글
    for c,w in SPACES(H,m).items(): G[c]=(None,w)
    if 45 in G: G.setdefault(0xAD,G[45])
    if 0x30 in G: G[0x2007]=(None,max(G[ord(c)][1] for c in '0123456789'))
    X,fea,V=기능.make(G,H,m); X2,fea=기능.settle(G,H,m,fea,E) if not only else ({},fea); X.update(X2); also={}
    for k in X:
        if k.endswith(('.han','.case','.lat','.num')): also.setdefault(k[:7],[]).append(k)      # 본디 글자의 커닝을 따를 글자
    for c,(p,w) in G.items(): g[c]=pen(p,w,m); a[c]=round(w)
    hankern.SET[m.EN]=dict(dict(pull=.7,q=5,step=12,edge=dict(EDGE)),**getattr(m,'KERN',{}))
    p=build(m.EN,m.KO,getattr(m,'STYLE','Regular'),1000,m.ASC if hasattr(m,'ASC') else 940,m.DESC if hasattr(m,'DESC') else 240,g,a,latkern(m,H,G),extra=dict({k:(pen(p,w,m),round(w)) for k,(p,w) in X.items()},**E),fea=fea+(turns(E,g) if E else ''),alts=dict({'uni%04X'%c:['uni%04X.a%d'%(c,k+1) for k in range(len(ALT))] for c in {int(k[3:7],16) for k in E}},**also),vert=(H,V),private=private(m,G),width=getattr(m,'WIDTH',5),weight=getattr(m,'WT',400),cap=m.CAP,xh=m.XH,ver=getattr(m,'VER',VER)); print('%.0f초'%(time.time()-t0),'못 한 연산',bad,FAIL,flush=True); return p
def private(m,G):
    """줄 맞춤 띠(바닥, 소문자와 대문자 높이, 둥근 글자가 넘는 몫)와 대표 획 굵기. 힌트를 읽는 프로그램이 참고한다"""
    from 채움 import slab
    b=lambda c:G[ord(c)][0].bounds; o=round(b('H')[1]); lo=min([b(c)[1] for c in 'OoCceS']+[o-1]); z=[max(o-24,int(lo)-1),o]
    for h,cs_ in((m.XH,'oce'),(m.CAP,'OCGS')):
        t=max([b(c)[3] for c in cs_]+[h+1]); z+=[int(h),int(min(h+24,round(t)+1))]
    def w(p,y):
        s=slab(p,y); return round(max(q-p_ for p_,q in s)) if s else 0
    v=w(G[ord('l')][0],m.CAP*.45); h=w(G[ord('-')][0].transform(0,1,1,0,0,0),sum(b('-')[::2])/2); d={'BlueValues':z,'BlueScale':.0375}
    if v: d['StdVW']=v
    if h: d['StdHW']=h
    return d
def reach(a,b,cap,W):
    """로마자 짝의 규칙. W는 H와 H 사이. (당겨도 되는 한도, 가로 틈의 아랫한도, 먹 사이의 아랫한도, 가로 틈이 모자라면 벌릴지)"""
    A,B=chr(a),chr(b); u=lambda c:c.isalpha() and c.isupper(); l=lambda c:c.isalpha() and c.islower(); d=str.isdigit; no=-1e9; low='.,…'; mid='-–—·~+=<>'; quo='‘’“”"\''
    if '_' in(A,B) or A in '|/\\([{' or B in '|/\\)]}': return 0,no,.45*W,False
    if A in quo or B in quo:
        o=B if A in quo else A
        if o in low: return -cap*.075,no,.5*W,False
        return (0 if not(u(o) or l(o)) else -cap*(.2 if A=='L' else .14 if o in 'AJ' else .1 if u(o) and A in '‘“' else .05)),(no if o in 'ALJ' else .1*W),.5*W,False
    if A in '₩€£¥$%#' or B in '₩€£¥$%#': return 0,(.7*W if d(A) or d(B) else .4*W),.6*W,d(A) or d(B)
    if A in mid or B in mid: return (0 if d(A) or d(B) or A in mid and B in mid else -cap*.1),.75*W,.7*W,d(A) or d(B)
    if d(A) and d(B): return (-cap*.05 if '1' in(A,B) else 0),.55*W,.6*W,True
    if B in low: return (-cap*.18 if A in 'PFTVWY' else -cap*.09 if A in 'rvwy' else -cap*.035 if d(A) else -cap*.04),(-cap*.09 if A in 'PFTVWY' else .15*W if l(A) else .5*W),.55*W,d(A)
    if A in low: return (-cap*.035 if d(B) else -cap*.08),(.5*W if d(B) else .6*W),.55*W,d(B)
    if u(A) and u(B): return -cap*.16,(no if A+B in TUCK else .45*W),.6*W,False
    if u(A) and l(B): return -cap*.15,(-cap*.09 if A in 'TVWYPF' else .3*W),.6*W,False
    if l(A) and l(B): return -cap*.045,.12*W,.6*W,False
    return -cap*.05,.45*W,.6*W,False
TUCK={a+b for x,y in(('A','TVWY'),('TVWYPF','A'),('L','TVWY'),('FP','J')) for a in x for b in y}      # 서로 파고들어도 되는 큰글자 짝
def edges(G,cs_,step,N,y0):
    """글자마다 높이별 왼쪽, 오른쪽 여백"""
    import numpy as np
    Y=y0+step*(np.arange(N)+.5); L=np.full((len(cs_),N),np.inf); R=np.full((len(cs_),N),np.inf)
    for i,c in enumerate(cs_):
        p,w=G[c]
        for k in p.contours:
            f=flatten(k)
            for a,b in zip(f,f[1:]+f[:1]):
                lo,hi=sorted((a[1],b[1])); i0,i1=int((lo-y0)//step),int((hi-y0)//step)
                for q in range(max(0,i0),min(N,i1+1)):
                    y=min(max(Y[q],lo),hi); x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) if a[1]!=b[1] else min(a[0],b[0]); x2=x if a[1]!=b[1] else max(a[0],b[0]); L[i,q]=min(L[i,q],x); R[i,q]=min(R[i,q],w-x2)
    return L,R
def kin():
    """악센트 붙은 글자 -> (왼옆이 닮은 글자, 오른옆이 닮은 글자)"""
    import unicodedata as U
    D={}
    for cs in ACC.values():
        for c in cs: b=U.normalize('NFD',c)[0]; D[c]=(b,b)
    for x in 'κk ÇC çc ŞS şs ŢT ţt ĢG ĶK ķk ĻL ļl ŅN ņn ŖR ŗr ģg ĄA ąa ĘE ęe ĮI įi ŲU ųu đd ħh ĐD ÐD ŧt ŦT ĦH ØO øo ŁL łl ĸk ŋn ŊN ſf ıi ȷj ẞB ȘS șs ȚT țt'.split(): D[x[0]]=(x[1],x[1])
    for x in 'ÆAE ŒOE æae œoe ĲIJ ĳij ÞHP þbp ßbb ðoo δoo αoa βbb γvv εcc ηnn θoo ιii μuu πnn ρpp σoo ςcc φoo χxx ψuu'.split(): D[x[0]]=(x[1],x[2])
    for x in 'ďd ľl ĽL ťt ĿL ŀl'.split(): D[x[0]]=(x[1],None)
    D['ŉ']=(None,'n')
    for a,b in GREEK.items(): D[a]=(b,b)
    for x in 'ΓFF ΛAA ΔAA ΠHH ΦOO ΘOO ΩOO ΣEE ΞEE ΨYY'.split(): D[x[0]]=(x[1],x[2])
    return D
def spread(K,G,cs_,F,cap,step,N,y0):
    """기본 글자끼리 정한 커닝을 악센트 붙은 글자로 넓히고, 닮은 줄과 칸을 묶어 [(앞 묶음, 뒤 묶음, 값)]으로"""
    import numpy as np
    from hankern import need
    D={ord(a):v for a,v in kin().items() if ord(a) in G and a not in map(chr,cs_)}; A=cs_+sorted(D); ix={c:i for i,c in enumerate(cs_)}; n=len(cs_); M=np.zeros((n,n),int)
    for (a,b),v in K.items(): M[ix[a],ix[b]]=v
    r=[ix.get(ord(D[c][1]),-1) if c in D and D[c][1] else (ix[c] if c in ix else -1) for c in A]; l=[ix.get(ord(D[c][0]),-1) if c in D and D[c][0] else (ix[c] if c in ix else -1) for c in A]
    M=np.pad(M,((0,1),(0,1)))[np.array(r)][:,np.array(l)]; L,R=edges(G,A,step,N,y0); L=np.minimum(L,900); R=np.minimum(R,900); lim=np.vstack([need(R[i:i+60],L,F*.5,step) for i in range(0,len(A),60)]); new=np.ones(M.shape,bool); new[:n,:n]=False
    lim=np.where(np.isfinite(lim),lim,-999); up=np.minimum(np.ceil(lim/5)*5,round(cap*.14/5)*5); M=np.where(new&(lim>M),np.where(up>M,up,M),M).astype(int); M[abs(M)<10]=0
    u,i=np.unique(M,axis=0,return_inverse=True); v,j=np.unique(u,axis=1,return_inverse=True); i=i.ravel(); j=j.ravel(); o=[]
    P=[[A[x] for x in np.flatnonzero(i==k)] for k in range(len(u))]; Q=[[A[x] for x in np.flatnonzero(j==k)] for k in range(v.shape[1])]
    for a in range(len(u)):
        for b in range(v.shape[1]):
            if v[a,b]: o.append((P[a],Q[b],int(v[a,b])))
    print('  커닝 묶음 %d x %d, 글자 %d'%(len(P),len(Q),len(A)),flush=True); return o
def latkern(m,H,G):
    """로마자 커닝: 흔한 짝의 사이를 기준으로 너무 벌어진 짝은 당기고 붙는 짝은 벌린다"""
    import numpy as np
    from hankern import need,dist,har,solve
    cs_=[c for c in G if G[c][0] is not None and (0x21<=c<0x7F or c in map(ord,'‘’“”„‚–—…·₩€£¥'))]
    if len(cs_)<30: return {}
    step=12; N=1300//step; y0=-300; L,R=edges(G,cs_,step,N,y0)
    ix={c:i for i,c in enumerate(cs_)}; cap=m.CAP; bd=slice(int((0-y0)//step),int((cap-y0)//step)+1); com=[(a,b) for a,b in zip('HHOOnnooHnaeinmtsrHNEDulbedhp','HOHOnonoeeniomuirsaeiduoldehob') if ord(a) in ix and ord(b) in ix]
    if not com: return {}
    ga=np.array([np.clip(R[ix[ord(a)]],0,900)+np.clip(L[ix[ord(b)]],0,900) for a,b in com]); T=float(np.median(har(ga[:,bd]))); F=float(np.median([dist(R[ix[ord(a)]][None],L[ix[ord(b)]][None],step)[0,0] for a,b in com]))
    W=float(dist(R[ix[72]][None],L[ix[72]][None],step)[0,0]); q=np.array([[reach(a,b,cap,W) for b in cs_] for a in cs_],float); Rch,Hm,Dm,Wd=q[...,0],q[...,1],q[...,2],q[...,3]>0; Rm,Lm=np.minimum(R,900),np.minimum(L,900); h0=Rm.min(1)[:,None]+Lm.min(1)[None]; K={}
    cp=[(ix[ord(a)],ix[ord(b)]) for a,b in 'HH HO OH OO HN NE ED DU UN NO IN HE EH ME RE ND'.split() if ord(a) in ix and ord(b) in ix]; up=np.array([chr(c).isalpha() and chr(c).isupper() for c in cs_]); Tu=min(T,1.3*float(np.median(har(np.array([np.clip(R[i],0,900)+np.clip(L[j],0,900) for i,j in cp])[:,bd])))) if cp else T; TT=np.where(up[:,None]&up[None],Tu,T)      # 큰글자끼리는 큰글자의 사이를 기준으로 삼는다. 작은글자만 넓힌 벌에서 AV가 풀리지 않는다
    A=np.clip(R,-200,900)[:,None,bd]+np.clip(L,-200,900)[None,:,bd]; h=har(A); lim=need(Rm,Lm,Dm,step); k=np.where(h>1.12*TT,np.maximum.reduce([solve(A,1.12*TT,-cap*.28,0)*.9,np.minimum(0,lim),np.minimum(0,Hm-h0),Rch]),0); k=np.maximum(k,np.where(lim>0,np.minimum(lim,cap*.12),-1e9)); k=np.maximum(k,np.where(Wd,np.minimum(Hm-h0,cap*.12),-1e9))
    for i,a in enumerate(cs_):
        for j,b in enumerate(cs_):
            v=round(k[i,j]/5)*5
            if abs(v)>=10: K[a,b]=int(v)
    print('  로마자 커닝 %d짝, 기준 %d, 큰글자끼리 %d, HH 사이 %d'%(len(K),T,Tu,W),flush=True); return spread(K,G,cs_,W,cap,step,N,y0)
def small(n,text,m=None,H=None,plain=False):
    """text에 나오는 글자만 구운 작은 글꼴"""
    if m is None: m,H=load(n)
    T=mean(H) if H.tone[0] and not plain else 0; S=set(text); G={}; La=m.latin(H) if hasattr(m,'latin') and any(not('가'<=c<='힣' or c==' ') for c in S) else {}
    E={}
    if La and any(c not in La and not('가'<=c<='힣' or 'ㄱ'<=c<='ㅣ' or c in ' \n') for c in S): E=fill({c:glyph(c,v,m) for c,v in La.items() if c!=' '},load(n)[1],m,n)      # 채운 부호와 확장 글자도 미리보기에 나온다
    for c in S:
        if '가'<=c<='힣': i=ord(c)-0xAC00; G[ord(c)]=(syl(H,i,T) if not plain else H.syl(*dc(c)),H.ADV)
        elif 'ㄱ'<=c<='ㅣ': G[ord(c)]=(H.alone(c),H.ADV)
        elif c in La: G[ord(c)]=glyph(c,La[c],m)
        elif c in E: G[ord(c)]=E[c]
    G[32]=(None,getattr(m,'SP',300)); return mini(G,os.path.join(TMP,'v%d_%d.otf'%(n,os.getpid())),getattr(m,'ASC',940),getattr(m,'DESC',240))
def view(n,out,size,rows,W=1800,**k):
    R=[]
    for r in rows:
        a,_,b=r.partition(':'); R.append((int(a),b) if a.isdigit() and b else (size,r))
    return show(small(n,''.join(t for _,t in R)),R,out,W=W,**k)
BODY=['나는 오늘도 새로운 글꼴을 만들었다. 활자의 회색조가 고르지 않으면','한 벌처럼 보이지 않는다. 빨래를 널고 창문을 열자 서울의 겨울바람이','훌쩍 들어왔다. 꽃잎 같은 종이와 흙냄새, 값싼 연필 몇 자루가 놓였다.','거리에서 조용히 걷는 사람, 텔레비전 속 우주선, 월요일의 병원.','Hamburgefonstiv 2026 Every letter waits for its neighbour.']
def sheet(n):
    m,H=load(n); d=os.path.join(TMP,'%d_'%n); z=60 if H.ADV>700 else 84
    view(n,d+'a.png',330,['가나다라마','바사아자차','카타파하의','꽃잎 달빛 옷','뷁쮏쀍쒧']); view(n,d+'b.png',z,BODY+['다람쥐 헌 쳇바퀴에 타고파 키스의 고유조건은 입술끼리 만나야 하고','특별한 기술은 필요치 않다 닭 콩팥 훔친 집사 물컵 속 찮고 야한 책'])
    view(n,d+'c.png',120,['ABCDEFGHIJKLMN','OPQRSTUVWXYZ&','abcdefghijklmnop','qrstuvwxyz','0123456789','.,:;!?…·\'"‘’“”()[]{}','-–—_/\\|+=×÷<>~^*#%','@$₩€©「」『』〈〉《》【】','ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ']) if hasattr(m,'latin') else None
    view(n,d+'d.png',110,[''.join(chr(0xAC00+(i*21+v)*28+t) for i in range(19)) for v,t in((0,0),(4,0),(8,0),(13,0),(18,0),(20,0),(1,0),(9,0),(14,0),(0,4),(4,21),(8,8),(13,1),(18,16),(9,17),(16,27))] if H.ADV>700 else [''.join(chr(0xAC00+(i*21+v)*28+t) for i in range(19)) for v,t in((0,0),(4,0),(8,0),(13,0),(18,0),(20,0),(1,0),(9,0),(14,0),(0,4),(4,21),(8,8),(13,1),(18,16),(9,17),(16,27))],W=2100)
    view(n,d+'e.png',110,[''.join(chr(0xAC00+(c*21+v)*28+t) for t in range(1,28)) for c,v in((11,0),(5,4),(0,8),(11,13),(9,18),(18,20),(6,1),(11,9),(12,14))][:9],W=2900); print('견본',d+'a~e.png')
def tone(n):
    m,H=load(n); T=mean(H); D={c:ink(syl(H,ord(c)-0xAC00,T))/(H.ADV*(H.H+40)) for c in SAMPLE}; o=sorted(D,key=D.get); v=list(D.values()); print('%d번 평균 %.3f 편차 %.1f%% 옅은 %s 짙은 %s'%(n,st.mean(v),100*st.pstdev(v)/st.mean(v),''.join(o[:14]),''.join(o[::-1][:14])))
def verify(n):
    t0=time.time(); r=[]
    with pool(n) as P:
        for i,d in P.imap_unordered(_verify,range(11172),chunksize=64):
            if d>0: r.append((d,chr(0xAC00+i)))
    r.sort(reverse=True); print('%d번 의심 %d자 %.0f초'%(n,len(r),time.time()-t0),' '.join('%s%d'%(c,d) for d,c in r[:60])); return r
if __name__=='__main__':
    n=int(sys.argv[1]); a=sys.argv[2:]
    if not a: bake(n)
    elif a[0]=='view': view(n,a[1],int(a[2]),a[3:])
    elif a[0]=='only': bake(n,a[1])
    else: globals()[a[0]](n)
