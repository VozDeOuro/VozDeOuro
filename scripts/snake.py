#!/usr/bin/env python3
"""Contribution snake: the whole last year as ONE GitHub-style grid (columns = weeks, rows =
weekdays). Every day is a square sized by its activity level: an empty day is a tiny dot, a
level 1 day a small square, a level 4 day a full cell. A snake with a cream head slides through
the year in date order and eats every active day. It grows by what it eats: a block adds length
in proportion to its area, so a small block adds a sliver and a full block adds a lot. Big blocks
are a gulp: the head bulges, a lump travels down the body, the tail grows when the lump gets there,
and a bigger "+N" pops. The body also thickens a little as it gets longer. The calendar grows
back behind it, the "eaten:" counter ends at the real total, and the snake ends curled up in the
empty days after today. That finished picture is the base state, so reduced motion shows it.

    python3 scripts/snake.py --json "$RUNNER_TEMP/calendar.json"   # the Action, after stats.py --save
    python3 scripts/snake.py --sample                               # local build from sample-calendar.json
    python3 scripts/snake.py                                        # GraphQL: GITHUB_TOKEN + GITHUB_REPOSITORY_OWNER

Writes assets/snake.svg (desktop, 800 wide) and assets/snake-phone.svg (326 wide, one unit per
pixel in a 326 px phone column). The panel is dark purple in both GitHub themes, so the README
only needs a width test: <source media="(max-width: 600px)" srcset="assets/snake-phone.svg">.
One 90 s cycle, like every panel on the page: the finished picture shows from 0 to 1.5 s, the
snake fades out (0.4 s), runs for 52 s, the calendar has grown back by about 59 s, and the
finished picture holds until the cycle replays. All motion sits inside
prefers-reduced-motion: no-preference. No script, no external file.
"""
import argparse
import math
import sys
from bisect import bisect_left
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats import ASSETS, CYCLE, add_source_args, load_calendar  # noqa: E402

SANS = "Arial,'Liberation Sans',Helvetica,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
PANEL, EDGE, CREAM, LILAC, SAGE, MUTED, PINK = '#140C21', '#64418D', '#F6EBE3', '#B895DD', '#A3B596', '#BBA7D3', '#FF6EC7'
EMPTY, FUTURE = '#3A2A55', '#2C2042'                     # empty past day (square), day after today (round)
LEVELS = ['#46296F', '#7347AD', '#B48DDD', '#A3B596']     # purple to sage, low to high
SIZE = [0.3, 0.48, 0.66, 0.83, 1.0]                       # square side per level, share of a cell (0 = empty)
HOLD, FADE, S, RUN, GAP = 1.5, 0.4, 2.6, 52.0, 9.0        # s: picture held, fade, run start, run length, regrow delay
NEST = 4                                                  # spare columns after today: the snake curls up there
SLOT = 0.3                                                # s: the live counter is resampled this often
L0, UNIT_MAX = 1.5, 1.2                                   # cell pitches: length at the start, most a full block adds
GULPS, GULP_GAP = 24, 0.45                                # at most this many gulps, at least this many s apart
LAYOUTS = {
    # w: viewBox width; pitch: max cell pitch; text sizes in viewBox px (phone: 1 unit = 1 px at 326 px)
    'snake': dict(w=800, pitch=13.5, gap=2.5, side=14, top=36, title=22, month=15, month_y=62, y0=70,
                  legend=14, hud=16, foot=30, bottom=14, month_gap=3, pop_min=2, pop={2: 12, 3: 14, 4: 17}, phone=False),
    'snake-phone': dict(w=326, pitch=13.5, gap=1.0, side=8, top=21, title=13, month=10.5, month_y=41, y0=47,
                        legend=10.5, hud=12, foot=22, bottom=11, month_gap=8, pop_min=3, pop={3: 10.5, 4: 12.5}, phone=True),
}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def pc(sec):
    return f'{max(0.0, min(CYCLE, sec)) / CYCLE * 100:.3f}'.rstrip('0').rstrip('.') + '%'


def pct(dist, total):
    return f'{max(0.0, min(100.0, dist / total * 100)):.3f}%'


def mix(a, b, f):
    f = max(0.0, min(1.0, f))
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(pa, pb))


