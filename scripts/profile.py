"""Generate the tagline, Arsenal and Featured SVGs. Stdlib only.
(From option B. The terminal and History cards are gone: scripts/terminals.py draws the boot log.)

Run from the repository root: python3 scripts/profile.py
Every animated SVG uses the page-wide 90 s loop: the intro plays in the first seconds,
the final frame holds until 89.5 s, then a 0.4 s fade starts the replay.
"""
from html import escape
from itertools import groupby
from pathlib import Path

MONO = "ui-monospace, 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
SANS = "Arial, 'Liberation Sans', sans-serif"
CREAM, LILAC, SAGE = '#F6EBE3', '#B895DD', '#A3B596'
INK, VIOLET, DEEP, MOSS = '#1A0B2E', '#9865CF', '#2D1B4E', '#486043'
CYCLE = 90
palette = dict(p=VIOLET, l=LILAC, g=SAGE, d=DEEP, n=INK, c=CREAM, m=MOSS, a='#64418D')

# Arial / Liberation Sans advance widths (1/1000 em) for ASCII 32..126, used to wrap SVG text.
_ASCII = ''.join(chr(c) for c in range(32, 127))
_REG = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + [
    278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722,
    778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500,
    556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500,
    500, 500, 334, 260, 334, 584]
_BOLD = [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + [
    333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722,
    778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556,
    611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556,
    556, 500, 389, 280, 389, 584]
WIDTH = {False: dict(zip(_ASCII, _REG)), True: dict(zip(_ASCII, _BOLD))}


def text_width(s, size, bold=False):
    table = WIDTH[bold]
    return sum(table.get({'·': '.', 'ã': 'a', 'é': 'e', 'ç': 'c', '–': '-'}.get(ch, ch), 556) for ch in s) * size / 1000


def wrap(s, size, width, bold=False):
    lines, cur = [], ''
    for word in s.split():
        trial = f'{cur} {word}'.strip()
        if cur and text_width(trial, size, bold) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def pct(sec):
    return f'{100 * sec / CYCLE:.2f}'.rstrip('0').rstrip('.') + '%'


def save(name, w, h, title, content, font=SANS):
    Path(f'assets/{name}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{font}">
<title>{escape(title)}</title>
{content}
</svg>
''')


def pixels(rows, x, y, size):
    colors = {}
    grid = rows.split()
    assert all(len(r) == len(grid[0]) for r in grid), rows
    for j, row in enumerate(grid):
        i = 0
        for key, cells in groupby(row):
            w = len(list(cells))
            if key != '.':
                colors[key] = colors.get(key, '') + f'M{i} {j}h{w}v1h-{w}z'
            i += w
    paths = ''.join(f'<path fill="{palette[key]}" d="{d}"/>' for key, d in colors.items())
    return f'<g transform="translate({x} {y}) scale({size})">{paths}</g>'


# ---------------------------------------------------------------- icons (16 x 15 pixels)
ICONS = {
    'shield': '''
......gggg......
....ggccccgg....
..ggccggggccgg..
.gccggggggggccg.
.gcggggggggggcg.
.gcgggggggddgcg.
.gcggggggddggcg.
.gcggddgddgggcg.
..gcggdddgggcg..
..gcgggdggggcg..
...gcggggggcg...
....gcggggcg....
.....gcggcg.....
......gccg......
.......gg.......''',
    'lens': '''
.....ppppp......
...pplllllpp....
..plllccclllp...
.pllccpppplllp..
.plclp...ppllp..
.plclp...ppllp..
.plllpp.pppllp..
..plllppplllp...
...pplllllpaa...
.....pppppalla..
........aallppp.
.........aplclpp
..........aplclp
...........appp.
............aa..''',
    'term': '''
................
.pppppppppppppp.
.pllllllllllllp.
.pddgdddddddddp.
.pdddgddddddddp.
.pddddgdddddddp.
.pdddddgddddddp.
.pddddgdddddddp.
.pdddgddddddddp.
.pddgdddggggddp.
.pddddddddddddp.
.pppppppppppppp.
......alla......
....appppppa....
................''',
    'server': '''
....gggggggg....
...gccccccccg...
..gccccccccccg..
.gggggggggggggg.
.gddddddddddddg.
.gdggdggddddldg.
.gddddddddddddg.
.mmmmmmmmmmmmmm.
.gddddddddddddg.
.gdggdggddddldg.
.gddddddddddddg.
.gggggggggggggg.
..mm........mm..
................
................''',
    'router': '''
................
..c..........c..
..g..........g..
..g..........g..
..g..........g..
..g..........g..
.pppppppppppppp.
.pllllllllllllp.
.plddddddddddlp.
.plgdgdgdddcclp.
.plddddddddddlp.
.pllllllllllllp.
.pppppppppppppp.
..aa........aa..
................''',
    'chip': '''
................
...l.l.l.l.l....
...l.l.l.l.l....
..ppppppppppp...
..pdddddddddp...
..pdgdddddddp...
..pdddddddddp...
..pddlllllddp...
..pdddddddddp...
..pddlllddddp...
..pdddddddddp...
..ppppppppppp...
...l.l.l.l.l....
...l.l.l.l.l....
................''',
    'calendar': '''
...a.......a....
..pap.....pap...
.pppppppppppppp.
.pppppppppppppp.
.pllllllllllllp.
.plddlddlddlddp.
.plddlddlddlddp.
.pllllllllllllp.
.plddlggldd.ddp.
.plddlggldd.ddp.
.pllllllllllllp.
.plddlddlddlllp.
.plddlddlddlllp.
.pllllllllllllp.
.pppppppppppppp.''',
    'grass': '''
................
.gggggggggggggg.
.gggggggggggggg.
.ggmgggggmggggg.
.mmgmmgmmgmmgmm.
.amammaamamaama.
.aaaaapaaaaaaaa.
.aaaaaaaaaapaaa.
.apaaaaaaaaaaaa.
.aaaaaaapaaaaaa.
.aaapaaaaaaaapa.
.aaaaaaaaaaaaaa.
.aaaaaapaaaaaaa.
.aaaaaaaaaaaaaa.
................''',
    'bug': '''
................
...a........a...
....a......a....
.....pppppp.....
....pllllllp....
.a.pllclcllp.a..
..apllllllllpa..
...pppppppppp...
.a.ppppappppp.a.
..appppappppa...
...ppppapppp....
.a.ppppappppp.a.
..appppappppa...
....pppapppp....
.....pppppp.....''',
}


def _fix(icon):
    """Pad or trim every row to 16 columns so hand-drawn art cannot skew the grid."""
    return '\n'.join(r[:16].ljust(16, '.') for r in icon.split())


ICONS = {k: _fix(v) for k, v in ICONS.items()}


def theme(dark):
    """bg, edge, title, text, muted, accent"""
    return (('#1C152A', '#413054', LILAC, CREAM, '#CDBEDD', SAGE) if dark else
            ('#F7F4FB', '#DED4EA', '#4A2A74', '#3A3046', '#5A4C6B', MOSS))


# ---------------------------------------------------------------- tagline
def tagline(dark):
    fg, green = (LILAC, SAGE) if dark else ('#693C98', MOSS)
    lines = ['I automate security work in Python.', 'I hunt threats and write YARA rules.',
             'My Unraid homelab runs 85 containers.', 'I reverse engineer malware.']
    hold, move = 3.1, 0.5
    t, stops = 0.0, []
    for i in range(1, len(lines) + 1):
        t += hold
        stops.append(f'{pct(t)}{{transform:translateY({-36 * (i - 1)}px)}}')
        t += move
        stops.append(f'{pct(t)}{{transform:translateY({-36 * i}px)}}')
    kf = '0%{transform:translateY(0)}' + ''.join(stops) + f'99.99%{{transform:translateY({-36 * len(lines)}px)}}100%{{transform:translateY(0)}}'
    body = f'''<style>
@keyframes roll {{{kf}}}
.roll {{animation:roll {CYCLE}s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{.roll{{animation:none}}}}
</style>
<clipPath id="slot"><rect width="540" height="36"/></clipPath>
'''
    for x in [12, 528]:
        body += f'<path fill="{green}" transform="translate({x} 18)" d="M-2 -8h4v6h6v4H2v6h-4V2h-6v-4h6z"/>'
    body += '<g clip-path="url(#slot)"><g class="roll">\n'
    for i, line in enumerate(lines + [lines[0]]):
        body += f'<text x="270" y="{25 + i * 36}" text-anchor="middle" font-size="21" font-weight="bold" fill="{fg}">{line}</text>\n'
    save('tagline' + ('-dark' if dark else ''), 540, 36,
         'Security automation, detection, an Unraid homelab and malware analysis', body + '</g></g>', MONO)


# ---------------------------------------------------------------- arsenal
TOOLS = [
    ('defense', 'Detection & response', 'shield',
     ['Tenable / Nessus · Wazuh · YARA', 'MITRE ATT&CK · Wireshark', 'Threat hunting · DFIR']),
    ('testing', 'Testing & reversing', 'lens',
     ['Burp Suite · Nmap · Metasploit', 'Frida · x64dbg · IDA', 'Kali Linux · OSINT']),
    ('automation', 'Automation', 'term',
     ['Python · Bash · PHP · Lua', 'Git · GitHub Actions', 'PostgreSQL · SAST · DAST']),
    ('lab', 'Homelab', 'server',
     ['Unraid · Docker · Trivy', 'CrowdSec · Authentik SSO', 'Cloudflare WAF · Arch Linux']),
    ('network', 'Network', 'router',
     ['UniFi · Firewalls · Geo-blocking', 'IPv4 subnetting · Policy routing', 'Dual-WAN failover · DNS · Traefik']),
    ('hardware', 'Hardware', 'chip',
     ['SPI flash dump and reflash', 'Router root and boot patching', 'Xbox 360 NAND dumps']),
]


def arsenal(dark):
    bg, edge, title, fg, muted, accent = theme(dark)
    for name, group, icon, items in TOOLS:
        for line in items:
            assert text_width(line, 17) <= 388 - 91 - 12, line
        content = f'<rect x=".5" y=".5" width="387" height="119" rx="10" fill="{bg}" stroke="{edge}"/>\n'
        content += pixels(ICONS[icon], 17, 33, 3.5)
        content += f'\n<text x="91" y="32" font-size="20" font-weight="700" fill="{title}">{escape(group)}</text>'
        for i, line in enumerate(items):
            content += f'\n<text x="91" y="{58 + i * 23}" font-size="17" fill="{fg}">{escape(line)}</text>'
        save(name + ('-dark' if dark else ''), 388, 120, f'{group}: ' + ', '.join(items), content)


# ---------------------------------------------------------------- featured (quest log wording)
FEATURED = [
    ('voz-cron', 'voz.cron', 'calendar', 'MAIN QUEST',
     'Unraid plugin, a full rewrite of User Scripts. PHP 8.4, MIT, 305 tests. Submitted to Community Applications.',
     True),
    ('fivem', 'FiveM-Backdoor-find', 'lens', 'SIDE QUEST',
     "Python static scanner that hunts malicious Lua and JS in FiveM scripts. It began with a Garry's Mod "
     'server and a habit of reading plugins first.', True),
    ('launcher', 'LCSV_Launcher', 'grass', 'SIDE QUEST',
     'A PrismLauncher fork (C++/Qt6) with a SHA-512 content store. Credit to the PrismLauncher team upstream.',
     True),
    ('clickfix', 'ClickFix chain', 'bug', 'BOSS DEFEATED',
     'A 5-stage ClickFix infection chain, reversed in one day. Moves: UA cloaking, payload hidden in a BMP, '
     'process hollowing into calc.exe, hash-resolved APIs, Steam dead-drop C2, Chrome app-bound encryption '
     'bypass. Private case: no write-up, no link.', False),
]
OPEN = 'Open the repo'


def featured(dark):
    """Four cards, two per row on desktop. Both cards of a row get the same height."""
    bg, edge, title, fg, muted, accent = theme(dark)
    size, lead, width = 15, 20, 388 - 36
    heights = []
    for a in range(0, len(FEATURED), 2):
        pair = FEATURED[a:a + 2]
        need = max(len(wrap(desc, size, width)) * lead + (30 if linked else 0) for *_, desc, linked in pair)
        height = 84 + need + 10
        heights.append(height)
        for name, repo, icon, quest, desc, linked in pair:
            out = [f'<rect x=".5" y=".5" width="387" height="{height - 1}" rx="10" fill="{bg}" stroke="{edge}"/>',
                   pixels(ICONS[icon], 18, 18, 3),
                   f'<text x="80" y="33" font-size="13" font-weight="700" letter-spacing="1.5" font-family="{MONO}" fill="{accent}">{quest}</text>',
                   f'<text x="80" y="58" font-size="20" font-weight="700" fill="{title}">{escape(repo)}</text>']
            for i, line in enumerate(wrap(desc, size, width)):
                out.append(f'<text x="18" y="{96 + i * lead}" font-size="{size}" fill="{fg}">{escape(line)}</text>')
            if linked:
                y = height - 18
                out.append(f'<path transform="translate(18 {y - 11}) scale(1.2)" fill="{accent}" d="M3 0h7v7H8V3.4L1.4 10 0 8.6 6.6 2H3z"/>'
                           f'<text x="38" y="{y}" font-size="{size}" font-weight="700" fill="{accent}">{OPEN}</text>')
            save(f'feat-{name}' + ('-dark' if dark else ''), 388, height, f'{quest.capitalize()}: {repo}. {desc}', '\n'.join(out))
    return heights


if __name__ == '__main__':
    for flag in (False, True):
        arsenal(flag)
        tagline(flag)
        print('featured', featured(flag))
