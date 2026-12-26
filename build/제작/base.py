# 공통: 글꼴 파일 만들기
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('W2OUT') or os.path.join(HERE,'..','글꼴'); os.makedirs(OUT,exist_ok=True)
from 이름 import VER,credit      # 판 번호와 만든 사람, 소개
OFL='This Font Software is licensed under the SIL Open Font License, Version 1.1. https://openfontlicense.org'
SAME={0x2027:0xB7,0xFF65:0xB7,0x2219:0xB7,0x22C5:0xB7,0x30FB:0x318D,0x2764:0x2665,0x25EF:0x25CB,0x3007:0x25CB}      # 다른 문서에서 따라오는 가운뎃점과 동그라미, 하트. 같은 그림을 나눠 쓰니 사이도 같다
def gn(c): return 'space' if c==32 else 'uni%04X'%c if c<0x10000 else 'u%X'%c
def cid(f):
    """CFF를 CID(Adobe-Identity-0)로 묶는다. 윤곽, 힌트, 글자 차례는 그대로다. 이름으로 묶어 두면 인디자인이 로마자 글꼴로 읽어서, 글꼴 이름이 영문으로 뜨고 세로쓰기에서 말줄임표가 줄 왼쪽에 눕는다(2026-12-25 인디자인 2027에서 잼)"""
    from fontTools.cffLib import FDSelect,FDArrayIndex,FontDict,CharStrings
    cff=f['CFF '].cff; td=cff.topDictIndex[0]; cs=[td.CharStrings[g] for g in td.charset]; n=len(cs); pr=td.Private; ids=['.notdef']+['cid%05d'%i for i in range(1,n)]
    fd=FontDict(); fd.FontName=cff.fontNames[0]+'-Hangul'; fd.Private=pr; arr=FDArrayIndex(); arr.strings=None; arr.GlobalSubrs=td.GlobalSubrs; arr.append(fd)
    sel=FDSelect(); sel.format=3; sel.gidArray=[0]*n; new=CharStrings(None,None,td.GlobalSubrs,None,sel,arr)
    for k,c in zip(ids,cs): c.private=pr; c.fdSelectIndex=0; new.charStrings[k]=c
    for k in('Encoding','Private'):
        td.rawDict.pop(k,None)
        if hasattr(td,k): delattr(td,k)
    td.ROS=('Adobe','Identity',0); td.CIDFontVersion=0; td.CIDCount=n; td.charset=ids; td.CharStrings=new; td.FDArray=arr; td.FDSelect=sel
def names(p):
    """글자 이름을 적어 두는 파일. CID로 묶은 글꼴에는 이름이 남지 않는다"""
    d=os.path.dirname(os.path.abspath(p)); s=os.path.join(d,'..','제작'); return os.path.join(s if os.path.isdir(s) else d,'이름표',os.path.splitext(os.path.basename(p))[0]+'.txt')
def face(p,**k):
    """구운 글꼴을 글자 이름과 함께 연다. 적어 둔 이름표가 없거나 이 글꼴과 맞지 않으면 코드가 있는 글자에만 이름을 붙인다"""
    from fontTools.ttLib import TTFont
    f=TTFont(p,**k); td=f['CFF '].cff.topDictIndex[0] if 'CFF ' in f else None
    if td is None or not hasattr(td,'ROS'): return f
    cm=TTFont(p,lazy=True).getBestCmap(); id_={}; [id_.setdefault(g,gn(c)) for c,g in cm.items() if SAME.get(c) not in cm]; o=list(td.charset); q=names(p); n=open(q).read().split('\n') if os.path.exists(q) else []
    if len(n)!=len(o) or any(id_.get(g,k_)!=k_ for g,k_ in zip(o,n)): n=[id_.get(g,g) for g in o]; print('이름표가 맞지 않아 코드로만 이름을 붙임',os.path.basename(p),flush=True)
    f.setGlyphOrder(n); td.charset=n; td.CharStrings.charStrings={k_:i for i,k_ in enumerate(n)}; return f
def swift():
    """풀어 쓴 한글을 묶는 규칙 만여 줄을 넣을 때 feaLib이 앞의 규칙을 줄마다 다시 훑지 않게 한다. 결과는 같다"""
    from itertools import islice
    from fontTools.otlLib.builder import AnySubstBuilder as A
    if getattr(A,'swift',False): return
    def can(s,m):
        if m is None: return True
        n=getattr(s,'seen_',0)
        for k,v in islice(reversed(s.mapping.items()),len(s.mapping)-n):
            if k[0]!=s.SUBTABLE_BREAK_: s.liga_=getattr(s,'liga_',False) or len(k)>1; s.many_=getattr(s,'many_',False) or len(v)>1
        s.seen_=len(s.mapping); return not(getattr(s,'many_',False) and any(len(k)>1 for k in m)) and not(getattr(s,'liga_',False) and any(len(v)>1 for v in m.values()))
    A.can_add_mapping=can; A.swift=True
