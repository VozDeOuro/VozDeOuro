"""Draw Toronto at dusk on a two-pixel grid. Run from the repository root."""
from collections import defaultdict
from pathlib import Path
from random import Random
from math import sqrt

rng = Random(416)
CYCLE = 90  # page-wide loop: ambient motion plays in the first ~14 s, then the scene holds


def flicker(name, prop, values, start, period, until=14):
    """Keyframes that step through values every period seconds, then hold the first value."""
    pct = lambda t: f'{100 * t / CYCLE:.2f}%'
    frames, t, i = [f'0%{{{prop}:{values[0]}}}'], start, 0
    while t < until:
        i += 1
        frames.append(f'{pct(t)}{{{prop}:{values[i % len(values)]}}}')
        t += period
    frames.append(f'{pct(t)},100%{{{prop}:{values[0]}}}')
    return f'@keyframes {name} {{{"".join(frames)}}}'


STYLE = '\n'.join([
    flicker('wink', 'opacity', ['1', '.25'], .7, .7),
    flicker('wink2', 'opacity', ['1', '.3'], 1.5, .9, 12),
    flicker('glint', 'transform', ['translateX(0)', 'translateX(2px)', 'translateX(4px)', 'translateX(2px)'], .4, .4),
    f'.stars {{animation:wink {CYCLE}s steps(1,end) infinite}}',
    f'.lights {{animation:wink2 {CYCLE}s steps(1,end) infinite}}',
    f'.water {{animation:glint {CYCLE}s steps(1,end) infinite}}',
    '@media (prefers-reduced-motion:reduce){.stars,.lights,.water{animation:none}}'])
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="264" viewBox="0 0 800 264">
<title>Lucas Carvalho · Security Automation Engineer · Toronto</title>
<desc>Pixel art of the CN Tower and the dome by Lake Ontario under a rising moon.</desc>
<style>
%s
</style>
<clipPath id="frame"><rect width="800" height="264" rx="12"/></clipPath>
<g clip-path="url(#frame)"><g transform="scale(2)" shape-rendering="crispEdges">''' % STYLE]
ink, night, deep, dusk, purple, lilac, sage, cream = (
    '#10091F','#1A0B2E','#2D1B4E','#543480','#9865CF','#B895DD','#A3B596','#F6EBE3')
paths = defaultdict(list)

def box(x,y,w,h,color):
    paths[color].append(f'M{x} {y}h{w}v{h}h-{w}z')

def paint(cls=''):
    if cls:
        svg.append(f'<g class="{cls}">')
    for color, parts in paths.items():
        svg.append(f'<path fill="{color}" d="{"".join(parts)}"/>')
    paths.clear()
    if cls:
        svg.append('</g>')

def star(x,y,c):
    box(x-2,y,5,1,c)
    box(x,y-2,1,5,c)

# Stepped, atmospheric sky, with a darker reading area to the west.
box(0,0,400,132,night)
for y,x,c in [(24,298,'#271542'),(44,280,'#382059'),(61,264,'#4E2B73'),
              (74,238,'#714295'),(83,212,purple),(91,0,lilac)]:
    for j in range(y,110,3):
        start=max(0,x-(j-y)*2+rng.randrange(-7,8))
        box(start,j,400-start,3,c)
paint()
for x,y,w,c in [(216,13,59,deep),(347,25,58,deep),(246,54,43,dusk),
                (100,86,35,deep),(112,78,72,deep),(162,88,87,dusk),(364,41,53,dusk)]:
    for i in range(4):
        box(x+i*6,y-i*2,w-i*12 if w>i*12 else 2,2,c)
        box(x-rng.randint(5,20),y,10,1,c)
paint()
for _ in range(96):
    x,y=rng.randrange(400),rng.randrange(83)
    if not (12<x<236 and 18<y<79):
        box(x,y,1,1,rng.choice([purple,lilac,dusk]))
paint()
for x,y in [(17,12),(85,16),(185,9),(276,27),(392,8),(254,44),(357,12),(137,83)]:
    star(x,y,rng.choice([sage,lilac,cream]))
paint('stars')
# Moon and thin clouds.
for i in range(-33,34):
    r=round(sqrt(33.3**2-i*i))
    box(322-r,54+i,2*r,1,'#CED6B2' if i<1 else sage)
paint()
for x,y,w in [(278,52,26),(289,56,20),(345,46,25),(338,60,38),(280,65,63),(293,70,58)]:
    box(x,y,w,1,dusk)
    box(x+9,y-2,w//2,1,dusk)
paint()
# The far shore, the financial district and the condominium towers.
for layer,base,side in [(0,dusk,'#704399'),(1,deep,dusk),(2,ink,deep)]:
    x=-2
    while x<400:
        w=rng.randrange(5,15)
        h=rng.randrange(5,15)
        if x>235:
            h+=rng.randrange(4,24)
        if layer==2:
            h=h//2
        y=108-h
        box(x,y,w,h,base)
        box(x,y,max(1,w//4),h,side)
        box(x+2,y-2,w-4,2,base)
        if rng.random()<.3:
            box(x+3,y-5,1,4,base)
        x+=w+rng.randrange(1,4)
    paint()
    if layer==1:
        for x,y,w in [(263,65,13),(280,72,10),(337,51,14),(354,60,12),(374,48,13),(389,76,11)]:
            box(x,y,w,108-y,deep)
            box(x,y,3,108-y,dusk)
            box(x+2,y-3,w-4,3,deep)
            box(x+3,y-3,w-6,1,lilac)
            if x==374:
                box(x+6,y-18,1,16,deep)
                box(x+6,y-19,1,1,cream)
            paint()
            for j in range(y+2,99,3):
                for k in range(x+2,x+w-1,3):
                    if rng.random()<.62:
                        box(k,j,2,1,rng.choice([sage,purple,lilac,dusk]))
            paint()
for _ in range(155):
    x=rng.randrange(400)
    box(x,rng.randrange(102,108),rng.randrange(1,4),1,rng.choice([sage,lilac,purple]))
paint('lights')
# CN Tower mast, restaurant, and concrete legs.
box(309,8,1,26,ink)
for j in range(11,31,5):
    box(309,j,1,2,cream)
box(309,7,1,1,'#FF6EC7')
box(308,26,3,17,ink)
box(307,32,5,4,ink)
for y,w in [(40,3),(42,6),(44,10),(46,12),(48,11),(50,9),(52,6),(54,4)]:
    box(309-w,y,2*w+1,2,ink)
for j in range(56,108,4):
    r=3+(j-56)**2//300
    box(309-r,j,2*r+1,4,ink)
paint()
box(299,46,21,1,lilac)
for x in range(301,320,3):
    box(x,48,2,1,sage)
box(305,43,9,1,purple)
box(308,57,1,43,dusk)
box(310,61,1,36,purple)
paint()
# Dome
for j in range(15):
    r=round(24*sqrt(1-((14-j)/15)**2))
    box(277-r,91+j,2*r,1,lilac if j<7 else purple)
    box(277-r,93+j,2*r,1,deep)
    paint()
for j in range(8):
    box(268-j*2,94+j,2,1,purple)
    box(281+j,94+j,2,1,dusk)
box(0,106,400,6,ink)
paint()
for x in range(0,400,4):
    box(x,108,2,1,rng.choice([purple,dusk,sage,lilac]))
paint()
box(0,112,400,20,night)
paint()
for _ in range(185):
    x,y=rng.randrange(400),rng.randrange(112,132)
    box(x,y,rng.randrange(2,16),1,rng.choice([deep,deep,dusk] if y<123 else [deep,night]))
paint()
for _ in range(68):
    x,y=rng.randrange(400),rng.randrange(112,129)
    box(x,y,rng.randrange(1,8),1,rng.choice([dusk,purple,lilac if y<120 else dusk]))
for y in range(112,130,2):
    box(314+rng.randrange(-8,7),y,rng.randrange(4,20),1,sage)
paint('water')
svg.append('''</g>
<g font-family="Arial, Liberation Sans, sans-serif">
<text x="36" y="96" fill="#F6EBE3" font-size="62" font-weight="700" letter-spacing="-2.6">Lucas Carvalho</text>
<text x="39" y="136" fill="#B895DD" font-size="29" font-weight="600" letter-spacing="-.6">Security Automation Engineer</text>
<path transform="translate(40 152) scale(2)" fill="#A3B596" fill-rule="evenodd" d="M2 0h5v1h1v1h1v5H8v1H7v1H6v1H5v1H4v-1H3V9H2V8H1V7H0V2h1V1h1zM3 3v3h3V3z"/>
<text x="67" y="172" fill="#A3B596" font-size="26" font-weight="600">Toronto</text>
</g></g></svg>''')
Path('assets/header.svg').write_text('\n'.join(svg)+'\n')
