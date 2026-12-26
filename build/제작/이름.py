# 글꼴 이름표에 적는 것. 판 번호, 만든 사람, 영문 소개, 소개 쪽의 주소. 굽는 도구(base.build)가 읽는다
VER='1.000'
BY='Folded Press'; WHO='Han Haram'; SITE='https://notjust.co.kr/'
AI='Made with AI (Claude); direction and selection by Han Haram.'
INFO={      # 영문 이름: 소개 쪽 주소의 끝, 영문 소개
'Gwiyal':('gwiyal','A Hangul display face written with one flat brush held at a single angle. Horizontals skim the edge and stay thin, verticals press the full face and turn heavy.'),
'Gawitbap':('gawitbap','Hangul cut out of paper with straight snips only. There are no curves and no exact right angles, and a repeated syllable is cut again in a slightly different shape.'),
'Siltteugi':('siltteugi','One line of even weight, bent and looped into Hangul. Short strokes turn into loops, and where two lines cross the lower one breaks.'),
'Baramtteok':('baramtteok','Hangul blown up from the inside. Outer corners swell round, inner corners pinch into creases, and stacked strokes press against each other like balloons.'),
'Taengja':('taengja','A Hangul serif face (myeongjo) grown like a thorn tree. Long strokes are branches and short strokes are the thorns on them. Made for running text as well as titles.'),
'Daritdol':('daritdol','A Hangul stencil face drawn with ruler and compass. Heavy blocks are parted by vertical slits of a single width, like stepping stones across a stream.'),
'Daenggi':('daenggi','One ribbon folded and woven into letters. The black front runs along every horizontal and the striped back turns up on every vertical.'),
'Sotdae':('sotdae','A narrow, tall Hangul face with its waist dropped to the lower third. Crossbars settle on that waist, the base or the top wherever they can, and the siot forks into two legs like a pole.'),
}
def credit(en):
    """이름표 8번부터 12번까지"""
    s=INFO.get(en); return dict(manufacturer=BY,designer=WHO,designerURL=SITE,**(dict(description=s[1]+' '+AI,vendorURL=SITE+s[0]+'/') if s else {}))
