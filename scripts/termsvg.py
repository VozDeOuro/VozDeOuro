"""Terminal-style SVG panels for the profile README. Standard library only.

Two layouts are built from the same code, and the README picks one with
<picture><source media="(max-width: 600px)">. Desktop has a dark file and a light file
(GitHub picks by its own theme setting). The phone file is one SVG that holds both
themes and switches by itself, see twin(): a <source> that mixes a width test with
prefers-color-scheme breaks for viewers who fixed their GitHub theme.

- desktop: 900 units wide, shown 800 px wide, so the 18-unit font is 16 px.
- phone:   500 units wide, shown at the README column width (about 326 px),
           so the 18-unit font is 18 * 326 / 500 = 11.7 px.

Rules every panel follows:
- The base state is the final frame. A renderer that does not animate shows the finished panel.
- Every panel runs on the same 90 second clock (CYCLE). An element is hidden until its
  start time, plays once, then holds until the end of the cycle. In the last 0.4 seconds
  the animated layer fades out (like `clear`) and the cycle starts again. Static parts
  (window frame, name, section headers) never leave the screen.
- All animation rules sit inside @media (prefers-reduced-motion: no-preference), so a
  reader who asked for less motion gets the final frame and nothing else.
- Text is pinned with textLength, so a different monospace font cannot break the layout.
- No pure black or white. Colours are the LCSV palette plus one muted green.
"""
import re
from xml.sax.saxutils import escape

WIDE, PHONE = 900, 500      # viewBox widths of the two layouts
PAD = 20
FS = 18
CYCLE = 90.0                # seconds: one shared clock for every panel
CLEAR = 0.4                 # seconds: fade of the animated layer before the replay
MONO = ("ui-monospace, 'SF Mono', 'Cascadia Mono', 'JetBrains Mono', Menlo, Consolas, "
        "'DejaVu Sans Mono', 'Liberation Mono', monospace")

THEMES = {
    # bg/bar: panel and title bar. fg: main text. dim: secondary text. key: labels.
    # acc: borders and marks. ok: the one green. mute: placeholders. chip: chip fill.
    "dark": dict(bg="#1A0B2E", bar="#2D1B4E", fg="#F6EBE3", dim="#B895DD", key="#B895DD",
                 acc="#9865CF", ok="#A3B596", mute="#8873A6", chip="#2D1B4E", glow=".34"),
    "light": dict(bg="#F6EBE3", bar="#E3D1E1", fg="#1A0B2E", dim="#2D1B4E", key="#7445B0",
                  acc="#9865CF", ok="#557050", mute="#7A6A8C", chip="#EADDE8", glow=".16"),
}

CSS = (".p{transform-box:fill-box;transform-origin:50% 50%}.b{transform-box:fill-box;transform-origin:50% 100%}"
       ".w{transform-box:fill-box;transform-origin:0 50%}")
MOTION = (
    f".a{{animation-duration:{CYCLE:g}s;animation-timing-function:linear;animation-iteration-count:infinite}}"
    f".scr{{animation:clr {CYCLE:g}s linear infinite}}"
    f"@keyframes clr{{0%,{100 - CLEAR / CYCLE * 100:.3f}%{{opacity:1}}100%{{opacity:0}}}}"
    ".bl{animation:blink 1.1s steps(1,end) infinite}@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}"
    ".lamp{animation:lamp 3.6s ease-in-out infinite}@keyframes lamp{0%,100%{opacity:1}50%{opacity:.25}}"
)
# hidden state and shown state of each entrance
ENTER = {
    "rise": ("opacity:0;transform:translateY(4px)", "opacity:1;transform:translateY(0)"),
    "show": ("opacity:0", "opacity:1"),
    "print": ("opacity:0", "opacity:1"),            # terminal output: there at once, no fade
    "pop": ("opacity:0;transform:scale(.8)", "opacity:1;transform:scale(1)"),
    "grow": ("transform:scaleY(0)", "transform:scaleY(1)"),
}


