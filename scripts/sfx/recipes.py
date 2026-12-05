# name: (hard?, [(layer, t_of_peak, gain_dB, {opts})])
T = 0.55  # ult hit time
B = lambda fam: [(f'old:bite{fam}', 0.05, 0, {}), ('boom', 0.05, -3, {'cut': .2, 'sat': 14}), ('crackWood', 0.05, -8, {'cut': .1}), ('crunch', 0.05, -9, {'cut': .14, 'hp': 1500})]
R = {
 # 물기·타격 — 자주 나니 짧고 단단하게
 **{f'bite{f}': (True, B(f)) for f in ['Beetle', 'Centipede', 'Mantis', 'Dragonfly', 'Bee', 'Ant', 'Spider', 'Butterfly']},
 'hit':     (True, [('boom', .05, -2, {'cut': .2, 'sat': 14}), ('crackWood', .05, -4, {'cut': .12}), ('crunch', .05, -6, {'cut': .18, 'hp': 1500})]),
 'hitBig':  (True, [('thump', .05, 0, {'cut': .3}), ('crackWood', .05, -3, {'cut': .25}), ('boom', .05, -4, {'cut': .35, 'sat': 12})]),
 'crit':    (True, [('shatter', .05, -2, {'cut': .35}), ('crackWood', .05, 0, {'cut': .25}), ('boom', .05, -3, {'cut': .45, 'sat': 12}), ('shing', .07, -6, {'cut': .4})]),
 'hurt':    (True, [('boom', .05, 0, {'cut': .25, 'sat': 14}), ('thump', .05, -4, {'cut': .2, 'lp': 3000}), ('crunch', .05, -10, {'cut': .15})]),
 'hurtBig': (True, [('thump', .05, 0, {'cut': .35, 'lp': 3500}), ('boom', .05, -2, {'cut': .45, 'sat': 12}), ('crunch', .05, -6, {'cut': .25})]),
 'block':   (True, [('shing', .05, -2, {'cut': .35, 'rate': .8}), ('thump', .05, -4, {'cut': .2})]),
 'kill':    (True, [('crunch', .05, 0, {'cut': .4}), ('crackRock', .05, -3, {'cut': .35}), ('boom', .05, -5, {'cut': .45, 'sat': 12}), ('shatter', .08, -8, {'cut': .3})]),
 'crush':   (True, [('crunch', .05, 0, {}), ('crackRock', .05, 0, {}), ('boom', .05, -3, {'cut': .5, 'sat': 12}), ('debris', .14, -6, {'cut': .5})]),
 'impact':  (True, [('thump', .05, 0, {}), ('boom', .05, 0, {'cut': .6, 'sat': 12}), ('debris', .1, -5, {'cut': .5})]),
 'slam':    (True, [('march', .05, 0, {'first': 1, 'cut': .45}), ('boom', .05, 0, {'cut': .7, 'sat': 12}), ('crackRock', .05, -3, {}), ('debris', .12, -4, {'cut': .6})]),
 'land':    (True, [('boom', .05, 0, {'cut': .3, 'sat': 14}), ('debris', .08, -6, {'cut': .35})]),
 # 움직임
 'dash':     (False, [('whooshBig', .2, 0, {'pre': .2, 'cut': .3}), ('skitter', .2, -8, {'pre': .15, 'cut': .2})]),
 'wingDash': (False, [('whooshBig', .2, 0, {'pre': .2, 'cut': .3, 'rate': 1.15}), ('wings', .2, -4, {'pre': .2, 'cut': .2})]),
 'flit':     (False, [('wings', .15, -2, {'pre': .15, 'cut': .15, 'rate': 1.2})]),
 'windup':   (False, [('riser', .5, 0, {'pre': .5, 'cut': .02}), ('scrape', .5, -10, {'pre': .3, 'cut': .05, 'fi': .25})]),
 'windupWing': (False, [('riser', .5, -2, {'pre': .5, 'cut': .02}), ('wings', .5, -4, {'pre': .45, 'cut': .05, 'fi': .35})]),
 'heave':    (True, [('scrape', .2, 0, {'pre': .2, 'cut': .2}), ('thump', .4, -3, {'cut': .25})]),
 'brace':    (True, [('thump', .05, 0, {'cut': .3, 'lp': 3000}), ('scrape', .1, -6, {'pre': .05, 'cut': .2})]),
 'skill':    (True, [('whooshBig', .18, 0, {'pre': .18, 'cut': .2}), ('thump', .2, -3, {'cut': .25})]),
 # 계열 기술: 휙 → 계열 소리 → 타격
 'skillBeetle':    (True, [('whooshBig', .2, -2, {'pre': .2, 'cut': .2}), ('scrape', .22, -5, {'pre': .1, 'cut': .3}), ('thump', .22, 0, {'cut': .3}), ('crackWood', .22, -3, {'cut': .25}), ('boom', .22, -3, {'cut': .5, 'sat': 12})]),
 'skillCentipede': (True, [('skitter', .25, -2, {'pre': .25, 'cut': .2}), ('whip', .27, 0, {}), ('thump', .27, -4, {'cut': .25})]),
 'skillMantis':    (True, [('whooshBig', .18, -3, {'pre': .18, 'cut': .15, 'rate': 1.2}), ('slash', .2, 0, {}), ('shing', .22, -4, {'cut': .35})]),
 'skillDragonfly': (True, [('wings', .25, -2, {'pre': .25, 'cut': .2}), ('whooshBig', .25, 0, {'pre': .2, 'cut': .25, 'rate': 1.1}), ('whip', .28, -4, {})]),
 'skillBee':       (True, [('swarm', .3, -2, {'pre': .3, 'cut': .05}), ('whip', .3, 0, {}), ('shatter', .31, -10, {'cut': .25})]),
 'skillAnt':       (True, [('skitter', .15, -10, {'pre': .15, 'cut': .05}), ('march', .15, 0, {'first': 1, 'cut': .35}), ('boom', .15, -3, {'cut': .3, 'sat': 14}), ('crunch', .17, -5, {'cut': .25})]),
 'skillSpider':    (True, [('twang', .15, 0, {}), ('whip', .15, 0, {}), ('boom', .15, -3, {'cut': .35, 'sat': 14})]),
 'skillButterfly': (False, [('flutter', .2, 0, {'pre': .2, 'cut': .3}), ('gust', .2, -3, {'pre': .2, 'cut': .3}), ('bellRise', .25, -10, {'pre': .25, 'cut': .2})]),
 # 필살기: 모으기(0~0.55초) → 큰 타격 → 잔향
 'ultBeetle':    (True, [('riser', T, 0, {'pre': .5, 'cut': .02}), ('scrape', T - .05, -6, {'pre': .3, 'cut': .05, 'fi': .2}), ('boom', T, 0, {'sat': 12}), ('crackRock', T, 0, {}), ('thump', T, -2, {}), ('debris', T + .12, -2, {}), ('gong', T, -12, {'cut': .6})]),
 'ultCentipede': (True, [('skitter', T, -2, {'pre': .5, 'cut': .05}), ('riser', T, -6, {'pre': .5, 'cut': .02}), ('boom', T, 0, {'sat': 12}), ('whip', T, 0, {}), ('crunch', T + .05, -2, {}), ('debris', T + .15, -4, {})]),
 'ultMantis':    (True, [('whooshBig', .3, -3, {'pre': .3, 'cut': .1}), ('slash', .32, -2, {'rate': 1.1}), ('slash', .44, -1, {}), ('slash', T, 0, {'rate': .9}), ('shing', T, -2, {}), ('boom', T, -2, {'sat': 12}), ('crackWood', T, -3, {})]),
 'ultDragonfly': (True, [('wings', T, -2, {'pre': .5, 'cut': .05, 'fi': .3}), ('riser', T, -4, {'pre': .5, 'cut': .02}), ('whooshBig', T, 0, {'pre': .25, 'cut': .3}), ('boom', T, 0, {'sat': 12}), ('whip', T, -3, {}), ('gust', T + .05, -6, {'pre': .05, 'cut': .5})]),
 'ultBee':       (True, [('swarm', T, -1, {'pre': .5, 'cut': .05}), ('riser', T, -6, {'pre': .5, 'cut': .02}), ('boom', T, 0, {'sat': 12}), ('whip', T, 0, {}), ('shatter', T, -4, {})]),
 'ultAnt':       (True, [('march', .2, -4, {'first': 1, 'cut': .3, 'rate': 1.1}), ('march', .38, -2, {'first': 1, 'cut': .3, 'rate': 1.05}), ('march', T, 0, {'first': 1, 'cut': .4}), ('boom', T, 0, {'sat': 12}), ('crackRock', T, -2, {}), ('debris', T + .12, -3, {})]),
 'ultSpider':    (True, [('twang', .3, -3, {}), ('riser', T, -6, {'pre': .4, 'cut': .02}), ('twang', T, 0, {'rate': .8}), ('whip', T, -2, {}), ('boom', T, 0, {'sat': 12}), ('crunch', T + .04, -4, {})]),
 'ultButterfly': (False, [('flutter', T, -2, {'pre': .45, 'cut': .2}), ('riser', T, -4, {'pre': .5, 'cut': .02}), ('gust', T, -3, {'pre': .1, 'cut': .5}), ('gong', T, -2, {}), ('boom', T, -4, {'sat': 12}), ('bellRise', T + .3, -6, {'pre': .3, 'cut': .2})]),
 # 진화·먹이
 'molt':   (False, [('bellRise', .6, -2, {'pre': .6, 'cut': .1}), ('riser', .6, -8, {'pre': .5, 'cut': .02}), ('gong', .6, -4, {}), ('boom', .6, -6, {'sat': 12})]),
 'eatBig': (True, [('chompBig', .03, 0, {'pre': .015, 'cut': .3}), ('thump', .03, -8, {'cut': .15})]),
}

DECAY = {**{f'bite{f}': .09 for f in ['Beetle','Centipede','Mantis','Dragonfly','Bee','Ant','Spider','Butterfly']},
         'hit': .08, 'hurt': .09, 'block': .1, 'hitBig': .14, 'crit': .18, 'hurtBig': .14, 'kill': .18, 'land': .12, 'brace': .1,
         'eat': .07, 'eatBig': .1, 'skill': .15}
