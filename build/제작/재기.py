"""구워진 글꼴을 재는 도구. 완성형 2,350자를 그림으로 그려 글자마다 잰다.
  python 재기.py ../글꼴/A.otf            수치와 약한 글자 순위를 찍고, 결과를 TMP/재기_A.json에 둔다
짙기: 온각 안에서 먹이 차지하는 몫 / 막힘: 24단위보다 좁은 흰 틈의 넓이 / 가는 획: 획 굵기 아래 5% / 윗선, 아랫선: 잉크의 맨 위와 맨 아래"""
import sys,os,json,math,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
TMP=os.environ.get('W2TMP') or os.path.join(tempfile.gettempdir(),'글꼴'); os.makedirs(TMP,exist_ok=True)
FREQ='이다는을의에가고하지은로도나사한리자기아어서들를그시인라대으해일과정게부수전스보제여관있니상장구성원공주적조안유용위만내소경실문방선세연신비동국간무생것회오모물우면없치건중재분었바마진요때미르까려거된저러계학발말금양할와단입행달심개음결산식반교체업명합법또터예드남더후두영속작많통본배특년외권점같화당차활운민토표집력출월길불데야강레트크번족호포감현찰언직럼날추책열설별령름눈높온근타임품살능각태참받역울잘파손습린키프환람글색블곳등네노버초급병석질류존카피알억째앞꽃격견결경곡곤골군굴궁귀규균극긴김깊깨꿈끝낌낮널넣녀논농늘님닌담답덕던델독돈돌돼둘뒤듯디뜻략량련례론료룡루륙률름릭립막망맞맡매맥머먹먼멀메멘몇목몸못묘묻밀및밖밝밤백뱅벌범벽변볼봄봉북붙빛빠빨뿐사삶상새샤섬섭셀셋셔손솔송쇄쇼술숙순숨숲쉬쉽슈슬슷승싶싸쌀쌍썼쓰쓸씨씩악암압액얘얻얼엄엇엔엘옆옛옥옮옷완왔왕왜외원웃웠윤율응잃읽잡잠잔접젊젝졌족좋죄죽준줄즈즉즐증질집짓짜짝째쪽찾채척천철첫청초촌총최추축춘충취측층칙친침칭컴켜코콘쿠크킨탄탈탐택털텍텔토톤투튼틀티틱팀팔패퍼펴편평폐폭폼표푸품풍플필핏하학함합항핵행향허험혁협형혜호혹혼홀홍확황횟효훈휴흐흑흔흘흥흩희흰힘'
FREQ=''.join(dict.fromkeys(FREQ))
def ks():
    o=[]
    for a in range(0xB0,0xC9):
        for b in range(0xA1,0xFF):
            try: c=bytes((a,b)).decode('euc-kr')
            except UnicodeError: continue
            if '가'<=c<='힣': o.append(c)
    return o
KS=ks()
def raster(path,chars,px=250):
    f=ImageFont.truetype(path,px); W=int(max(f.getlength(c) for c in chars))+20; H=int(px*1.16)+8; o=np.zeros((len(chars),H,W),bool)
    for i,c in enumerate(chars):
        im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((10,4+round(px*.94)),c,font=f,fill=255,anchor='ls'); o[i]=np.asarray(im)>127
    return o,[f.getlength(c) for c in chars]
def runs(A,ax):
    """축을 따라 이어진 참의 길이(그 자리에서)와, 양쪽이 거짓으로 막혔는지"""
    A=np.moveaxis(A,ax,-1); n=A.shape[-1]; F=np.zeros(A.shape,np.int16); B=np.zeros(A.shape,np.int16); c=np.zeros(A.shape[:-1],np.int16)
    for i in range(n): c=np.where(A[...,i],c+1,0); F[...,i]=c
    c=np.zeros(A.shape[:-1],np.int16)
    for i in range(n-1,-1,-1): c=np.where(A[...,i],c+1,0); B[...,i]=c
    idx=np.arange(n); lo=idx-F+1; hi=idx+B-1; ok=A&(lo>0)&(hi<n-1); L=np.where(A,F+B-1,0).astype(np.int16); return np.moveaxis(L,-1,ax),np.moveaxis(ok,-1,ax)
def measure(path,chars=None,px=250):
    chars=chars or KS; u=1000/px; R={}
    for s in range(0,len(chars),200):
        C=chars[s:s+200]; A,adv=raster(path,C,px); H=A.shape[1]
        hb,_=runs(A,2); vb,_=runs(A,1); th=np.minimum(hb,vb); hw,ho=runs(~A,2); vw,vo=runs(~A,1); big=9999; gw=np.minimum(np.where(ho,hw,big),np.where(vo,vw,big))
        for i,c in enumerate(C):
            a=A[i]; n=int(a.sum())
            if not n: R[c]=None; continue
            ys=np.flatnonzero(a.any(1)); xs=np.flatnonzero(a.any(0)); t=th[i][a]; g=gw[i][gw[i]<big]
            R[c]=dict(d=n/(adv[i]*px*.92),clog=float((g*u<24).sum()*u*u/1000),gap=float(np.percentile(g,4)*u) if g.size else 999.,thin=float(np.percentile(t,5)*u),thick=float(np.percentile(t,92)*u),top=float((4+px*.88-ys[0])*u),bot=float((4+px*.88-ys[-1]-1)*u),l=float((xs[0]-10)*u),r=float((adv[i]-(xs[-1]-9))*u))
    return R
def report(path,say=print):
    R=measure(path); R={c:r for c,r in R.items() if r}; name=os.path.basename(path).split('-')[0]; json.dump(R,open(os.path.join(TMP,'재기_%s.json'%name),'w'),ensure_ascii=False)
    com=[c for c in FREQ if c in R]; d={c:R[c]['d'] for c in R}; m=np.mean([d[c] for c in com]); s=np.std([d[c] for c in com]); say('%s 흔한 %d자의 짙기 평균 %.3f 편차 %.1f%%, 2350자 편차 %.1f%%'%(name,len(com),m,100*s/m,100*np.std(list(d.values()))/np.mean(list(d.values()))))
    T={}
    def top(k,label,key,rev,pool=com,n=24,f='%.0f'): o=sorted(pool,key=key,reverse=rev)[:n]; T[k]=o; say('  '+label+' '+' '.join(c+(f%key(c)) for c in o))
    top('light','옅은(흔한)',lambda c:d[c]/m*100,False); top('dark','짙은(흔한)',lambda c:d[c]/m*100,True); top('clog','좁은 틈(흔한)',lambda c:R[c]['clog'],True); top('clogk','좁은 틈(2350)',lambda c:R[c]['clog'],True,list(R)); top('thin','가는 획(흔한)',lambda c:R[c]['thin'],False)
    tm=np.median([R[c]['top'] for c in com]); bm=np.median([R[c]['bot'] for c in com]); say('  윗선 가운데값 %.0f, 아랫선 %.0f'%(tm,bm)); top('high','윗선 높은',lambda c:R[c]['top']-tm,True,n=16); top('low','윗선 낮은',lambda c:R[c]['top']-tm,False,n=16); top('deep','아랫선 낮은',lambda c:R[c]['bot']-bm,False,n=16); top('up','아랫선 높은',lambda c:R[c]['bot']-bm,True,n=16)
    return R,T
if __name__=='__main__':
    for p in sys.argv[1:]: report(p)
