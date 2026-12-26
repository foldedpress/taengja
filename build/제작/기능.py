"""글자 바꿔 끼우기와 세로쓰기: 고정폭 숫자(tnum), 대문자 높이에 맞춘 부호(case), 위아래첨자(sups, subs, sinf), 분수(frac), 서수(ordn), 세로쓰기 부호(vert)와 세로 너비 표"""
from pathops import Path,PathOp
ROT='「」『』〈〉《》【】〔〕（）［］｛｝()[]{}〜～－＿—–―…‥｢｣〝〟'; DOTS='、。，．'; QUO='“”‘’'
CASE='()[]{}‹›«»-–—·:'
def gn(c): return 'space' if c==32 else 'uni%04X'%c
# 풀어 쓴 한글(맥의 파일 이름이 이렇게 적힌다). 낱자를 따로 넣고 음절로 다시 묶는다
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG='ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
def loose(): return [(0x1100+i,c) for i,c in enumerate(CHO)]+[(0x1161+i,c) for i,c in enumerate(JUNG)]+[(0x11A8+i,c) for i,c in enumerate(JONG)]
def compose():
    a=[' sub uni%04X uni%04X by uni%04X;'%(0x1100+i,0x1161+j,0xAC00+(i*21+j)*28) for i in range(19) for j in range(21)]
    b=[' sub uni%04X uni%04X by uni%04X;'%(0xAC00+k*28,0x11A7+t,0xAC00+k*28+t) for k in range(399) for t in range(1,28)]
    return 'feature ccmp {\nlookup han1 {\n%s\n} han1;\nlookup han2 {\n%s\n} han2;\n} ccmp;\n'%('\n'.join(a),'\n'.join(b))
def box(H):
    """(한글 칸 너비, 세로 너비, 세로 원점 높이, 한글 몸의 세로 가운데)"""
    # 세로로 쌓이면 가로획끼리 마주 보아 더 붙어 보이니, 가로쓰기의 글자 사이보다 넓게 둔다
    h=getattr(H,'H',900); y=getattr(H,'Y0',-100); va=getattr(H,'VA',0) or round(h+max(80,(H.ADV-getattr(H,'W',H.ADV-60))*2,h*.13 if H.ADV<h*.6 else 0)); return H.ADV,va,round(y+h/2+va/2),y+h/2
def narrow(q,c,A):
    """아주 좁은 벌의 세로쓰기 괄호: 누이면 글자보다 넓어지니 곧은 가운데를 덜어 내 글자 너비에 맞춘다"""
    from vec import op,rect,orient
    b=q.bounds; w=b[2]-b[0]; corner=c in '「」『』｢｣'; t=A*(.62 if corner else .96)
    if c in DOTS+'〜～－＿—–―…‥~' or w<=t: return q
    if c in '〈〉《》': k=t/w; q=q.transform(k,0,0,1,A/2-(b[0]+b[2])/2*k,0)
    else:
        d=w-t; m=(b[0]+b[2])/2; cut=lambda x0,x1,s:op(q,rect(x0,b[1]-9,x1,b[3]+9),PathOp.INTERSECTION).transform(1,0,0,1,s,0)
        q=orient(op(cut(b[0]-9,m-d/2+.5,d/2),cut(m+d/2-.5,b[2]+9,-d/2),PathOp.UNION)); b=q.bounds; q=q.transform(1,0,0,1,(A*.97-b[2] if c in '「『｢' else A*.03-b[0]) if corner else A/2-(b[0]+b[2])/2,0)
    return q