def body_color(f):
    """Sage behind the head, then lilac fading to deep purple at the tail. Sage to lilac is a hard
    step, like a band: a blend between them goes grey."""
    return SAGE if f <= 0.16 else mix(LILAC, '#6A3FA6', (f - 0.16) / 0.84)


def rounded(pts, r, step=0.05):
    """Polyline with rounded corners, in grid units (1 = one cell pitch). Returns (commands,
    samples). The samples are dense enough that their length matches the browser's."""
    cmds, smp = [('M', pts[0])], [pts[0]]

    def line_to(q):
        a = smp[-1]
        k = max(1, math.ceil(math.dist(a, q) / step))
        smp.extend((a[0] + (q[0] - a[0]) * j / k, a[1] + (q[1] - a[1]) * j / k) for j in range(1, k + 1))
        cmds.append(('L', q))

    for i in range(1, len(pts)):
        v = pts[i]
        if i == len(pts) - 1:
            line_to(v)
            break
        a, b = smp[-1], pts[i + 1]
        la, lb = math.dist(a, v), math.dist(v, b)
        cross = (v[0] - a[0]) * (b[1] - v[1]) - (v[1] - a[1]) * (b[0] - v[0])
        if la < 1e-6 or lb < 1e-6 or abs(cross) < 1e-6:     # straight on
            line_to(v)
            continue
        ra, rb = min(r, la), min(r, lb / 2)
        p1 = (v[0] + (a[0] - v[0]) * ra / la, v[1] + (a[1] - v[1]) * ra / la)
        p2 = (v[0] + (b[0] - v[0]) * rb / lb, v[1] + (b[1] - v[1]) * rb / lb)
        line_to(p1)
        for j in range(1, 33):
            t = j / 32
            smp.append(((1 - t) ** 2 * p1[0] + 2 * t * (1 - t) * v[0] + t * t * p2[0],
                        (1 - t) ** 2 * p1[1] + 2 * t * (1 - t) * v[1] + t * t * p2[1]))
        cmds.append(('Q', v, p2))
    return cmds, smp