def twin(dark, light):
    """One self-theming SVG out of the dark and the light render of the same panel.
    Both drawings sit in the file; an internal prefers-color-scheme rule shows one of them."""
    head, d = dark.split("</style>", 1)
    head_l, l = light.split("</style>", 1)
    assert head == head_l, "dark and light must share size, text and animation rules"
    l = re.sub(r'id="(\w+)"', r'id="l\1"', l)                  # no duplicate ids
    l = re.sub(r'url\(#(\w+)\)', r'url(#l\1)', l)
    switch = ".L{display:none}@media (prefers-color-scheme:light){.D{display:none}.L{display:inline}}"
    end = "</svg>\n"
    assert d.endswith(end) and l.endswith(end)
    return f'{head}{switch}</style>\n<g class="D">{d[:-len(end)]}</g>\n<g class="L">{l[:-len(end)]}</g>\n{end}'


def cw(size=FS):
    """Width of one monospace character."""
    return size * 0.6


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pct(t):
    """A time in the cycle as a keyframe percentage."""
    return f"{max(0.0, min(t, CYCLE - CLEAR)) / CYCLE * 100:.3f}".rstrip("0").rstrip(".") + "%"


class Panel:
    def __init__(self, theme, w=PHONE):
        self.theme = theme
        self.w = w
        self.wide = w > 600
        self.c = THEMES[theme]
        self.body, self.live, self.defs = [], [], []     # static layer, animated layer, <defs>
        self.frames, self.multi = {}, []                 # keyframes body -> name, classes with two animations

    # ---- animation -----------------------------------------------------
    def frame(self, body):
        """Register one @keyframes body, return its name (also the class that plays it)."""
        return self.frames.setdefault(body, f"k{len(self.frames) + 1}")

    def k(self, kind, at, dur=.22, ease="ease-out"):
        """Class attribute value for an element that enters at `at` seconds into the cycle."""
        if kind == "print":
            dur, ease = .01, "step-end"
        hid, shown = ENTER[kind]
        return "a " + self.frame(f"0%,{pct(at)}{{{hid};animation-timing-function:{ease}}}{pct(at + dur)},100%{{{shown}}}")

    def window(self, a, b):
        """Class for an element that is on screen only between a and b. Give it opacity="0"."""
        first = "" if a <= 0 else f"0%{{opacity:0;animation-timing-function:step-end}}"
        return "a " + self.frame(f"{first}{pct(a)}{{opacity:1;animation-timing-function:step-end}}{pct(b)},100%{{opacity:0}}")

    def pulse(self, a, b, peak=1.0):
        """Class for a flash: nothing until a, `peak` opacity at a, faded out by b. Give it opacity="0"."""
        first = "" if a <= 0 else "0%{opacity:0;animation-timing-function:step-end}"
        return "a " + self.frame(f"{first}{pct(a)}{{opacity:{peak:g};animation-timing-function:ease-out}}{pct(b)},100%{{opacity:0}}")

    def sweep(self, x, y, w, at, h=FS * 1.3, fill="acc", peak=.3):
        """A highlight band that runs across one line from the left, then fades."""
        kf = (f"0%{{opacity:0;transform:scaleX(0);animation-timing-function:step-end}}"
              f"{pct(at)}{{opacity:{peak:g};transform:scaleX(0);animation-timing-function:ease-out}}"
              f"{pct(at + .4)}{{opacity:{peak:g};transform:scaleX(1);animation-timing-function:ease-in}}"
              f"{pct(at + 1.1)},100%{{opacity:0;transform:scaleX(1)}}")
        self.raw(f'<rect class="w a {self.frame(kf)}" opacity="0" x="{n(x)}" y="{n(y - FS * .98)}" width="{n(w)}" '
                 f'height="{n(h)}" rx="3" fill="{self.col(fill)}"/>', True)

    def col(self, name):
        return self.c.get(name, name)

    def raw(self, svg, live=False):
        (self.live if live else self.body).append(svg)

    # ---- text ----------------------------------------------------------
    def text(self, x, y, s, fill="fg", size=FS, bold=False, at=None, anchor=None, extra="", live=False, kind="rise"):
        a = [f'x="{n(x)}"', f'y="{n(y)}"', f'fill="{self.col(fill)}"']
        if size != FS:
            a.append(f'font-size="{n(size)}"')
        if bold:
            a.append('font-weight="700"')
        if anchor:
            a.append(f'text-anchor="{anchor}"')
        if len(s) > 1:
            a.append(f'textLength="{n(len(s) * cw(size))}"')
        if at is not None:
            a.append(f'class="{self.k(kind, at)}"')
        self.raw(f'<text {" ".join(a)}{extra}>{escape(s)}</text>', live or at is not None)
        return x + len(s) * cw(size)

    def spans(self, x, y, parts, size=FS, at=None, kind="rise"):
        """One line made of (text, colour, bold) runs."""
        total = sum(len(p[0]) for p in parts)
        bold = ' font-weight="700"'
        t = "".join(
            f'<tspan fill="{self.col(p[1])}"{bold if len(p) > 2 and p[2] else ""}>{escape(p[0])}</tspan>'
            for p in parts)
        a = [f'x="{n(x)}"', f'y="{n(y)}"', f'textLength="{n(total * cw(size))}"', 'xml:space="preserve"']
        if size != FS:
            a.append(f'font-size="{n(size)}"')
        if at is not None:
            a.append(f'class="{self.k(kind, at)}"')
        self.raw(f'<text {" ".join(a)}>{t}</text>', at is not None)
        return x + total * cw(size)

    def prompt(self, y, at=None):
        """lucas@lcsv:~$ and the x where the command starts."""
        self.spans(PAD, y, [("lucas@lcsv", "key"), (":~", "dim"), ("$", "ok", True)], at=at)
        return PAD + 14 * cw()

    def typed(self, x, y, s, at, dur=None, cursor_from=0.0, hold=0.35, bold=False):
        """A command typed one character at a time, with a cursor that follows it."""
        k = len(s)
        dur = dur or max(.3, k * .055)
        w = k * cw()
        i = len(self.defs) + 1
        step = f"animation-timing-function:steps({k},end)"
        grow = self.frame(f"0%,{pct(at)}{{width:0;{step}}}{pct(at + dur)},100%{{width:{n(w + 2)}px}}")
        move = self.frame(f"0%,{pct(at)}{{transform:translateX(-{n(w)}px);{step}}}{pct(at + dur)},100%{{transform:translateX(0)}}")
        seen = self.window(cursor_from, at + dur + hold).split()[1]
        self.multi.append(f".m{i}{{animation-name:{move},{seen}}}")
        self.defs.append(
            f'<clipPath id="c{i}"><rect class="a {grow}" x="{n(x)}" y="{n(y - FS)}" width="{n(w + 2)}" height="{n(FS * 1.4)}"/></clipPath>')
        self.text(x, y, s, bold=bold, extra=f' clip-path="url(#c{i})"', live=True)
        self.raw(f'<rect class="a m{i}" opacity="0" x="{n(x + w + 2)}" y="{n(y - FS * .86)}" width="{n(cw() * .9)}" '
                 f'height="{n(FS * 1.1)}" fill="{self.c["fg"]}"/>', True)
        return at + dur

    def cursor(self, x, y, at):
        """The idle cursor: appears at `at`, then blinks."""
        self.raw(f'<g class="{self.k("show", at, .01, "step-end")}"><rect class="bl" x="{n(x)}" y="{n(y - FS * .86)}" '
                 f'width="{n(cw() * .9)}" height="{n(FS * 1.1)}" fill="{self.c["fg"]}"/></g>', True)

    # ---- shapes --------------------------------------------------------
    def chip(self, x, y, label, at, size=16):
        """A rounded tag. Returns its width."""
        w = self.chip_width(label, size)
        self.raw(
            f'<g class="p {self.k("pop", at, .2)}">'
            f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="26" rx="6" fill="{self.c["chip"]}" stroke="{self.c["acc"]}" stroke-opacity=".55"/>'
            f'<text x="{n(x + 9)}" y="{n(y + 18.5)}" font-size="{size}" fill="{self.c["fg"]}" textLength="{n(len(label) * cw(size))}">{escape(label)}</text></g>', True)
        return w

    def chip_width(self, label, size=16):
        return len(label) * cw(size) + 18

    def tab(self, name, ok_at, pending="queued, waiting for lcsv load"):
        """Header of a loaded section: its name, and a [ .. ] that turns into [ ok ]."""
        c = self.c
        self.raw(f'<path d="M{PAD} 20l9 6.5-9 6.5z" fill="{c["acc"]}"/>')
        self.text(PAD + 16, 32, name, "key", bold=True)
        x = self.w - PAD - 6 * cw()
        wait = self.window(0, ok_at)
        self.raw(f'<text class="{wait}" opacity="0" x="{n(x)}" y="32" fill="{c["mute"]}" textLength="{n(6 * cw())}">[ .. ]</text>', True)
        self.spans(x, 32, [("[ ", "dim"), ("ok", "ok", True), (" ]", "dim")], at=ok_at)
        self.raw(f'<path d="M{PAD} 45H{self.w - PAD}" stroke="{c["acc"]}" stroke-opacity=".35"/>')
        if pending:
            self.raw(f'<text class="{wait}" opacity="0" x="{PAD}" y="76" fill="{c["mute"]}" font-size="16" '
                     f'textLength="{n(len(pending) * cw(16))}">{escape(pending)}</text>', True)

    # ---- output --------------------------------------------------------
    def render(self, h, title, desc, chrome=None, glow=False, css="", crt=0):
        """crt: seconds a soft scan band takes to cross the screen once per cycle (0 = no CRT look)."""
        c = self.c
        W = self.w
        dark = self.theme == "dark"
        over = []
        if crt:
            ink = "#020007" if dark else "#2D1B4E"
            self.defs.append(
                f'<pattern id="sl" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="3" fill="{ink}"/></pattern>'
                f'<radialGradient id="vg" cx="50%" cy="50%" r="75%"><stop offset=".7" stop-color="{ink}" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="{ink}" stop-opacity="{".34" if dark else ".07"}"/></radialGradient>'
                f'<linearGradient id="sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["dim"]}" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="{c["dim"]}" stop-opacity="{".1" if dark else ".07"}"/>'
                f'<stop offset="1" stop-color="{c["dim"]}" stop-opacity="0"/></linearGradient>')
            band = self.frame(f"0%{{opacity:1;transform:translateY(0)}}{pct(crt)}{{opacity:1;transform:translateY({n(h - 150)}px)}}"
                              f"{pct(crt + .01)},100%{{opacity:0;transform:translateY(0)}}")
            inner = f'x="2" y="31" width="{W - 4}" height="{n(h - 33)}"'
            over = [f'<rect {inner} fill="url(#sl)" opacity="{".1" if dark else ".02"}"/>', f'<rect {inner} fill="url(#vg)"/>',
                    f'<rect class="a {band}" opacity="0" x="2" y="31" width="{W - 4}" height="110" fill="url(#sb)"/>']
        motion = MOTION + "".join(f"@keyframes {k}{{{body}}}.{k}{{animation-name:{k}}}" for body, k in self.frames.items())
        motion += "".join(self.multi) + css
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{n(h)}" viewBox="0 0 {W} {n(h)}" role="img" '
            f'aria-labelledby="t d" font-family="{MONO}" font-size="{FS}">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            f'<style>{CSS}\n@media (prefers-reduced-motion:no-preference){{{motion}}}</style>',
        ]
        defs = list(self.defs)
        if glow:
            defs.append(f'<radialGradient id="g" cx="92%" cy="0%" r="85%"><stop offset="0" stop-color="{c["acc"]}" '
                        f'stop-opacity="{c["glow"]}"/><stop offset="1" stop-color="{c["acc"]}" stop-opacity="0"/></radialGradient>')
        if defs:
            out.append(f'<defs>{"".join(defs)}</defs>')
        box = f'x="1" y="1" width="{W - 2}" height="{n(h - 2)}" rx="11"'
        out.append(f'<rect {box} fill="{c["bg"]}"/>')
        if glow:
            out.append(f'<rect {box} fill="url(#g)"/>')
        if chrome:
            out.append(f'<path d="M1 30V12A11 11 0 0 1 12 1h{W - 24}a11 11 0 0 1 11 11v18z" fill="{c["bar"]}"/>')
            out.append(f'<circle cx="20" cy="16" r="5" fill="{c["acc"]}"/><circle cx="37" cy="16" r="5" fill="{c["dim"] if self.theme == "dark" else "#B895DD"}"/>'
                       f'<circle cx="54" cy="16" r="5" fill="{c["ok"]}"/>')
            out.append(f'<text x="{W / 2}" y="20.5" text-anchor="middle" font-size="12" fill="{c["dim"]}">{escape(chrome)}</text>')
        out.append(f'<rect {box} fill="none" stroke="{c["acc"]}" stroke-opacity=".7" stroke-width="1.5"/>')
        out.extend(self.body)
        if self.live:
            out.append('<g class="scr">')
            out.extend(self.live)
            out.append("</g>")
        out.extend(over)
        out.append("</svg>")
        return "\n".join(out) + "\n"