def slash(G,D):
    """분수 빗금의 양옆. 위첨자와 아랫수가 빗금과 고르게 떨어지게 숫자 열의 가운뎃값으로 정하고, 가장 가까운 짝도 닿지 않게 한다. D: 아랫수 모양들"""
    from 채움 import clear,slab
    f=G[0x2044][0]; b=f.bounds; f=f.transform(1,0,0,1,-b[0],0); l=G[ord('l')][0]; z=slab(l,(l.bounds[1]+l.bounds[3])*.4); g=max(30,(z[0][1]-z[0][0])*.2 if z else 30); N=[G[ord(c)] for c in '⁰¹²³⁴⁵⁶⁷⁸⁹']; pick=lambda v:max(sorted(v)[len(v)//2],max(v)-g*.45)
    a=pick([clear(p,f,g)-w for p,w in N]); e=max(a+pick([clear(f,q,g) for q in D]),max(clear(p,q,g*.7)-w for p,w in N for q in D)); G[0x2044]=(f.transform(1,0,0,1,round(a),0),round(e))
def make(G,H,m):
    """G: 코드 -> (모양, 폭). 반환: 더 넣을 글자 {이름: (모양, 폭)}, fea 글, 세로 너비 {이름: 값}"""
    X={}; F=[]; V={gn(c):round(w) for c,(p,w) in G.items() if p is None}; C=m.CAP; A,VA,VO,VC=box(H); has=lambda s:all(ord(c) in G for c in s)
    if has('0123456789'):
        w=max(G[ord(c)][1] for c in '0123456789'); r=[]
        for c in '0123456789': p,q=G[ord(c)]; X[gn(ord(c))+'.tnum']=(p.transform(1,0,0,1,(w-q)/2,0),w); r.append(' sub %s by %s.tnum;'%(gn(ord(c)),gn(ord(c))))
        F.append(('tnum',r))
    r=[]; hb=G[72][0].bounds if 72 in G else (0,0,0,C)      # 로마자의 바닥이 0이 아닌 벌도 있다
    for c in CASE:
        if ord(c) not in G: continue
        p,w=G[ord(c)]; b=p.bounds; d=round((hb[1]+hb[3])/2-(b[1]+b[3])/2)
        if abs(d)>=8: X[gn(ord(c))+'.case']=(p.transform(1,0,0,1,0,d),w); r.append(' sub %s by %s.case;'%(gn(ord(c)),gn(ord(c))))
    if r: F.append(('case',r))
    pair=lambda a,b:[' sub %s by %s;'%(gn(ord(x)),gn(ord(y))) for x,y in zip(a,b) if ord(x) in G and ord(y) in G]
    F.append(('sups',pair('0123456789n','⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ'))); s=pair('0123456789','₀₁₂₃₄₅₆₇₈₉'); F.append(('subs',s)); F.append(('sinf',s)); F.append(('ordn',pair('ao','ªº')))
    fr=''
    if has('0123456789/⁄⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉'):      # 13/16처럼 아무 수나 분수로. 날짜가 다치지 않게 빗금 앞 넉 자리까지만 본다
        fl=hb[1] if abs(hb[1])>=12 else 0      # 로마자를 한글에 맞춰 내린 벌은 아랫수도 그 바닥에 선다
        for c,q in zip('0123456789','₀₁₂₃₄₅₆₇₈₉'): p,w=G[ord(q)]; X[gn(ord(c))+'.dnom']=(p.transform(1,0,0,1,0,fl-p.bounds[1]+min(0,G[ord(c)][0].bounds[1]-fl)*.58),w)
        slash(G,[X[gn(ord(c))+'.dnom'][0] for c in '0123456789'])
        D=' '.join(gn(ord(c)) for c in '0123456789'); N=' '.join(gn(ord(c)) for c in '⁰¹²³⁴⁵⁶⁷⁸⁹'); B=' '.join(gn(ord(c))+'.dnom' for c in '0123456789')
        fr='lookup NUMR { sub [%s] by [%s]; } NUMR;\nlookup DNOM { sub [%s] by [%s]; } DNOM;\nfeature frac {\n lookup FA {\n%s\n } FA;\n lookup FB { sub [%s] uni002F\' by uni2044; } FB;\n lookup FC { sub [uni2044 %s] [%s]\' lookup DNOM; } FC;\n} frac;\n'%(D,N,D,B,'\n'.join('  sub [%s]\' lookup NUMR%s [uni002F uni2044];'%(D,' [%s]'%D*k) for k in range(4)),N,B,D)
    r=[]
    for c in dict.fromkeys(ROT+DOTS+QUO):
        if ord(c) not in G or G[ord(c)][0] is None: continue
        p,w=G[ord(c)]; k=gn(ord(c))+'.vert'; b=p.bounds
        if c in DOTS: q=p.transform(1,0,0,1,A*.80-(b[0]+b[2])/2,VO-VA*.17-(b[1]+b[3])/2); V[k]=VA if c in '、。' else round(VA*.5)
        elif c in QUO: q=p.transform(0,-1,1,0,A/2-VC,VO); q=q.transform(1,0,0,1,min(0,A*.96-q.bounds[2]),0); V[k]=round(w)      # 세우면 여는 따옴표가 칸 위에 붙어 다음 글자와 멀어진다. 괄호처럼 눕혀 글자 오른쪽 어깨에 붙인다
        else: q=p.transform(0,-1,1,0,A/2-(b[1]+b[3])/2 if c in '—–―…‥〜～－' or c in '()[]{}（）［］｛｝「」『』〈〉《》【】〔〕｢｣' and abs((b[1]+b[3])/2-VC)<140 and c not in '「」『』｢｣' else A/2-VC,VO); V[k]=round(w); q=narrow(q,c,A) if A<500 else q
        X[k]=(q,A); r.append(' sub %s by %s;'%(gn(ord(c)),k))
    if r: F.append(('vert',r+['#BACK'])); F.append(('vrt2',r+['#BACK']))      # 한글에 앉힌 부호를 세로 꼴로 되돌리는 줄이 들어간다(settle)
    fea=''.join('feature %s {\n%s\n} %s;\n'%(t,'\n'.join(r),t) for t,r in F if r); return X,fr+(compose() if 0x1100 in G and 0xD7A3 in getattr(m,'ALL',(0xD7A3,)) else '')+'#SEAT\n'+fea,V
def seat(H):
    """흔한 글자로 본 한글의 바닥과 꼭대기"""
    from statistics import median
    from core import dc
    b=[H.syl(*dc(c)).bounds for c in '다는로를고서요이니까은']; return median(x[1] for x in b),median(x[3] for x in b)
def quotes(G,H,m):
    """따옴표의 윗선을 한글 윗선에 맞춘다. 큰글자보다는 70 넘게 올리지 않는다"""
    lo,hi=seat(H); k=[c for c in '“”‘’"\'' if ord(c) in G]
    if not k: return
    d=round(min(hi,m.CAP+70)-max(G[ord(c)][0].bounds[3] for c in k))
    if d>=12:
        for c in k: p,w=G[ord(c)]; G[ord(c)]=(p.transform(1,0,0,1,0,d),w)
def settle(G,H,m,fea,more=()):
    """한글 뒤의 부호를 한글에 앉힌다. 마침표와 쉼표와 줄임표는 한글 바닥 가까이 내리고, 느낌표와 물음표는 한글 키에 맞춰 조금 키우고, 줄표와 물결표는 한글 허리에 맞춘다.
    로마자와 숫자 뒤에서는 본디 글자 그대로다. fN.py의 SEAT로 바꾼다: low(바닥까지 내리는 몫), bang(키우는 배율), mid(줄표를 옮길지)
    fea: make가 돌려준 글. 앉히기는 음절을 묶은 뒤, 고정폭 숫자나 세로쓰기보다 먼저 한다
    반환: 더 넣을 글자 {이름: (모양, 폭)}, 앉히기를 끼운 fea 글"""
    o=dict(dict(low=.8,bang=1.14,mid=True),**getattr(m,'SEAT',{})); X={}; lo,hi=seat(H); mid=(lo+hi)/2
    if ord('.') not in G: return X,fea
    d=round((G[ord('.')][0].bounds[1]-lo)*o['low']); S=[]; M=[]; Z=[]
    if d>=12:
        for c in '.,…‥':
            if ord(c) in G: p,w=G[ord(c)]; e=min(d,round(p.bounds[1])+236); X[gn(ord(c))+'.han']=(p.transform(1,0,0,1,0,-e),w); X[gn(ord(c))+'.lat']=(p,w); G[ord(c)]=(p.transform(1,0,0,1,0,-round(e/2)),w); S.append(c); Z.append(c)      # 기능을 읽지 못하는 프로그램에서는 가운데쯤에 앉는다
        k=o['bang']
        for c in '!?‼⁇⁈⁉':
            if ord(c) in G: p,w=G[ord(c)]; t=p.bounds; X[gn(ord(c))+'.han']=(p.transform(k,0,0,k,0,-d-t[1]*(k-1)),round(w*k)); S.append(c)
    if o['mid']:
        for c in '-–—~·':
            if ord(c) in G:
                p,w=G[ord(c)]; t=p.bounds; e=mid-(t[1]+t[3])/2
                if 12<=abs(e)<=100: X[gn(ord(c))+'.han']=(p.transform(1,0,0,1,0,round(e)),w); M.append(c)
    T=[]      # 쌍점은 앞 글자의 허리에 맞춘다. 한글 뒤에서는 한글의 허리, 숫자 사이(3:15)에서는 숫자의 허리
    if o['mid'] and 58 in G:
        t=G[58][0].bounds; e=round(mid-(t[1]+t[3])/2); z=[G[x][0].bounds for x in range(48,58) if x in G]; u=round(sum(b[1]+b[3] for b in z)/2/len(z)-(t[1]+t[3])/2) if z else 0
        if e>=12:
            for c in ':;':
                if ord(c) in G: p,w=G[ord(c)]; X[gn(ord(c))+'.han']=(p.transform(1,0,0,1,0,e),w); T.append(c)
        if u>=12: p,w=G[58]; X['uni003A.num']=(p.transform(1,0,0,1,0,u),w)
    if not S+M+T: return X,fea
    n=lambda s,z='':' '.join(gn(ord(c))+z for c in s); han=' '.join([gn(c) for c in [*range(0xAC00,0xD7A4),*range(0x3131,0x3164)] if c>=0xAC00 or c in G]+sorted(more)); cl=n([c for c in ')]}”’"\'」』》〉】〕' if ord(c) in G]); r=[]; f='@HAN=[%s];\n'%han
    f+='lookup SEAT { sub [%s] by [%s]; } SEAT;\n'%(n(S+M+T),n(S+M+T,'.han'))
    al=n(S+M+T); ah=n(S+M+T,'.han'); wa=n(M+T); lat=n([c for c in map(chr,sorted(G)) if (c.isalnum() and ord(c)<0x2000 and not 0x1100<=ord(c)<0x1200) or c in '%₩€£¥$&@°']); f+='@LAT=[%s];\n'%lat
    r+=[" sub @HAN [%s]' lookup SEAT;"%al," sub @HAN [%s] [%s]' lookup SEAT;"%(cl,al)," sub [%s] [%s]' lookup SEAT;"%(ah,al)," sub [%s] [%s] [%s]' lookup SEAT;"%(ah,cl,al)]      # 어서오세요~! 밤!~ 밤—— “밤!”.
    if wa: r+=[" sub @HAN space [%s]' lookup SEAT;"%wa]      # 밤 — 낮, 제목 : 이름
    if M: r+=[" ignore sub @LAT [%s]', @LAT space [%s]';"%(n(M),n(M))," sub [%s]' lookup SEAT @HAN;"%n(M)," sub [%s]' lookup SEAT space @HAN;"%n(M)]      # 줄머리의 - 항목
    if 'uni003A.num' in X: f+='lookup TIME { sub uni003A by uni003A.num; } TIME;\n'; r+=[" sub [%s] uni003A' lookup TIME [%s];"%(n('0123456789'),n('0123456789'))]
    if Z:
        f+='lookup RISE { sub [%s] by [%s]; } RISE;\n'%(n(Z),n(Z,'.lat')); r+=[" sub @LAT [%s]' lookup RISE;"%n(Z)," sub @LAT [%s] [%s]' lookup RISE;"%(cl,n(Z))," sub [%s] [%s]' lookup RISE;"%(n(Z,'.lat'),n(Z))," sub [%s]' lookup SEAT @HAN;"%n(Z)," sub [%s]' lookup SEAT [%s] @HAN;"%(n(Z),n(Z))," sub [%s]' lookup SEAT [%s] [%s] @HAN;"%(n(Z),n(Z),n(Z))]      # ...그리고
    back=' sub [%s] by [%s];'%(n(S+M+T,'.han'),' '.join(gn(ord(c))+('.vert' if c in ROT+DOTS else '') for c in S+M+T)); back+='\n sub uni003A.num by uni003A;' if 'uni003A.num' in X else ''; back+='\n sub [%s] by [%s];'%(n(Z,'.lat'),' '.join(gn(ord(c))+('.vert' if c in ROT+DOTS else '') for c in Z)) if Z else ''
    return X,fea.replace('#SEAT\n',f+'feature calt {\n lookup SETTLE {\n%s\n } SETTLE;\n} calt;\n'%'\n'.join(r)).replace('#BACK',back)
def ks(): return [chr(c) for c in range(0xAC00,0xD7A4) if _euc(chr(c))]
def _euc(c):
    try: return len(c.encode('euc-kr'))==2      # 파이썬은 완성형 밖의 글자도 여덟 바이트로 적어 준다
    except UnicodeEncodeError: return False
def calt(cs,rest,K=60):
    """같은 글자가 가까이에서 되풀이될 때만 다르게 그린 글자를 쓴다(싹둑싹둑, 하하하, 싹둑 싹둑). 보통 글줄은 본디 글자 그대로다
    글자마다 규칙을 두면 느려지므로 흔한 차례로 K묶음에 나눠 담아, 같은 묶음이 두 칸 안에(낱말 사이는 건너뛰고 세 칸 안에) 있으면 바꾼다
    cs: 흔한 차례의 코드들, rest: 사이에 낄 수 있는 이름들"""
    n=lambda c,k:gn(c)+('.a%d'%k if k else ''); f='@ANY=[%s];\n'%' '.join(rest+[n(c,k) for c in cs for k in(1,2)]); r=[]
    for k in(1,2): f+='lookup TURN%d { sub [%s] by [%s]; } TURN%d;\n'%(k,' '.join(n(c,0) for c in cs),' '.join(n(c,k) for c in cs),k)
    for i in range(K):
        b=cs[i::K]; f+=''.join('@B%d_%d=[%s];\n'%(i,k,' '.join(n(c,k) for c in b)) for k in(0,1)); o,a='@B%d_0'%i,'@B%d_1'%i
        for g in(' ',' space '):
            r+=[' sub %s %s%s%s\' lookup TURN2;'%(a,o,g,o),' sub %s %s%s%s\' lookup TURN2;'%(o,a,g,o),' sub %s%s%s\' lookup TURN1;'%(o,g,o),' sub %s @ANY%s%s\' lookup TURN1;'%(o,g,o)]
    f+='feature calt {\n lookup ROUND {\n%s\n } ROUND;\n} calt;\n'%'\n'.join(r)
    for k in(1,2): f+='feature ss0%d {\n featureNames { name "Alternate drawing %d"; name 3 1 0x412 "%s"; };\n lookup TURN%d;\n} ss0%d;\n'%(k,k,''.join('\\%04x'%ord(c) for c in '다르게 그린 글자 %d'%k),k,k)      # 손으로 고르고 싶을 때
    return f+'feature aalt {\n%s\n} aalt;\n'%'\n'.join(' sub %s from [%s %s];'%tuple(n(c,k) for k in(0,1,2)) for c in cs)
def copy1(t,alts,gm):
    """낱낱의 짝 표에도 돌려 쓰는 글자끼리의 짝을 함께 넣는다"""
    from hankern import pairs
    E=[(g,r.SecondGlyph,r.Value1.XAdvance) for g,q in zip(t.Coverage.glyphs,t.PairSet) for r in q.PairValueRecord]; f=lambda g:[g]+list(alts.get(g,()))
    n=pairs([(x,y,v) for a,b,v in E for x in f(a) for y in f(b)],gm); t.Coverage,t.PairSet,t.PairSetCount=n.Coverage,n.PairSet,n.PairSetCount
def follow(font,alts):
    """alts: {본디 이름: [돌려 쓰는 이름들]}. 짝 표의 묶음에 돌려 쓰는 글자를 본디 글자와 함께 넣는다"""
    if 'GPOS' not in font: return
    gm=font.getReverseGlyphMap()
    for l in font['GPOS'].table.LookupList.Lookup:
        for t in l.SubTable:
            t=getattr(t,'ExtSubTable',t)
            if getattr(t,'Format',0)==1 and hasattr(t,'size'): copy1(t,alts,gm); continue
            if getattr(t,'LookupType',2)!=2 or getattr(t,'Format',0)!=2: continue
            a=t.ClassDef1.classDefs; b=t.ClassDef2.classDefs; c=set(t.Coverage.glyphs)
            for g,z in alts.items():
                z=[x for x in z if x not in getattr(t,'own',())]
                if g in c: c.update(z); a.update({x:a[g] for x in z} if g in a else {})
                if g in b: b.update({x:b[g] for x in z})
            t.Coverage.glyphs=sorted(c,key=gm.__getitem__)
def base(H):
    """기준선 표. 인디자인 같은 조판 프로그램이 전각 상자(ideo)와 글자 상자(icfb, icft)를 이 값으로 잡는다"""
    h=getattr(H,'H',900); y=getattr(H,'Y0',-100); v='%d %d %d 0'%(y,y+h,round(y+h/2-500))
    return 'table BASE {\n HorizAxis.BaseTagList icfb icft ideo romn;\n HorizAxis.BaseScriptList %s;\n} BASE;\n'%', '.join('%s %s %s'%(t,b,v) for t,b in(('DFLT','ideo'),('grek','romn'),('hang','ideo'),('hani','ideo'),('kana','ideo'),('latn','romn')))
def vertical(fb,H,order,V,bounds):
    """세로쓰기 표. bounds: 이름 -> 겉크기"""
    A,VA,VO,_=box(H); wide=round((getattr(H,'W',A-60)+240)/2); fb.setupVerticalHeader(ascent=wide,descent=-wide,lineGap=0); fb.setupVerticalMetrics({n:(V.get(n,VA),round(VO-bounds[n][3]) if bounds.get(n) else 0) for n in order}); fb.setupVerticalOrigins({},VO)