def rules(private,vert,xh):
    """밑줄 윗선, 줄 굵기, 취소선 윗선. 밑줄은 한글 바닥보다 44 아래에 긋고, 굵기는 이 벌의 가로획을 따르되 굵은 벌에서 너무 무겁지 않게 한다"""
    hw=(private or {}).get('StdHW') or 80; t=min(hw,round(40+hw*.28)); H=vert[0] if vert else None; y0,y1=(H.Y0,H.Y0+H.H) if H else (-100,800)
    return round(y0)-44,t,round(.65*(y0+y1)/2+.35*xh/2+t/2)
def build(en,ko,style,upm,asc,desc,glyphs,adv,kern=None,ttf=False,extra=None,italic=0,weight=400,cap=0,xh=0,ver=VER,fea='',vert=None,private=None,alts=None,width=5):
    """glyphs: {codepoint: charstring 또는 glyf}, extra: {이름: (글자, 폭)}"""
    glyphs={c:g for c,g in glyphs.items() if SAME.get(c) not in glyphs}      # 같은 그림을 나눠 쓰는 코드는 따로 그린 것이 있어도 뺀다
    cps=sorted(glyphs); order=['.notdef']+list(extra or {})+[gn(c) for c in cps]
    fb=FontBuilder(upm,isTTF=ttf); fb.setupGlyphOrder(order)
    fb.setupCharacterMap({**{a:gn(b) for a,b in SAME.items() if b in glyphs},**{c:gn(c) for c in cps}})
    G={gn(c):g for c,g in glyphs.items()}; G['.notdef']=glyphs[0x25A1] if 0x25A1 in glyphs else glyphs[32]
    M={gn(c):adv[c] for c in cps}; M['.notdef']=adv.get(0x25A1,adv[32])
    for k,(g,w) in (extra or {}).items(): G[k]=g;M[k]=w
    ps=en.replace(' ','')+'-'+style; under,thick_,strike=rules(private,vert,xh)
    if ttf:
        fb.setupGlyf(G); t=fb.font['glyf']
        fb.setupHorizontalMetrics({n:(M[n],getattr(t[n],'xMin',0) or 0) for n in order})
    else:
        fb.setupCFF(ps,{'FullName':en+' '+style,'FamilyName':en,'Weight':style,'UnderlinePosition':under-thick_//2,'UnderlineThickness':thick_},G,private or {})
        fb.setupHorizontalMetrics({n:(M[n],0) for n in order})
        cs=fb.font['CFF '].cff.topDictIndex[0].CharStrings
        top=asc; low=desc
        for n in order:
            b=cs[n].calcBounds(cs); fb.font['hmtx'][n]=(M[n],round(b[0]) if b else 0)
            if b: top=max(top,int(b[3])+1); low=max(low,int(-b[1])+1)      # 윈도가 악센트와 내리긋기를 자르지 않게
    if vert:
        import 기능
        cs=fb.font['CFF '].cff.topDictIndex[0].CharStrings; fea+=기능.base(vert[0]); 기능.vertical(fb,vert[0],order,vert[1],{n:cs[n].calcBounds(cs) for n in order})
    fb.setupHorizontalHeader(ascent=asc,descent=-desc,lineGap=0)
    R=style=='Regular'; I=style=='Italic'; B=style=='Bold'; ribbi=R or I or B
    cp='Copyright (c) 2026, foldedpress.'
    def nm(f): return dict(familyName=f if ribbi else f+' '+style,styleName=style if ribbi else 'Regular',uniqueFontIdentifier=ver+';'+ps,fullName=f+' '+style,version='Version '+ver,psName=ps,copyright=cp,licenseDescription=OFL,licenseInfoURL='https://openfontlicense.org',sampleText='다람쥐 헌 쳇바퀴에 타고파',typographicFamily=f,typographicSubfamily=style,**credit(en))
    e=nm(en);k=nm(ko)
    if ribbi:      # 묶음 이름은 굵기가 네 갈래를 넘을 때만 적는다
        for d in(e,k): d.pop('typographicFamily'); d.pop('typographicSubfamily')
    fb.setupNameTable({a:{'en':e[a],'ko':k[a]} for a in e})
    N=fb.font['name']; N.names=[r for r in N.names if r.platformID]      # 매킨토시 로마자로 못 적는 보기글이 남기는 자투리는 뺀다
    if 'ltag' in fb.font: del fb.font['ltag']
    from fontTools.ttLib import newTable
    mt=newTable('meta'); mt.data={'dlng':'Kore, Latn','slng':'Kore, Latn'}; fb.font['meta']=mt      # 한글과 로마자를 그린 글꼴이라고 알린다
    fb.setupOS2(version=4,sTypoAscender=asc,sTypoDescender=-desc,sTypoLineGap=0,usWinAscent=asc if ttf else top,usWinDescent=desc if ttf else low,usWeightClass=weight,usWidthClass=width,
        sCapHeight=cap,sxHeight=xh,fsType=0,yStrikeoutPosition=strike,yStrikeoutSize=thick_,ySubscriptXSize=650,ySubscriptYSize=600,ySubscriptXOffset=0,ySubscriptYOffset=75,ySuperscriptXSize=650,ySuperscriptYSize=600,ySuperscriptXOffset=0,ySuperscriptYOffset=350,achVendID='FOLD',fsSelection=(1 if I else 32 if B else 64)|128,
        ulUnicodeRange1=(1<<0)|(1<<1)|(1<<28),ulUnicodeRange2=(1<<(52-32))|(1<<(56-32)),ulCodePageRange1=1|(1<<19))
    o=fb.font['OS/2']; o.recalcUnicodeRanges(fb.font); o.recalcCodePageRanges(fb.font)
    o.panose.bFamilyType=2; o.panose.bWeight=min(11,max(2,round(weight/100)+1)); o.panose.bProportion=8 if width<3 else 3; fb.font['head'].macStyle=2 if I else 1 if B else 0
    fb.setupPost(italicAngle=-italic,keepGlyphNames=False,underlinePosition=under,underlineThickness=thick_); fb.font['head'].fontRevision=float(ver)
    if kern:
        import hankern
        ls='languagesystem DFLT dflt;languagesystem latn dflt;languagesystem hang dflt;\n'
        if isinstance(kern,dict):
            by={}
            for (a,b),v in kern.items(): by.setdefault((gn(a),v),[]).append(gn(b))
            pos=''.join(f' enum pos {a} [{" ".join(bs)}] {v};\n' for (a,v),bs in by.items())
        else: pos=''.join(' pos [%s] [%s] %d;\n'%(' '.join(map(gn,a)),' '.join(map(gn,b)),v) for a,b,v in kern)      # 묶음끼리
        swift(); addOpenTypeFeaturesFromString(fb.font,ls+fea+'feature kern {\n'+pos+'} kern;')
        from fontTools.otlLib.maxContextCalc import maxCtxFont
        fb.font['OS/2'].usMaxContext=maxCtxFont(fb.font); plan=hankern.add(fb.font,en)      # 한글이 든 커닝: 구워진 윤곽을 재어 갈래로
        if alts: import 기능; 기능.follow(fb.font,alts)      # 돌려 쓰는 글자는 본디 글자의 커닝을 따른다
        if plan: hankern.apart(fb.font,plan)      # 끝으로 닿을 듯한 짝만 벌린다
    if ttf:   # 힌트 없는 글꼴이라고 밝혀 둔다. 이 프로그램이 짧으면 프리타입이 자동 힌팅을 걸어 줄마다 굵기가 달라진다
        from fontTools.ttLib import newTable
        from fontTools.ttLib.tables.ttProgram import Program
        pr=newTable('prep'); pr.program=Program(); pr.program.fromAssembly(['PUSHW[]','511','SCANCTRL[]','PUSHB[]','4','SCANTYPE[]','PUSHB[]','0','POP[]','PUSHB[]','0','POP[]']); fb.font['prep']=pr
        ga=newTable('gasp'); ga.gaspRange={0xFFFF:0x000A}; ga.version=1; fb.font['gasp']=ga
        fb.font['maxp'].maxStackElements=max(fb.font['maxp'].maxStackElements,4)
    p=os.path.join(OUT,ps+('.ttf' if ttf else '.otf')); q=os.path.join(os.environ.get('W2TMP',OUT),'.%s_%d'%(ps,os.getpid())); fb.save(q)      # 다 굽고 나서 한 번에 바꿔 놓는다
    if not ttf:
        import cffsubr
        from fontTools.ttLib import TTFont
        f=TTFont(q,recalcBBoxes=False); o=f.getGlyphOrder(); cid(f); f.save(q+'c'); f=TTFont(q+'c',recalcBBoxes=False); cffsubr.subroutinize(f); f.save(q+'b'); os.remove(q); os.remove(q+'c'); q+='b'
        t=names(p); os.makedirs(os.path.dirname(t),exist_ok=True); open(t+'.new','w').write('\n'.join(o)); os.replace(t+'.new',t)
    import shutil; shutil.copyfile(q,p+'.new'); os.replace(p+'.new',p); os.remove(q)
    print(ps,len(cps),'자',round(os.path.getsize(p)/1e6,2),'MB',flush=True); return p