def plan(cal):
    """Everything that does not depend on the layout: the route in grid units, when each day is
    eaten, how long the snake is at any moment, when each body segment appears, the gulps."""
    weeks = [[((d.weekday() + 1) % 7, d, cnt) for d, cnt in wk] for wk in cal['weeks']]   # weekday: Sunday = 0
    n = len(weeks)
    ranked = sorted(cnt for wk in weeks for _, _, cnt in wk if cnt)
    if not ranked:
        raise SystemExit('no contributions in the calendar: nothing to draw')
    level = lambda cnt: 0 if not cnt else 1 + min(3, 4 * bisect_left(ranked, cnt) // len(ranked))   # rank quartiles
    wsum = [sum(cnt for *_, cnt in wk) for wk in weeks]

    # route: in from the left on the top row, down or up every week that has activity, along the
    # edge row past quiet weeks, then a square spiral in the NEST spare columns after today
    pts, row = [(-2.5, 0)], 0
    for i in range(n):
        if wsum[i]:
            pts.append((i, row))
            row = 6 - row
            pts.append((i, row))
    m = (lambda r: r) if row == 6 else (lambda r: 6 - r)  # mirror the spiral when the pass ends on the top row
    a = n
    nest = [(a, 6), (a + 3, 6), (a + 3, 0), (a, 0), (a, 5), (a + 2, 5), (a + 2, 1), (a + 1, 1), (a + 1, 3.4)]
    pts += [(x, m(y)) for x, y in nest]
    cmds, smp = rounded(pts, 0.5)
    cum = [0.0]
    for j in range(1, len(smp)):
        cum.append(cum[-1] + math.dist(smp[j - 1], smp[j]))
    total = cum[-1]
    entry = min(range(len(smp)), key=lambda j: math.dist(smp[j], (a, m(6))))
    speed = total / RUN
    when = lambda dist: S + dist / speed
    head = lambda t: max(0.0, min(total, (t - S) * speed))

    bites = []
    for i, wk in enumerate(weeks):
        for wd, d, cnt in wk:
            if cnt:
                j = min(range(len(smp)), key=lambda k: (smp[k][0] - i) ** 2 + (smp[k][1] - wd) ** 2)
                bites.append(dict(t=when(cum[j]), cnt=cnt, lvl=level(cnt), i=i, wd=wd, d=d))
    bites.sort(key=lambda b: b['t'])

    # growth: each bite adds length in proportion to the block's area (level 4 = full cell = 1).
    # The finished snake fills the spiral (tail tip one cell inside it); in a quiet year a full block
    # adds at most UNIT_MAX cells and the snake ends shorter. Segments sit about half a cell apart.
    area = sum(SIZE[b['lvl']] ** 2 for b in bites)
    unit = min(UNIT_MAX, (total - cum[entry] - 1.0 - L0) / area)
    L_fin = L0 + unit * area
    N = max(4, round(L_fin / 0.5))
    dseg = L_fin / N

    # gulps: the biggest level 3 and 4 bites, spaced out so the lumps never pile up (file size too)
    gulps = []
    for b in sorted((b for b in bites if b['lvl'] >= 3), key=lambda b: (-b['lvl'], -b['cnt'], b['t'])):
        if len(gulps) < GULPS and all(abs(b['t'] - g['t']) >= GULP_GAP for g in gulps):
            gulps.append(b)
    for b in bites:
        b['gulp'] = any(b is g for g in gulps)

    events = []                                           # (time the tail grows, length added)

    def length_at(t):
        return L0 + sum(amt for te, amt in events if te <= t)

    for b in bites:
        b['grow'] = unit * SIZE[b['lvl']] ** 2
        if b['gulp']:                                     # the lump travels to the tail first
            travel = 0.3 + length_at(b['t']) / 22
            b['tail_t'] = b['t'] + travel
        else:
            b['tail_t'] = b['t'] + 0.05
        events.append((b['tail_t'], b['grow']))
    events.sort()
    reveal = []
    for k in range(N + 1):
        if k * dseg <= L0 + 1e-6:
            reveal.append(None)
            continue
        acc, rt = L0, events[-1][0]
        for te, amt in events:
            acc += amt
            if acc >= k * dseg - 1e-6:
                rt = te
                break
        reveal.append(rt)
    for b in gulps:
        b['tail_d'] = head(b['tail_t']) - length_at(b['tail_t'] - 1e-3)
    return dict(weeks=weeks, n=n, level=level, wsum=wsum, cmds=cmds, total=total, speed=speed, head=head,
                N=N, dseg=dseg, L0=L0, L_fin=L_fin, bites=bites, events=events, reveal=reveal,
                length_at=length_at, active=len(ranked), last_bite=bites[-1]['t'],
                done=max(b['t'] for b in bites) + GAP + 0.9)


def ramp(events, start, ease=0.3, bucket=0.6):
    """Keyframe stops (time, value) for a value that starts at `start` and rises by each event's
    amount over `ease` seconds. Events less than `bucket` s apart share one rise."""
    merged = []
    for te, amt in sorted(events):
        if merged and te - merged[-1][0] < bucket:
            merged[-1][1] += amt
        else:
            merged.append([te, amt])
    stops, cur = [], start
    for te, amt in merged:
        t0 = max(te, stops[-1][0] + 0.02) if stops else te
        stops += [(t0, cur), (t0 + ease, cur + amt)]
        cur += amt
    return stops


def build(cal, P, L):
    weeks, n, N, dseg, total = P['weeks'], P['n'], P['N'], P['dseg'], P['total']
    cols = n + NEST
    w = L['w']
    p = min(L['pitch'], (w - 2 * L['side']) / cols)
    c = p - L['gap']
    x0 = (w - (cols * p - L['gap'])) / 2
    y0 = L['y0']
    gb = y0 + 7 * p - L['gap']                               # grid bottom
    foot = gb + L['foot']
    H = foot + L['bottom']
    right = x0 + cols * p - L['gap']
    X = lambda gx: x0 + gx * p + c / 2                      # grid units to px (cell centres)
    Y = lambda gy: y0 + gy * p + c / 2
    f1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
    path = ''.join(f'{k}{f1(X(q[0]))} {f1(Y(q[1]))}' if k != 'Q' else f'Q{f1(X(q[0]))} {f1(Y(q[1]))} {f1(X(r[0]))} {f1(Y(r[1]))}'
                   for k, q, *rest in P['cmds'] for r in [rest[0] if rest else None])

    o = [f'<rect x="1" y="1" width="{w - 2}" height="{f1(H - 2)}" rx="{10 if L["phone"] else 14}" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>',
         f'<clipPath id="cp"><rect x="2" y="2" width="{w - 4}" height="{f1(H - 4)}" rx="{9 if L["phone"] else 13}"/></clipPath>',
         f'<text x="{f1(x0)}" y="{L["top"]}" font-size="{L["title"]}" fill="{CREAM}"><tspan fill="{SAGE}" font-weight="700">'
         f'{cal["total"]:,}</tspan> contributions in the last year</text>']

    # legend: growing squares. Desktop: header right. Phone: footer right.
    s = L['legend']
    ly = L['top'] if not L['phone'] else foot
    box = s * 0.82
    lx = right - s * 2.6 - 5                                # right edge of the last square
    o.append(f'<text x="{f1(right)}" y="{f1(ly)}" font-size="{s}" fill="{MUTED}" text-anchor="end">More</text>')
    for k in range(5):
        side = box * SIZE[k] if k else box * 0.36
        cx, cy = lx - (4 - k) * (box + 3) - box / 2, ly - s * 0.36
        o.append(f'<rect x="{f1(cx - side / 2)}" y="{f1(cy - side / 2)}" width="{f1(side)}" height="{f1(side)}" fill="{([EMPTY] + LEVELS)[k]}"/>')
    o.append(f'<text x="{f1(lx - 5 * (box + 3) - 3)}" y="{f1(ly)}" font-size="{s}" fill="{MUTED}" text-anchor="end">Less</text>')

    # month labels: at the first week of each month, never closer than month_gap columns
    marks, last = [], -99
    for i in range(n):
        mo = weeks[i][0][1].month
        if i and mo == weeks[i - 1][0][1].month:
            continue
        if i == 0:
            nxt = next((j for j in range(1, n) if weeks[j][0][1].month != mo), n)
            if nxt < L['month_gap']:
                continue
        if i - last >= L['month_gap']:
            marks.append((i, MON[mo - 1]))
            last = i
    o.append(f'<g font-size="{L["month"]}" fill="{LILAC}">' + ''.join(
        f'<text x="{f1(x0 + i * p)}" y="{L["month_y"]}">{name}</text>' for i, name in marks) + '</g>')

    # empty days: a tiny square under every day (it shows while a day is eaten); days after today: dots
    e = c * SIZE[0]
    cells = [(x0 + i * p + (c - e) / 2, y0 + wd * p + (c - e) / 2) for i, wk in enumerate(weeks) for wd, *_ in wk]
    d = [f'M{f1(cells[0][0])} {f1(cells[0][1])}']
    for j, (x, y) in enumerate(cells):
        if j:
            d.append(f'm{f1(x - cells[j - 1][0])} {f1(y - cells[j - 1][1])}')
        d.append(f'h{f1(e)}v{f1(e)}h-{f1(e)}z')
    o.append(f'<path d="{"".join(d)}" fill="{EMPTY}"/>')
    have = {(i, wd) for i, wk in enumerate(weeks) for wd, *_ in wk}
    rr = max(0.55, c * 0.13)
    fut = [(X(i), Y(wd)) for i in range(n - 1, cols) for wd in range(7) if (i, wd) not in have and i >= n - 1]
    o.append(f'<path d="{"".join(f"M{f1(x - rr)} {f1(y)}a{f1(rr)} {f1(rr)} 0 1 0 {f1(2 * rr)} 0a{f1(rr)} {f1(rr)} 0 1 0 -{f1(2 * rr)} 0" for x, y in fut)}" fill="{FUTURE}"/>')

    # active days: square sized by level, eaten when the head is on it, regrown GAP s later
    by_lvl = {}
    for b in P['bites']:
        side = c * SIZE[b['lvl']]
        x, y = x0 + b['i'] * p + (c - side) / 2, y0 + b['wd'] * p + (c - side) / 2
        by_lvl.setdefault(b['lvl'], []).append(f'<rect class="e" style="animation-delay:{b["t"]:.2f}s" x="{f1(x)}" y="{f1(y)}" width="{f1(side)}" height="{f1(side)}"/>')
    o += [f'<g fill="{LEVELS[k - 1]}">{"".join(v)}</g>' for k, v in sorted(by_lvl.items())]

    # ---- snake. Body segment k sits k*dseg behind the head; tail first so each one overlaps the next.
    css_static = [f".s{{offset-path:path('{path}');offset-rotate:0deg}}.hd{{offset-rotate:auto}}.lu,.p,.sc{{opacity:0}}"
                  f".b{{stroke:{PANEL};stroke-width:{f1(max(0.6, p * 0.09))}px}}"]
    css = [f'.s{{animation-duration:{CYCLE}s;animation-timing-function:linear;animation-iteration-count:infinite}}']
    TH0 = 0.72                                              # thickness at the start, share of the final one
    th = ramp([(te, amt / (P['L_fin'] - P['L0']) * (1 - TH0)) for te, amt in P['events']], TH0)
    css.append(f'.b{{animation:th {CYCLE}s linear infinite}}@keyframes th{{0%,{pc(HOLD)}{{transform:scale(1)}}{pc(HOLD + FADE)}{{transform:scale({TH0})}}'
               + ''.join(f'{pc(t)}{{transform:scale({v:.3f})}}' for t, v in th) + '100%{transform:scale(1)}}')
    lag = dseg / P['speed']
    snake = []
    for k in range(N, 0, -1):
        fin = pct(total - k * dseg, total)
        f = k / N
        rad = p * (0.44 - 0.08 * f) * (0.62 if k == N else 0.82 if k == N - 1 else 1.0)
        back = P['reveal'][k] if P['reveal'][k] is not None else HOLD + FADE + 0.05
        css_static.append(f'.s{k}{{offset-distance:{fin}}}')
        css.append(f'.s{k}{{animation-name:m{k},o{k}}}'
                   f'@keyframes m{k}{{0%,{pc(HOLD + FADE)}{{offset-distance:{fin}}}{pc(HOLD + FADE + 0.01)},{pc(S + k * lag)}{{offset-distance:0%}}'
                   f'{pc(S + RUN)},100%{{offset-distance:{fin}}}}}'
                   f'@keyframes o{k}{{0%,{pc(HOLD)}{{opacity:1;transform:scale(1)}}{pc(HOLD + FADE)},{pc(back)}{{opacity:0;transform:scale(.2)}}'
                   f'{pc(back + 0.35)},100%{{opacity:1;transform:scale(1)}}}}')
        snake.append(f'<g class="s s{k}"><circle class="b" r="{f1(rad)}" fill="{body_color(f)}"/></g>')

    # gulps: the eaten block, as a lump in its own colour, runs from the head to the tail, then the
    # tail grows; the head bulges
    lumps, gp = [], []
    for j, b in enumerate(bb for bb in P['bites'] if bb['gulp']):
        big = b['lvl'] == 4
        t0, t1 = b['t'], b['tail_t']
        thick = TH0 + (1 - TH0) * (P['length_at'](t0) - P['L0']) / (P['L_fin'] - P['L0'])
        rad = p * 0.43 * thick * (1.3 if big else 1.15)
        d0, d1 = pct(P['head'](t0) - 0.55, total), pct(b['tail_d'], total)
        col = LEVELS[b['lvl'] - 1]
        css_static.append(f'.l{j}{{offset-distance:{d0}}}')
        css.append(f'.l{j}{{animation-name:l{j}}}@keyframes l{j}{{0%,{pc(t0)}{{offset-distance:{d0};opacity:0;transform:scale(.5)}}'
                   f'{pc(t0 + 0.12)}{{opacity:1;transform:scale(1)}}{pc(t1 - 0.15)}{{opacity:1}}'
                   f'{pc(t1)},100%{{offset-distance:{d1};opacity:0;transform:scale(.75)}}}}')
        lumps.append(f'<circle class="s lu l{j}" r="{f1(rad)}" fill="{col}" stroke="{PANEL}" stroke-width="{f1(max(0.6, p * 0.09))}"/>')
        gp.append((t0, 1.3 if big else 1.14))
    stops, prev = [], -1.0
    for t, sc in gp:
        if t - 0.02 > prev + 0.01:
            stops.append((t - 0.02, 1))
        stops.append((t + 0.1, sc))
        prev = t + 0.4
        stops.append((prev, 1))
    clean = []
    for t, v in stops:                                      # a second gulp inside the first: drop the release
        while clean and clean[-1][0] >= t - 0.01:
            clean.pop()
        clean.append((t, v))
    css.append(f'.gp{{animation:gp {CYCLE}s linear infinite}}@keyframes gp{{0%{{transform:scale(1)}}'
               + ''.join(f'{pc(t)}{{transform:scale({v})}}' for t, v in clean) + '100%{transform:scale(1)}}')

    # head: cream, eyes, a flicking tongue; nested so thickness and gulp scale it around its centre
    hw, hh = p * 0.52, p * 0.47
    rb, rf, k_s = hh * 0.45, hh * 0.9, p / 13.5
    head = (f'<g class="s hd s0"><g class="b" style="stroke:none"><g class="gp">'
            f'<rect class="tg" x="{f1(hw - 1 * k_s)}" y="{f1(-1.2 * k_s)}" width="{f1(6 * k_s)}" height="{f1(2.4 * k_s)}" fill="{PINK}"/>'
            f'<path d="M{f1(-hw + rb)} {f1(-hh)}H{f1(hw - rf)}Q{f1(hw)} {f1(-hh)} {f1(hw)} {f1(-hh + rf)}V{f1(hh - rf)}Q{f1(hw)} {f1(hh)} {f1(hw - rf)} {f1(hh)}'
            f'H{f1(-hw + rb)}Q{f1(-hw)} {f1(hh)} {f1(-hw)} {f1(hh - rb)}V{f1(-hh + rb)}Q{f1(-hw)} {f1(-hh)} {f1(-hw + rb)} {f1(-hh)}Z" '
            f'fill="{CREAM}" stroke="{PANEL}" stroke-width="{f1(max(0.6, 1.3 * k_s))}"/>'
            f'<circle cx="{f1(p * 0.13)}" cy="{f1(-p * 0.19)}" r="{f1(p * 0.1)}" fill="{PANEL}"/>'
            f'<circle cx="{f1(p * 0.13)}" cy="{f1(p * 0.19)}" r="{f1(p * 0.1)}" fill="{PANEL}"/></g></g></g>')
    css.append(f'.s0{{animation-name:m0,o0}}@keyframes m0{{0%,{pc(HOLD + FADE)}{{offset-distance:100%}}{pc(HOLD + FADE + 0.01)},{pc(S)}{{offset-distance:0%}}'
               f'{pc(S + RUN)},100%{{offset-distance:100%}}}}'
               f'@keyframes o0{{0%,{pc(HOLD)}{{opacity:1}}{pc(HOLD + FADE)}{{opacity:0}}{pc(HOLD + FADE + 0.05)},100%{{opacity:1}}}}'
               '.tg{animation:tg 2.6s steps(1) infinite}@keyframes tg{0%{opacity:0}80%{opacity:1}}')
    css_static.append('.s0{offset-distance:100%}')
    o.append(f'<g clip-path="url(#cp)">{"".join(snake)}{"".join(lumps)}{head}</g>')

    # "+N" pops: bigger and brighter for bigger blocks; a pop that would cover a stronger one is dropped
    fl, dur = p * 0.9, 1.45
    placed, pops = [], []
    for b in sorted(P['bites'], key=lambda b: (-b['lvl'], -b['cnt'], b['t'])):
        if b['lvl'] < L['pop_min']:
            continue
        fs = L['pop'][b['lvl']]
        label = f'+{b["cnt"]}'
        tw = len(label) * fs * 0.6
        x = min(X(b['i']) + c * 0.55 + 2, right + 4 - tw)    # beside the cell, clear of the head
        y = Y(b['wd']) + fs * 0.36
        bx = (x - 2, y - fs - fl - 2, tw + 4, fs + fl + 6)
        if any(abs(b['t'] - t) < dur and bx[0] < q[0] + q[2] and q[0] < bx[0] + bx[2] and bx[1] < q[1] + q[3] and q[1] < bx[1] + bx[3]
               for t, q in placed):
            continue
        placed.append((b['t'], bx))
        pops.append((b['t'], f'<text class="p p{b["lvl"]}" style="animation-delay:{b["t"]:.2f}s" x="{f1(x)}" y="{f1(y)}">{label}</text>'))
    o += [t for _, t in sorted(pops)]
    css_static.append(f'.p{{font-weight:700;stroke:{PANEL};stroke-width:{3.5 if not L["phone"] else 3}px;paint-order:stroke;stroke-linejoin:round}}'
                      + ''.join(f'.p{k}{{font-size:{v}px;fill:{[None, None, MUTED, LILAC, CREAM][k]}}}' for k, v in L['pop'].items()))
    css.append(f'.p{{transform-box:fill-box;transform-origin:50% 50%;animation:pp {CYCLE}s ease-out infinite}}'
               f'@keyframes pp{{0%{{opacity:0;transform:translateY(0) scale(.4)}}{pc(0.12)}{{opacity:1;transform:translateY(-1px) scale(1.2)}}'
               f'{pc(0.32)}{{transform:translateY(-2px) scale(1)}}{pc(1.0)}{{opacity:1}}{pc(dur)},100%{{opacity:0;transform:translateY(-{f1(fl)}px) scale(1)}}}}')

    # live counter: one text per SLOT, the finished total in the base state
    hud = L['hud']
    sx = x0 + hud * 0.6 * 7
    o.append(f'<text class="m" x="{f1(x0)}" y="{f1(foot)}" font-size="{hud}" fill="{MUTED}">eaten: </text>')
    run_end = P['last_bite'] + SLOT
    slots, t, val, bi = [], S, 0, 0
    bites = P['bites']
    while t < run_end:
        while bi < len(bites) and bites[bi]['t'] <= t + SLOT / 2:
            val += bites[bi]['cnt']
            bi += 1
        slots.append(f'<text class="sc" style="animation-delay:{t:.2f}s">{val:,}</text>')
        t += SLOT
    o.append(f'<g class="m" transform="translate({f1(sx)} {f1(foot)})" font-size="{hud}" font-weight="700" fill="{CREAM}">{"".join(slots)}</g>'
             f'<text class="m fin" x="{f1(sx)}" y="{f1(foot)}" font-size="{hud}" font-weight="700" fill="{SAGE}">{cal["total"]:,}</text>')
    css.append(f'.sc{{animation:sc {CYCLE}s steps(1) infinite}}@keyframes sc{{0%{{opacity:1}}{pc(SLOT)},100%{{opacity:0}}}}'
               f'.fin{{animation:fin {CYCLE}s steps(1) infinite}}@keyframes fin{{0%{{opacity:1}}{pc(S)}{{opacity:0}}{pc(t)},100%{{opacity:1}}}}'
               f'.e{{transform-box:fill-box;transform-origin:50% 50%;animation:e {CYCLE}s ease-out infinite}}'
               f'@keyframes e{{0%,{pc(GAP)}{{opacity:0;transform:scale(.3)}}{pc(GAP + 0.9)},100%{{opacity:1;transform:scale(1)}}}}')

    title = f'Snake: {cal["total"]:,} contributions eaten'
    desc = (f'Contribution calendar of the last year, {cal["total"]:,} contributions on {P["active"]} days, as one grid of '
            f'{n} weeks with a square per day sized by activity, purple for quiet days and sage for busy ones. A snake with a '
            'cream head eats every active day in date order and grows with every bite: small blocks add a little length, big '
            'blocks are a gulp that adds a lot. The calendar grows back behind it and the snake ends curled up in the empty '
            'days after today.')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {f1(H)}" width="{w}" height="{f1(H)}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}{"".join(css_static)}'
            f'@media (prefers-reduced-motion:no-preference){{{"".join(css)}}}</style>{"".join(o)}</svg>\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    add_source_args(parser)
    cal = load_calendar(parser.parse_args())
    P = plan(cal)
    for name, L in LAYOUTS.items():
        f = ASSETS / f'{name}.svg'
        f.write_text(build(cal, P, L), encoding='utf8')
        print(f'{f.stat().st_size / 1024:6.1f} KB  {f}')


if __name__ == '__main__':
    main()
