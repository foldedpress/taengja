"""한글이 든 커닝. 다 구워진 윤곽의 옆모습을 재어 갈래와 값을 셈한다. 글자마다 손으로 적은 값은 없다
  1) 높이마다 오른쪽 여백과 왼쪽 여백을 재고, 옆모습이 닮은 글자끼리 묶는다
  2) 묶음과 묶음 사이의 넓이(높이마다 잰 거리의 조화평균)를 흔한 짝의 가운뎃값과 견주어, 너무 넓으면 당기고 좁으면 벌린다
  3) 당긴 뒤에도 묶음 안의 모든 글자가 가장 가까운 거리의 아랫한도를 지킨다
한글끼리, 한글 뒤의 부호와 로마자, 한글 앞의 부호와 로마자를 저마다 한 표(PairPos 형식 2)로 넣는다"""
import os
import numpy as np
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder as ob
JU=lambda c:(ord(c)-0xAC00)//28%21
COMMON='누가쓰기소개하고사고나가가기손가수가노래이가거기보고먹고주가이나나다네가했다됐다에서세상해서때문대한세계계에예배정말반달니다습니사용에서시오십시합니용자하십으로있습없습설정암호항목려면데이로드하려로그스트자의소드피소에피용하추가기기다운하는운로선택프로연결없음입력됩니공유확인니까이트하여사진되지겠습재생저장제거있는계정디오삭제개의입니보기다시다음자동그램파일용할다른호를이터이름하지보관또는하기거나모든시간되었업데했습드를새로위치이동이미레이표시문에로운때문변경않습생성취소사람기에접근정보활성자가었습성화시도최근스크력하알림포함메모미지되어시지경우메시비디완료인하관함워크네트시작캐스트워해야필요팟캐허용목을현재요청그인지원해당오류카드텍스도하계속호가모드해제기를설치트를정에공간인증않은제하드가상태디스오디도록발생정을플레연락목록터를동안대한가능잠금실행복사폴더기화동작작업편집관리페이실패이상기능앱에메일중에동기사항라이구성락처테이지를찾기복구웨어모두문서택하검색코드드된시스종료스템화면열기님이에게동으프트유효중단결제콘텐텐츠않았보호일을전송서버않음개인인터제한날짜가져으며버전주소지정문제보내생했호화일부나중기본소프비스별로오른트웨위해서비른쪽나의터에없는가장문자벤트왼쪽스테프린번호까지근할복원첨부않는보드서리결되최신지금세서전화터넷대해로우옵션제할유지함께초대택한앨범류가권한램별드만액세에는원되팔로보안제공유형관합라인컴퓨가리앱을클릭그룹제어퓨터통화재설친구린더확장캘린안전능한증서져오색상디어적으로필있음미디트가음성링크카메일시메라요합단축가할포트부터게임있으전체적용미리아닌응용간을패했구입찾을세요셀룰룰러정렬타일볼륨'
PAIRS=[COMMON[i:i+2] for i in range(0,len(COMMON)-1,2)]
SYL=sorted(set(COMMON))
# 벌마다 다른 것은 성격에서 오는 몇 가지뿐이다. pull: 당기고 벌리는 세기, q: 값의 눈금(칸글꼴은 칸), step: 재는 높이 간격, fill: 줄과 점 사이를 메우는 폭
SET={}      # make.py가 벌 이름을 넣는다
WIDENED=set()
FAR=900; N1,N2=84,110      # 이보다 먼 자리는 비었다고 친다, 앞 글자와 뒤 글자의 묶음 수
REP=('가고기수소나로이크표','가누하소이해운손마느')      # 본보기: 뒤에 오는 글자, 앞에 오는 글자
OTHER='!"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz{|}~‘’“”·…–—‹›«»「」『』〈〉《》【】〔〕×÷±°℃₩€'
JAMO=''.join(map(chr,range(0x3131,0x3164))); OTHER+=JAMO      # ㅋㅋㅋ ㅎㅎㅎ ㅠㅠ
UNITS='㎎㎏㎜㎝㎞㎡㎥㎖㎗㎘ℓ㏄㎣㎤㎦㎙㎚㎛㎟㎠㎢㏊㎧㎨㎰㎱㎲㎳㎴㎵㎶㎷㎸㎹㎀㎁㎂㎃㎄㎺㎻㎼㎽㎾㎿㎐㎑㎒㎓㎔㏀㏁㎊㎋㎌㏖㏅㎈㎉㎭㎮㎯㏛㎩㎪㎫㎬㏝㏐㏓㏃㏉㏜㏆℉％‰'; OTHER+=UNITS      # 84㎡의, 60㎏급
class Sides:
    """글자의 높이마다 왼쪽 여백과 오른쪽 여백"""
    def __init__(s,font,step,fill=0):
        s.f=font; s.gs=font.getGlyphSet(); s.cm=font.getBestCmap(); s.hm=font['hmtx']; s.step=step; s.k=font['head'].unitsPerEm/1000
        s.n=int(1300*s.k)//step; s.y0=-(int(300*s.k)//step)*step; s.Y=s.y0+step*(np.arange(s.n)+.5); s.raw={}; s.win=0; s.memo={}
        g=s.cm[ord('이')]; b=np.flatnonzero(s.outline(g)[1]>s.hm[g][0]*.55)
        h=int(np.diff(b).max())-1 if len(b)>1 else 0; s.win=max(fill,(h+1)//2+1 if h else 0); s.memo={}      # 줄무늬와 점 글꼴: 기둥에서 비는 줄만큼은 메워 잰다
    def edges(s,S):
        l=np.full(s.n,np.inf); r=np.full(s.n,-np.inf)
        if not len(S): return l,r
        x0,y0,x1,y1=S.T; i=np.clip(np.floor((y0-s.y0)/s.step).astype(int),0,s.n-1); np.minimum.at(l,i,x0); np.maximum.at(r,i,x0)
        Y=s.Y[None]; a=y0[:,None]; b=y1[:,None]; m=((a<=Y)&(Y<b))|((b<=Y)&(Y<a)); d=np.where(y1==y0,1,y1-y0)[:,None]; x=x0[:,None]+(Y-a)/d*(x1-x0)[:,None]
        return np.minimum(l,np.where(m,x,np.inf).min(0)),np.maximum(r,np.where(m,x,-np.inf).max(0))
    def outline(s,g):
        if g in s.raw: return s.raw[g]
        t=s.f['glyf'][g] if 'glyf' in s.f else None
        if t is not None and t.isComposite():
            l=np.full(s.n,np.inf); r=np.full(s.n,-np.inf)
            for c in t.components:
                a,b=s.outline(c.glyphName); d=round(c.y/s.step); e=slice(max(0,-d),s.n-max(0,d)); z=slice(max(0,d),s.n-max(0,-d))
                l[z]=np.minimum(l[z],a[e]+c.x); r[z]=np.maximum(r[z],b[e]+c.x)
            s.raw[g]=l,r; return l,r
        p=RecordingPen(); s.gs[g].draw(p); S=[]; o=z=None
        for op,a in p.value:
            if op=='moveTo': o=z=a[0]; continue
            if op in('closePath','endPath'): q=[z]
            elif op=='lineTo': q=[a[0]]
            elif op=='curveTo': q=[tuple((1-t)**3*o[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)) for t in(.167,.333,.5,.667,.833,1)]
            else:
                q=[]; P=list(a); e0=o
                for j in range(len(P)-1):
                    e=P[j+1] if j==len(P)-2 else ((P[j][0]+P[j+1][0])/2,(P[j][1]+P[j+1][1])/2); q+=[tuple((1-t)**2*e0[k]+2*t*(1-t)*P[j][k]+t*t*e[k] for k in(0,1)) for t in(.25,.5,.75,1)]; e0=e
            for e in q: S.append((o[0],o[1],e[0],e[1])); o=e
        s.raw[g]=s.edges(np.array(S,float).reshape(-1,4)); return s.raw[g]
    def prof(s,c):
        """(왼쪽 여백, 오른쪽 여백). 잉크가 없는 높이는 inf"""
        return s.pg(s.cm[ord(c)])
    def pg(s,g):
        if g in s.memo: return s.memo[g]
        l,r=s.outline(g)
        if s.win:
            L,R=l.copy(),r.copy()
            for d in range(1,s.win+1): L[d:]=np.minimum(L[d:],l[:-d]); L[:-d]=np.minimum(L[:-d],l[d:]); R[d:]=np.maximum(R[d:],r[:-d]); R[:-d]=np.maximum(R[:-d],r[d:])
            l,r=L,R
        s.memo[g]=l,s.hm[g][0]-r; return s.memo[g]
    def stack(s,cs,i): return np.array([s.prof(c)[i] for c in cs])
def group(P,w,n,V=None):
    """옆모습 P(글자 x 높이)를 n묶음으로. 가까운 자리를 더 크게 친다. 씨앗은 가장 먼 것부터 잡아 늘 같은 답이 나온다.
    V는 본보기 글자들에게 얼마까지 다가갈 수 있는지(한 줄만 튀어나온 글자를 따로 가려낸다)"""
    m=P.shape[1]//3*3; X=P[:,:m].reshape(len(P),-1,3).min(2); X=np.round(100/(np.clip(X,-40,FAR)+110)*40)/40
    if V is not None: X=np.hstack([X,np.round(V*10)/10])
    U,inv=np.unique(X,axis=0,return_inverse=True); inv=inv.ravel(); W=np.bincount(inv,w)
    if len(U)<=n: return inv
    C=[int(np.argmax(W))]; d=((U-U[C[0]])**2).sum(1)
    while len(C)<n: i=int(np.argmax(d*np.sqrt(W))); C.append(i); d=np.minimum(d,((U-U[i])**2).sum(1))
    C=U[C]; near=lambda: ((C*C).sum(1)[None]-2*U@C.T).argmin(1)
    for _ in range(12):
        z=near()
        for i in range(n):
            q=z==i
            if q.any(): C[i]=(U[q]*W[q,None]).sum(0)/W[q].sum()
    z=near()[inv]; return np.unique(z,return_inverse=True)[1].ravel()
def need(a,b,D,step):
    """가장 가까운 거리가 D가 되게 하는 커닝. 모든 짝을 한꺼번에. D는 수 또는 짝마다의 표"""
    D=np.broadcast_to(np.asarray(D,float),(len(a),len(b))); o=np.full(D.shape,-np.inf); n=a.shape[1]; m=int(D.max()//step)
    for d in range(-m,m+1):
        e=np.where(abs(d*step)<=D,np.sqrt(np.maximum(0,D*D-(d*step)**2)),-np.inf); o=np.maximum(o,e-np.min(a[:,None,max(0,-d):n-max(0,d)]+b[None,:,max(0,d):n-max(0,-d)],-1))
    return o
def need1(a,b,D,step):
    """need와 같되 a와 b를 한 줄씩 짝지어 본다"""
    o=np.full(len(a),-np.inf); n=a.shape[1]; m=int(D//step)
    for d in range(-m,m+1): o=np.maximum(o,np.sqrt(max(0,D*D-(d*step)**2))-np.min(a[:,max(0,-d):n-max(0,d)]+b[:,max(0,d):n-max(0,-d)],-1))
    return o
def dist(a,b,step):
    """커닝 없이 가장 가까운 거리"""
    n=a.shape[1]; o=np.full((len(a),len(b)),np.inf); m=int(360//step)
    for d in range(-m,m+1):
        g=np.min(a[:,None,max(0,-d):n-max(0,d)]+b[None,:,max(0,d):n-max(0,-d)],-1); o=np.minimum(o,np.hypot(np.maximum(g,0),d*step)+np.minimum(g,0))
    return o
har=lambda g:1/np.mean(1/np.clip(g,12,2000),-1)
def solve(G,t,lo,hi):
    """har(G+k)=t가 되는 k"""
    lo=np.full(G.shape[:-1],float(lo)); hi=np.full(G.shape[:-1],float(hi))
    for _ in range(14): c=(lo+hi)/2; b=har(G+c[...,None])>t; hi=np.where(b,c,hi); lo=np.where(b,lo,c)
    return (lo+hi)/2
def snap(k,q): return np.round(k/q)*q
class Plan:
    """한 벌의 커닝"""
    def __init__(s,font,fam):
        s.o=SET[fam]; s.S=S=Sides(font,s.o['step'],s.o.get('fill',0)); s.u=S.k; s.hg=[chr(c) for c in range(0xAC00,0xD7A4) if c in S.cm]; s.fam=fam
        s.full=all(ord(c) in S.cm for c in SYL)
        if not s.full: return
        st=S.step; A={c:S.prof(c) for c in SYL}; L=[S.outline(S.cm[ord(c)]) for c in SYL]; ink=[np.flatnonzero(np.isfinite(l)) for l,_ in L]
        s.lo,s.hi=int(np.percentile([i[0] for i in ink],20)),int(np.percentile([i[-1] for i in ink],80))+1; s.band=slice(s.lo,s.hi)
        G=np.array([A[p[0]][1]+A[p[1]][0] for p in PAIRS]); s.T=float(np.median(har(G[:,s.band])))
        s.floor=float(np.percentile([dist(A[p[0]][1][None],A[p[1]][0][None],st)[0,0] for p in PAIRS],45))
        def ks(c):
            try: return len(c.encode('euc-kr'))==2
            except UnicodeError: return False
        w=np.array([1. if ks(c) else .06 for c in s.hg])+np.array([3.*(c in A) for c in s.hg]); s.R=S.stack(s.hg,1); s.L=S.stack(s.hg,0); pole=np.array([JU(c) in(1,3,5,7) for c in s.hg])
        reach=lambda P,i:np.clip(np.vstack([need(P[k:k+800],np.minimum(S.stack(REP[i],i),FAR),s.floor,st) for k in range(0,len(P),800)])/s.u,-240,0)/50
        VR,VL=reach(s.R,0),reach(s.L,1); z=np.zeros(len(s.hg),int); n1=N1//4; z[pole]=group(s.R[pole],w[pole],n1,VR[pole]); z[~pole]=group(s.R[~pole],w[~pole],N1-n1,VR[~pole])+n1; s.zr=np.unique(z,return_inverse=True)[1].ravel(); s.zl=group(s.L,w,N2,VL)
        s.tall=np.array([pole[s.zr==i][0] for i in range(s.zr.max()+1)]); s.w=w
        def mid(P,z): return np.array([np.median(np.repeat(np.minimum(P[z==i],FAR),np.ceil(w[z==i]).astype(int),0),0) for i in range(z.max()+1)])
        def low(P,z,c): return np.array([P[(z==i)&c].min(0) if ((z==i)&c).any() else np.full(P.shape[1],np.inf) for i in range(z.max()+1)])
        s.rm,s.lm=mid(s.R,s.zr),mid(s.L,s.zl); ok=w>=1; s.r1,s.l1=low(s.R,s.zr,ok),low(s.L,s.zl,ok); s.r0,s.l0=low(s.R,s.zr,w>0),low(s.L,s.zl,w>0)
    def hangul(s):
        o=s.o; u=s.u; st=s.S.step; G=s.rm[:,None,s.band]+s.lm[None,:,s.band]; h=har(G); f=s.floor
        a=np.where(h>1.25*s.T,solve(G,1.25*s.T,-300*u,0),0); a=np.minimum(0,np.maximum.reduce([a,need(s.rm,s.lm,f,st),need(s.r1,s.l1,f*.8,st),need(s.r0,s.l0,f*.6,st)]))*o['pull']; a=np.maximum(a,(-200 if o['pull']==1 else -110)*u)
        b=np.where(h<.72*s.T,solve(G,.72*s.T,0,90*u),0)*o['pull']
        if s.fam in WIDENED: b[s.tall]=0
        return snap(a+b,o['q'])
    def exact(s,K):
        """자주 붙는 짝(짝.txt)을 낱낱이 셈해, 묶음의 값 K와 두 눈금 넘게 다른 것만 [(앞, 뒤, 값)]으로. 묶음의 가운데와 먼 글자가 남긴 틈을 메운다"""
        o=s.o; u=s.u; st=s.S.step; f=s.floor; ix={c:i for i,c in enumerate(s.hg)}; p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'짝.txt')
        if not os.path.exists(p): return []
        B=[w for w in open(p,encoding='utf8').read().split() if w[0] in ix and w[1] in ix]; i=np.array([ix[w[0]] for w in B]); j=np.array([ix[w[1]] for w in B]); R,L=np.minimum(s.R[i],FAR),np.minimum(s.L[j],FAR); G=(R+L)[:,s.band]; h=har(G)
        a=np.where(h>1.25*s.T,solve(G,1.25*s.T,-300*u,0),0); a=np.minimum(0,np.maximum(a,need1(R,L,f,st)))*o['pull']; a=np.maximum(a,(-200 if o['pull']==1 else -110)*u); b=np.where(h<.72*s.T,solve(G,.72*s.T,0,90*u),0)*o['pull']
        if s.fam in WIDENED: b[s.tall[s.zr[i]]]=0
        k=snap(a+b,o['q']); d=np.abs(k-K[s.zr[i],s.zl[j]])>=2*o['q']; return [(s.S.cm[ord(w[0])],s.S.cm[ord(w[1])],int(v)) for w,v,x in zip(B,k,d) if x]
    def marks(s):
        """한글 곁에 오는 글자 [(글자, 이름)]. 한글 뒤에서 저절로 바뀌는 글자(.han)는 따로 센다"""
        S=s.S; N=set(S.f.getGlyphOrder()); o=[(c,S.cm[ord(c)]) for c in OTHER if ord(c) in S.cm and np.isfinite(S.pg(S.cm[ord(c)])[0]).any()]
        return o+[(c,g+'.han') for c,g in o if g+'.han' in N]
    def others(s):
        """한글 뒤의 글자(앞 묶음 x 부호), 한글 앞의 글자(부호 x 뒤 묶음). 자는 V, 곧 흔한 한글끼리의 가로 틈이다"""
        S=s.S; st=S.step; q=s.o['q']; u=s.u; s.ot=O=s.marks(); A={c:S.prof(c) for c in SYL}; V=s.V=float(np.clip(np.median([np.min(A[p[0]][1])+np.min(A[p[1]][0]) for p in PAIRS]),36*u,96*u)); out=[]
        for after,M,M1,M0 in((True,s.rm,s.r1,s.r0),(False,s.lm,s.l1,s.l0)):
            B=np.where(np.isfinite(M1).any(1)[:,None],M1,M0); hb=np.min(np.where(np.isfinite(B),B,FAR),1); K=np.zeros((len(M),len(O)))
            for j,(c,g) in enumerate(O):
                more=s.o.get('edge',{}).get(c,0) if (c in '〈《')==after else 0; m=S.pg(g)[0 if after else 1]-more; near,hmin,far=want(c,after); e=np.flatnonzero(np.isfinite(m)); e=slice(max(0,e[0]-int(60*u//st)),e[-1]+1+int(60*u//st)) if c in BAND else slice(None); mm=float(np.min(m)); d=need(np.minimum(B,FAR),np.minimum(m,FAR)[None],near*V,st)[:,0]; low=np.maximum(d,hmin*V-hb-mm); gap=np.min(M[:,e],1)+mm
                k=np.where(gap>far*V,np.maximum(np.maximum((.38 if c in '.,…‥' else .85)*(far*V-gap),np.minimum(0,low)),-(70 if c in BAND else 50)*u),0); K[:,j]=np.maximum(k,np.minimum(low,110*u))-more
            out.append(K)
        K=[np.round(k/q)*q for k in out]; return K[0],K[1].T
    def jamo(s):
        """홑낱자끼리(ㅋㅋㅋ, ㅎㅎㅎ, ㅠㅠ). 흔한 한글끼리의 사이에 맞춰 당기고, 붙는 짝은 벌린다"""
        S=s.S; st=S.step; u=s.u; J=[c for c in JAMO if ord(c) in S.cm and np.isfinite(S.prof(c)[0]).any()]
        if not J: return [],None
        R,L=S.stack(J,1),S.stack(J,0); on=np.isfinite(R)[:,None]|np.isfinite(L)[None]; G=np.minimum(R,FAR)[:,None]+np.minimum(L,FAR)[None]; w=on/np.maximum(1,on.sum(-1))[...,None]
        h=lambda k:1/(w/np.clip(G+k[...,None],12,2000)).sum(-1); lo=np.full(G.shape[:2],-240.*u); hi=np.full(G.shape[:2],90.*u)
        for _ in range(14): c=(lo+hi)/2; b=h(c)>1.1*s.T; hi=np.where(b,c,hi); lo=np.where(b,lo,c)
        k=np.maximum.reduce([(lo+hi)/2,need(np.minimum(R,FAR),np.minimum(L,FAR),s.V,st),.85*s.V-R.min(1)[:,None]-L.min(1)[None]]); q=s.o['q']; return [S.cm[ord(c)] for c in J],np.round(np.clip(k,-200*u,90*u)/q)*q
    def units(s):
        """숫자 뒤의 단위(60㎏, 84㎡)와 단위 뒤의 부호(5㎞, 12㎜). 숫자끼리의 사이를 자로 삼는다. 온각 칸에 앉은 단위의 양옆 빈 곳을 거둔다"""
        S=s.S; st=S.step; u=s.u; ok=lambda cs:[c for c in cs if ord(c) in S.cm and np.isfinite(S.prof(c)[0]).any()]; D,U,M=ok('0123456789/(['),ok(UNITS),ok('.,)]/-~!?'); out=[]
        if not D or not U: return out
        f=lambda cs,i:np.minimum(S.stack(cs,i),FAR); d=[np.min(S.prof(a)[1])+np.min(S.prof(b)[0]) for a in D[1:10] for b in D[1:10] if a!='1'!=b]; g=float(np.clip(np.median(d),30*u,110*u)); q=s.o['q']
        for A,B,n,h in((D,U,1.15,.8),(U,M,.95,.3)):
            a,b=f(A,1),f(B,0); k=np.maximum(need(a,b,n*g,st),h*g-a.min(1)[:,None]-b.min(1)[None]); k=np.minimum(k,1.35*g-a.min(1)[:,None]-b.min(1)[None]) if h>.5 else k; out.append(([S.cm[ord(c)] for c in A],[S.cm[ord(c)] for c in B],np.round(np.clip(k,-220*u,70*u)/q)*q))
        return out
BAND='.,…‥-–—~·:;“”‘’"\''      # 제 높이에서 잰 틈을 보는 부호
def want(c,after):
    """부호마다 바라는 사이(V의 몇 배): 가장 가까운 거리의 아랫한도, 가로 틈의 아랫한도, 이보다 벌어지면 당기는 윗한도"""
    if c in '.,…‥': return (.8,.12,1.15) if after else (1.,.8,1.5)
    if c in '-–—~·': return 1.25,1.1,1.7
    if c in ':;': return 1.2,1.05,1.45
    if c in '?!': return .85,.8,1.3
    if c in JAMO: return .95,.85,1.25
    if c in '“”‘’"\'': return .8,.3,1.2
    if c in '()[]{}「」『』〈〉《》【】〔〕«»‹›': return .75,.6,1.3
    return .8,.6,1.4
def table(G1,z1,G2,z2,K,gm):
    """갈래 커닝 한 표. 값이 같은 묶음은 하나로 합친다"""
    K=np.asarray(K,int); r,i=np.unique(K,axis=0,return_inverse=True); i=i.ravel(); c,j=np.unique(r,axis=1,return_inverse=True); j=j.ravel()
    z=np.flatnonzero(~c.any(0)); J=np.arange(c.shape[1])+1      # 뒤 글자의 0번 갈래는 '그 밖'
    if len(z): J=np.where(np.arange(len(J))==z[0],0,np.where(np.arange(len(J))>z[0],J-1,J))
    t=ot.PairPos(); t.Format=2; t.ValueFormat1=4; t.ValueFormat2=0; n2=J.max()+1; keep=[g for g,k in zip(G1,z1) if r[i[k]].any()]
    if not keep: return None
    R=[k for k in range(len(r)) if r[k].any()]; I={k:n for n,k in enumerate(R)}
    t.Coverage=ob.buildCoverage(keep,gm); t.ClassDef1=ot.ClassDef(); t.ClassDef1.classDefs={g:I[i[k]] for g,k in zip(G1,z1) if i[k] in I and I[i[k]]}; t.ClassDef2=ot.ClassDef(); t.ClassDef2.classDefs={g:int(J[j[k]]) for g,k in zip(G2,z2) if J[j[k]]}
    t.Class1Count=len(R); t.Class2Count=int(n2); t.Class1Record=[]
    for k in R:
        a=ot.Class1Record(); a.Class2Record=[]; v=np.zeros(n2,int); v[J]=c[k]
        for x in v: b=ot.Class2Record(); b.Value1=ob.buildValue({'XAdvance':int(x)}); b.Value2=None; a.Class2Record.append(b)
        t.Class1Record.append(a)
    t.size=(len(R),int(n2)); return t
def pairs(E,gm):
    """낱낱의 짝 [(앞, 뒤, 값)]을 한 표(PairPos 형식 1)로"""
    by={}
    for a,b,v in E: by.setdefault(a,{})[b]=v
    t=ot.PairPos(); t.Format=1; t.ValueFormat1=4; t.ValueFormat2=0; G=sorted(by,key=gm.__getitem__); t.Coverage=ob.buildCoverage(G,gm); t.PairSet=[]
    for g in G:
        q=ot.PairSet(); q.PairValueRecord=[]
        for b in sorted(by[g],key=gm.__getitem__): r=ot.PairValueRecord(); r.SecondGlyph=b; r.Value1=ob.buildValue({'XAdvance':by[g][b]}); r.Value2=None; q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord); t.PairSet.append(q)
    t.PairSetCount=len(t.PairSet); t.size=(len(G),len(E)); return t
def add(font,fam):
    """구워진 글꼴의 kern에 한글 갈래 표 셋을 더한다. 시험 굽기라 흔한 글자가 빠졌으면 건너뛴다"""
    if fam not in SET or 0xC774 not in font.getBestCmap(): return
    p=Plan(font,fam)
    if not p.full: print('  한글 커닝은 전체를 구울 때만 넣는다'); return
    gm=font.getReverseGlyphMap(); H=[p.S.cm[ord(c)] for c in p.hg]; A,B=p.others(); O=[g for c,g in p.ot]; n=np.arange(len(O)); K=p.hangul(); E1=p.exact(K); T=[table(H,p.zr,H,p.zl,K,gm),table(H,p.zr,O,n,A,gm),table(O,n,H,p.zl,B,gm)]
    J,Q=p.jamo()
    if J: j=np.arange(len(J)); T.append(table(J,j,J,j,Q,gm))
    for X,Y,Q in p.units(): T.append(table(X,np.arange(len(X)),Y,np.arange(len(Y)),Q,gm))
    g=font['GPOS'].table; k=[f for f in g.FeatureList.FeatureRecord if f.FeatureTag=='kern']
    for n_,t in enumerate(T):
        if t is None: continue
        t.own=set(O)      # 여기서 값을 정한 글자는 기능.follow가 건드리지 않는다
        l=ot.Lookup(); l.LookupType=2; l.LookupFlag=0; l.SubTable=[pairs(E1,gm),t] if n_==0 and E1 else [t]; l.SubTableCount=len(l.SubTable); g.LookupList.Lookup.append(l); g.LookupList.LookupCount=len(g.LookupList.Lookup)
        for f in {id(f.Feature):f.Feature for f in k}.values(): f.LookupListIndex.append(len(g.LookupList.Lookup)-1); f.LookupCount=len(f.LookupListIndex)
    print('  한글 커닝: 흔한 사이 %d, 아랫한도 %d, 부호의 자 %d, 낱낱의 짝 %d, 갈래'%(p.T,p.floor,p.V,len(E1)),[t.size for t in T if t is not None],flush=True)
    return p
OPENS='([{「『〈《【〔‹«'; CLOSES=')]}」』〉》】〕›»'; JOIN='-–—―_~=…‥·.'
def given(font,A,B):
    """kern에 든 값을 한꺼번에(앞 글자들 A x 뒤 글자들 B). 반환: (모두 더한 값, 첫 표가 준 값, 첫 표)"""
    g=font['GPOS'].table; I=next(f.Feature.LookupListIndex for f in g.FeatureList.FeatureRecord if f.FeatureTag=='kern'); ia={x:i for i,x in enumerate(A)}; ib={x:i for i,x in enumerate(B)}; S=np.zeros((len(A),len(B)),int); one=None
    x=lambda r:(getattr(r,'XAdvance',0) or 0) if r else 0
    for n in I:
        L=g.LookupList.Lookup[n]; V=np.zeros_like(S); done=np.zeros(S.shape,bool)
        for t in L.SubTable:
            t=getattr(t,'ExtSubTable',t); a=[c for c in t.Coverage.glyphs if c in ia]
            if not a: continue
            if t.Format==1:
                P=dict(zip(t.Coverage.glyphs,t.PairSet))
                for c in a:
                    for r in P[c].PairValueRecord:
                        j=ib.get(r.SecondGlyph)
                        if j is not None and not done[ia[c],j]: V[ia[c],j]=x(r.Value1); done[ia[c],j]=True
            else:
                M=np.array([[x(q.Value1) for q in r.Class2Record] for r in t.Class1Record],int); i=np.array([ia[c] for c in a]); W=M[np.array([t.ClassDef1.classDefs.get(c,0) for c in a])][:,np.array([t.ClassDef2.classDefs.get(c,0) for c in B])]
                V[i]=np.where(done[i],V[i],W); done[i]=True
        S+=V; one=(V,L) if one is None else one
    return S,one[0],one[1]
def apart(font,p):
    """커닝을 다 넣은 뒤의 마지막 손질. 로마자, 숫자, 부호의 모든 짝에서 먹과 먹의 가장 가까운 거리를 촘촘히 재어, 닿을 듯한 짝만 벌린다. 당기는 일은 없다
    로마자 커닝은 높이를 듬성듬성 재므로 가시처럼 뾰족한 끝(An, xi)을 놓칠 때가 있고, 한글 괄호와 로마자, 괄호와 괄호(》〈, 『T, 〉:)는 거기에 들어 있지 않다"""
    S=Sides(font,4); N=set(font.getGlyphOrder()); Q='!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~‘’“”„‚–—―…‥·•‹›«»「」『』〈〉《》【】〔〕、。₩€£¥°'; C={}
    for c,g in S.cm.items():
        if chr(c) in Q or chr(c).isalnum() and c<0x2000 and not 0x1100<=c<0x1200:
            for z in('','.han','.lat','.case','.num'):
                if g+z in N and np.isfinite(S.outline(g+z)[0]).any(): C.setdefault(g+z,(chr(c),z))
    G=sorted(C,key=font.getReverseGlyphMap().__getitem__); ch=[C[g][0] for g in G]; z=[C[g][1] for g in G]; R=np.minimum(np.array([S.hm[g][0]-S.outline(g)[1] for g in G]),FAR); L=np.minimum(np.array([S.outline(g)[0] for g in G]),FAR); K,K1,first=given(font,G,G)
    h=G.index(S.cm[ord('H')]); HH=float(-need(R[[h]],L[[h]],np.array([[0.]]),S.step)[0,0]); V=max(60*S.k,p.V); U=min(HH,V)      # HH: H와 H 사이, V: 한글과 한글 사이
    has=lambda s:np.array([c in s for c in ch]); o,c_,j=has(OPENS),has(CLOSES),has(JOIN); br=o|c_; D=np.full(K.shape,min(.5*HH,40*S.k)); D[br[:,None]|br[None]]=.55*U; D[c_[:,None]&o[None]]=.9*V; D[j[:,None]&j[None]]=0
    zz=np.array(z); no=(zz[:,None]!='')&(zz[None]!='')&(zz[:,None]!=zz[None]); lim=np.vstack([need(R[i:i+40],L,D[i:i+40],S.step) for i in range(0,len(G),40)]); q=5; new=np.ceil(lim/q)*q; w=(lim>K+2)&(D>0)&~no&np.isfinite(lim); add=np.where(w,np.minimum(new-K,150*S.k),0).astype(int)
    E=[(G[a],G[b],int(K1[a,b]+add[a,b])) for a,b in zip(*np.nonzero(add))]
    if E: first.SubTable.insert(0,pairs(E,font.getReverseGlyphMap())); first.SubTableCount=len(first.SubTable)
    v={}
    for a,b in zip(*np.nonzero(add)):
        if not z[a]+z[b]: v[ch[a]+ch[b]]=int(add[a,b])
    big=sorted(v,key=v.get,reverse=True); print('  닿을 듯한 짝 %d(글자로 %d) 벌림, HH %d 한글 %d, 괄호끼리 %d, 괄호 곁 %d, 그 밖 %d:'%(len(E),len(v),HH,V,.9*V,.55*U,min(.5*HH,40*S.k)),' '.join('%s%+d'%(x,v[x]) for x in big[:24]),flush=True); return v
