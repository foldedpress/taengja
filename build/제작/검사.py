"""구운 글꼴을 글자마다 뜯어 본다(파일 검사). 보기 좋은지는 보지 않는다
  python 검사.py [../글꼴/A.otf ...]      비우면 여덟 벌 모두
윤곽: 빈 글자, 잔 조각(넓이 60 아래), 겹친 윤곽, 뒤집힌 방향, 같은 점이 거듭된 곳, 스스로 엇갈린 윤곽, 정수가 아닌 점, 칸을 벗어난 한글
표: 글자 수, 온각과 풀어 쓴 한글, 기능, 커닝, 세로쓰기, 높이 값, 이름, 라이선스, 크기"""
import sys,os,glob,time,base
from multiprocessing import Pool
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
_F={}
def flat(v):
    C=[]; k=[]; dup=0; frac=0; o=None
    for op,a in v:
        for x,y in a: frac+=x!=int(x) or y!=int(y)
        if op=='moveTo':
            if k: C.append(k)
            k=[a[0]]; o=a[0]
        elif op=='lineTo': dup+=a[0]==o; k.append(a[0]); o=a[0]
        elif op=='curveTo':
            dup+=a[2]==o and a[0]==o
            for i in range(1,7): t=i/6; k.append(tuple((1-t)**3*o[j]+3*t*(1-t)**2*a[0][j]+3*t*t*(1-t)*a[1][j]+t**3*a[2][j] for j in(0,1)))
            o=a[2]
    if k: C.append(k)
    return C,dup,frac
area=lambda k:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(k,k[1:]+k[:1]))/2
def _init(p): f=base.face(p); _F.update(gs=f.getGlyphSet(),hm=f['hmtx'],asc=f['OS/2'].usWinAscent,desc=f['OS/2'].usWinDescent)
def _one(a):
    import pathops
    n,han=a; r=RecordingPen(); _F['gs'][n].draw(r)
    if not r.value: return n,['빈 글자'] if han else []
    C,dup,frac=flat(r.value); e=[]; A=[area(k) for k in C]
    if dup: e.append('같은 점')
    if frac: e.append('정수 아님')
    if any(abs(x)<60 for x in A): e.append('잔 조각')
    p=pathops.Path(); q=p.getPen(glyphSet=_F['gs']); r.replay(q); s=pathops.Path(p); s.simplify(fix_winding=True,keep_starting_points=False)
    from fontTools.pens.areaPen import AreaPen
    a=AreaPen(_F['gs']); r.replay(a); b=AreaPen(_F['gs']); s.draw(b); a0,b0=a.value,abs(b.value)      # 바깥이 왼쪽으로 돌아야 넓이가 양수다
    if a0<0: e.append('뒤집힘')
    elif abs(a0-b0)>max(60,a0*.0015): e.append('겹침이나 방향 %d'%(a0-b0))
    ys=[y for k in C for x,y in k]; xs=[x for k in C for x,y in k]
    if max(ys)>_F['asc'] or -min(ys)>_F['desc']: e.append('높이 넘침')
    if han and (min(xs)<-25 or max(xs)>_F['hm'][n][0]+25): e.append('칸 넘침')
    if len(C)>60: e.append('윤곽 %d'%len(C))
    return n,e
def one(p):
    t0=time.time(); f=base.face(p); cm=f.getBestCmap(); rev={}; [rev.setdefault(n,c) for c,n in cm.items()]; names=f.getGlyphOrder(); bad={}
    with Pool(int(os.environ.get('W2P',2)),_init,(p,)) as P:
        for n,e in P.imap_unordered(_one,[(n,0xAC00<=rev.get(n,0)<=0xD7A3) for n in names],chunksize=200):
            for x in e: bad.setdefault(x.split(' -')[0] if x[:2]!='겹침' else '겹침이나 방향',[]).append(chr(rev[n]) if n in rev else n)
    o=f['OS/2']; h=f['hhea']; feat=lambda t:sorted({r.FeatureTag for r in f[t].table.FeatureList.FeatureRecord}) if t in f else []; nm=lambda i,l:str(f['name'].getName(i,3,1,l) or '-')
    print('■',os.path.basename(p),'%.2fMB'%(os.path.getsize(p)/1e6),'글자',len(cm),'윤곽',len(names),'한글',sum(0xAC00<=c<=0xD7A3 for c in cm),'풀어 쓴 한글',all(c in cm for c in(0x1100,0x1161,0x11A8)))
    print('  이름',nm(1,0x409),'/',nm(1,0x412),nm(5,0x409),'굵기',o.usWeightClass,'심기',o.fsType,'라이선스',nm(14,0x409)); print('  높이 hhea',h.ascent,h.descent,'typo',o.sTypoAscender,o.sTypoDescender,'win',o.usWinAscent,o.usWinDescent,'yMax',f['head'].yMax,'yMin',f['head'].yMin,'대문자',o.sCapHeight,'소문자',o.sxHeight)
    print('  기능',' '.join(feat('GSUB')),'|',' '.join(feat('GPOS')),'| 세로','vhea' in f and 'VORG' in f,'| 줄 맞춤',getattr(f['CFF '].cff.topDictIndex[0],'FDArray',[f['CFF '].cff.topDictIndex[0]])[0].Private.rawDict.get('BlueValues') if 'CFF ' in f else '-')
    han={f['hmtx'][cm[c]][0] for c in range(0xAC00,0xD7A4) if c in cm}; print('  한글 폭',sorted(han)[:6],'숫자 폭',len({f['hmtx'][cm[c]][0] for c in range(48,58)}),'가지')
    print('  흠',{k:(len(v),''.join(x if len(x)==1 else ' '+x for x in v[:24])) for k,v in bad.items()} or '없음','%.0f초'%(time.time()-t0),flush=True); return bad
if __name__=='__main__':
    for p in sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../글꼴/*.otf'))): one(p)
