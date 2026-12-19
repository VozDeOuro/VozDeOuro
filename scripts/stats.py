"""Render the two Activity cards from GitHub's contribution calendar:
assets/stats(-dark).svg (numbers) and assets/weekly(-dark).svg (contributions per week).

Data sources, in order of use:
  default        GraphQL API, needs GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER (set by Actions)
  --json PATH    a saved GraphQL response (same shape as the API reply)
  --sample       scripts/sample-calendar.json, a snapshot used only for local previews

snake.py imports load_calendar() from here, so both cards always agree.
"""
import argparse
import json
import os
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
SAMPLE = Path(__file__).resolve().parent / 'sample-calendar.json'
CYCLE = 90  # seconds; every animated SVG on the page shares this loop
QUERY = """
query ProfileActivity($login: String!) {
  user(login: $login) {
    contributionsCollection {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch_raw():
    payload = {'query': QUERY, 'variables': {'login': os.environ['GITHUB_REPOSITORY_OWNER']}}
    request = Request('https://api.github.com/graphql', json.dumps(payload).encode(),
                      {'Content-Type': 'application/json', 'User-Agent': 'profile-activity',
                       'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN']})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def parse(result):
    """Turn a GraphQL reply into plain data. Raises if anything looks off, so the
    workflow fails and the last good SVGs stay in place."""
    if result.get('errors') or not (result.get('data') or {}).get('user'):
        raise RuntimeError(f'GitHub did not return complete profile data: {result.get("errors")}')
    collection = result['data']['user']['contributionsCollection']
    calendar = collection['contributionCalendar']
    weeks = [[(date.fromisoformat(d['date']), d['contributionCount']) for d in week['contributionDays']]
             for week in calendar['weeks']]
    days = [d for week in weeks for d in week]
    total = calendar['totalContributions']
    restricted = collection['restrictedContributionsCount']
    if not days or sum(c for _, c in days) != total or not 0 <= restricted <= total:
        raise ValueError('Inconsistent GitHub activity data')
    return {'total': total, 'restricted': restricted, 'weeks': weeks, 'days': days}


def load_calendar(args):
    if args.sample:
        return parse(json.loads(SAMPLE.read_text()))
    if args.json:
        return parse(json.loads(Path(args.json).read_text()))
    raw = fetch_raw()
    cal = parse(raw)
    if getattr(args, 'save', None):
        Path(args.save).write_text(json.dumps(raw))   # lets snake.py reuse this reply (--json)
    return cal


def add_source_args(parser):
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--sample', action='store_true', help='render the bundled snapshot')
    source.add_argument('--json', metavar='PATH', help='render a saved GraphQL response')
    parser.add_argument('--save', metavar='PATH', help='after fetching, keep the raw GraphQL response here')


def summary(cal):
    days = cal['days']
    weekly = [sum(c for _, c in week) for week in cal['weeks']]
    active = sum(c > 0 for _, c in days)
    streak = best = 0
    for _, c in days:
        streak = streak + 1 if c else 0
        best = max(best, streak)
    private = round(100 * cal['restricted'] / cal['total']) if cal['total'] else 0
    return {'weekly': weekly, 'active': active, 'streak': best, 'private': private,
            'start': days[0][0], 'end': days[-1][0]}


def colors(dark):
    """bg, border, title, text, muted, violet, green, empty"""
    return (('#1C152A', '#413054', '#B895DD', '#F6EBE3', '#CDBEDD', '#B895DD', '#A3B596', '#413054') if dark else
            ('#F7F4FB', '#DED4EA', '#4A2A74', '#3A3046', '#5A4C6B', '#693C98', '#486043', '#DED4EA'))


W, H = 388, 140   # same card width as Arsenal, Featured and History: two up on desktop, stacked on phones


def numbers_card(cal, s, dark):
    bg, border, title, text, muted, violet, green, _ = colors(dark)
    label = (f'{cal["total"]:,} contributions in the last year: {s["active"]} active days, '
             f'longest streak {s["streak"]} days, {s["private"]}% in private repositories.')
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, 'Liberation Sans', sans-serif">
<title>{label}</title>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{bg}" stroke="{border}"/>
<text x="20" y="34" font-size="20" font-weight="700" fill="{title}">Last 12 months</text>
<path d="M132 62v58M256 62v58" stroke="{border}"/>''']
    for x, value, label, color in [(70, f'{s["active"]}', 'active days', violet),
                                   (194, f'{s["streak"]}', 'day streak', green),
                                   (318, f'{s["private"]}%', 'in private repos', violet)]:
        parts.append(f'''<g text-anchor="middle">
<text x="{x}" y="94" font-size="38" font-weight="700" fill="{color}">{value}</text>
<text x="{x}" y="118" font-size="15" fill="{text}">{label}</text></g>''')
    return '\n'.join(parts) + '\n</svg>\n'


def weekly_card(cal, s, dark):
    bg, border, title, text, muted, violet, green, empty = colors(dark)
    weekly = s['weekly']
    t = lambda sec: f'{100 * sec / CYCLE:.2f}%'
    base, tall, left, right = 104, 54, 20, W - 20
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, 'Liberation Sans', sans-serif">
<title>Contributions per week from {s["start"]:%B %Y} to {s["end"]:%B %Y}, busiest week {max(weekly)}.</title>
<style>
@keyframes rise {{0%,{t(1.2)}{{transform:scaleY(.15)}}{t(2.1)},99.5%{{transform:scaleY(1)}}100%{{transform:scaleY(.15)}}}}
.bars {{transform-origin:0 {base}px;animation:rise {CYCLE}s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{.bars{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{bg}" stroke="{border}"/>
<text x="20" y="34" font-size="20" font-weight="700" fill="{title}">Contributions per week</text>
<path d="M{left} {base + .5}H{right}" stroke="{border}"/>
<g class="bars">''']
    step = (right - left) / len(weekly)
    peak = max(1, max(weekly))
    for i, count in enumerate(weekly):
        h = max(3, round(tall * count / peak)) if count else 1.5
        color = (green if count == peak else '#9865CF') if count else empty
        parts.append(f'<rect x="{left + i * step:.1f}" y="{base - h}" width="{step * .7:.1f}" height="{h}" fill="{color}"/>')
    parts.append(f'''</g>
<g font-size="14" fill="{muted}">
<text x="{left}" y="126">{s["start"]:%b %Y}</text>
<text x="{right}" y="126" text-anchor="end">{s["end"]:%b %Y}</text>
<text x="{W / 2}" y="126" text-anchor="middle">best week <tspan font-weight="700" fill="{green}">{peak}</tspan></text>
</g></svg>
''')
    return '\n'.join(parts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_source_args(parser)
    cal = load_calendar(parser.parse_args())
    s = summary(cal)
    for dark in (False, True):
        suffix = '-dark' if dark else ''
        for name, card in (('stats', numbers_card), ('weekly', weekly_card)):
            path = ASSETS / f'{name}{suffix}.svg'
            path.write_text(card(cal, s, dark), encoding='utf8')
            print(path)
