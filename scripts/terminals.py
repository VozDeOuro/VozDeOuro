#!/usr/bin/env python3
"""Build the two terminal panels: the boot log and the coffee sign-off.

    python3 scripts/terminals.py

Writes assets/boot-dark.svg, boot-light.svg, boot-phone.svg and the same three for coffee.
The phone file holds both themes and switches by itself (twin() in termsvg.py), because
its <source> may only test the width: (max-width: 600px), never the colour scheme.
Edit the lists below, run the script, commit the SVGs. Asserts stop a line that is too long.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from termsvg import Panel, PAD, WIDE, PHONE, FS, cw, n, twin          # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"

COMMAND = "journalctl -b -u lucas"
# (stamp, phone rows of <= 33 characters, desktop rows of <= 70 characters, key line)
# x = year or month not on record. An empty phone list keeps the entry off the phone.
BOOT = [
    ("2012.x", ["backtrack 5, before kali existed.", "wep, wps, rfid/nfc cloning, mitm.", "the rest is classified."],
     ["backtrack 5, before kali existed. wep + wps cracking, rfid + nfc card",
      "cloning, mitm, session hijacking. the rest is classified."], False),
    ("2016.x", ["first server: old notebook, lgsm"], ["first home server: an old notebook, ubuntu-server, samba, lgsm"], False),
    ("201x.x", ["gmod: found malicious lua plugins"], ["ran a gmod server: read third-party lua plugins, found malicious code"], False),
    ("2019.x", ["2 ctf podiums. went to h2hc"], ["ctf podiums: santander security cup 2nd, bsides sp 3rd. went to h2hc"], False),
    ("2020.1", ["first paycheck (4 years late)"], ["first security job. first paycheck, 4 years after the first server"], True),
    ("2020.8", ["ecpptv2. fiap: 2nd in class"], ["ecpptv2. fiap cyber defense: 2nd in class. fireshell ctf 2nd"], False),
    ("2021.x", ["isp router: root + kernel patch", "a month of work.", "they swapped the model instead."],
     ["isp router: root + kernel patch, a month of work.", "they swapped the model instead."], True),
    ("2021.3", ["dfir: lockbit ir, yara, hunting"], ["dfir and threat hunting: lockbit response for banks and retailers"], False),
    ("20xx.x", ["unbricked a board: spi bios flash"], ["unbricked a friend's motherboard: spi clip on the bios chip, reflashed"], False),
    ("2022.x", ["own xbox 360: nand dump, glitch"], ["unlocked my own xbox 360: nand dump, glitch chain"], False),
    ("2024.5", ["tenable: 800+ assets, triage -96%"], ["vulnerability management: tenable on 800+ assets, triage time -96%"], False),
    ("2026.3", ["seneca grad cert: honours, 3.9"], ["seneca graduate certificate in cybersecurity: honours, gpa 3.9"], False),
    ("2026.7", ["security automation engineer"], ["security automation engineer, toronto"], False),
    ("2026.9", ["homelab: unraid, 85 containers"], ["homelab today: an unraid server, 85 containers, 22 scheduled jobs"], False),
]
BOOT_DONE = "up 10 years. on payroll for 6."
# Pause before each entry, in seconds. Uneven on purpose: a real boot log stutters.
GAPS = [.0, .34, .16, .5, .22, .12, .58, .1, .44, .14, .3, .12, .4, .2, .26]

COFFEE_CMD = "sudo pacman -S coffee"
COFFEE_ERR = "error: target not found: coffee"
COFFEE_FIX = {True: "# fine. scheduling it in voz.cron: 0 7 * * *", False: "# fine. voz.cron it is: 0 7 * * *"}
COFFEE_AT = 10.0            # seconds: after the boot log has finished


def panel(theme, wide):
    return Panel(theme, WIDE if wide else PHONE)


def boot(theme, wide):
    """Boot log: the command is typed, lines print with uneven timing, each stamp flashes,
    key lines get a highlight sweep, then [ ok ] pops in and the last line is typed."""
    p = panel(theme, wide)
    c = p.c
    y = 62
    x = p.prompt(y)
    t = p.typed(x, y, COMMAND, at=.5, dur=1.0) + .45
    y += 8
    said = []
    entries = [(s, d if wide else ph, key) for s, ph, d, key in BOOT if wide or ph]
    for k, (stamp, rows, key) in enumerate(entries):
        t += GAPS[k % len(GAPS)]
        for j, text in enumerate(rows):
            assert len(text) <= (70 if wide else 33), text
            y += 24
            at = t + j * .07
            head = [("[", "mute"), (stamp, "ok"), ("] ", "mute")] if j == 0 else [(" " * 9, "mute")]
            if key:
                p.sweep(PAD + 9 * cw() - 4, y, len(text) * cw() + 8, at + .12)
            p.spans(PAD, y, head + [(text, "key" if key else "fg", key)], at=at, kind="print")
            if j == 0:      # the stamp arrives bright, then settles
                p.raw(f'<text class="{p.pulse(at, at + .7)}" opacity="0" x="{n(PAD + cw())}" y="{n(y)}" fill="{c["fg"]}" '
                      f'font-weight="700" textLength="{n(len(stamp) * cw())}">{stamp}</text>', True)
        t += (len(rows) - 1) * .07 + (.35 if key else 0)
        said.append(f"[{stamp}] {' '.join(rows)}")
    # [ ok ] pops in with a glow, then the last line is typed and the cursor stays
    y += 30
    t += .5
    p.raw(f'<rect class="{p.pulse(t, t + .9, .55)}" opacity="0" x="{n(PAD - 4)}" y="{n(y - FS)}" width="{n(8 * cw() + 8)}" '
          f'height="{n(FS * 1.4)}" rx="4" fill="{c["ok"]}"/>', True)
    p.raw(f'<g class="p {p.k("pop", t, .25)}"><text x="{PAD}" y="{n(y)}" xml:space="preserve" textLength="{n(8 * cw())}">'
          f'<tspan fill="{c["mute"]}">[</tspan><tspan fill="{c["ok"]}" font-weight="700">  ok  </tspan>'
          f'<tspan fill="{c["mute"]}">]</tspan></text></g>', True)
    x = PAD + 9 * cw()
    end = p.typed(x, y, BOOT_DONE, at=t + .45, dur=1.2, cursor_from=t + .3, hold=.05, bold=True)
    p.cursor(x + len(BOOT_DONE) * cw() + 2, y, end + .05)
    desc = f"Terminal. {COMMAND}. Boot log with years as timestamps. " + ". ".join(said) + f". OK: {BOOT_DONE}"
    return p.render(y + 22, "Boot log", desc, chrome="lucas@lcsv: ~", glow=True, crt=end)


def coffee(theme, wide):
    """Sign-off kept from the old page, with a new last line."""
    p = panel(theme, wide)
    y = 62
    x = p.prompt(y)
    end = p.typed(x, y, COFFEE_CMD, at=COFFEE_AT, dur=.9)
    y += 26
    p.sweep(PAD - 4, y, len(COFFEE_ERR) * cw() + 8, end + .62, fill="key", peak=.22)
    p.text(PAD, y, COFFEE_ERR, "key", bold=True, at=end + .5, kind="print")
    y += 25
    fix = COFFEE_FIX[wide]
    assert len(fix) <= (78 if wide else 42), fix
    p.typed(PAD, y, fix, at=end + 1.3, dur=1.4, cursor_from=end + 1.2, hold=.3)
    y += 30
    x = p.prompt(y, at=end + 3.2)
    p.cursor(x, y, end + 3.2)
    return p.render(y + 20, COFFEE_CMD, f"Terminal. {COFFEE_CMD}. {COFFEE_ERR}. {COFFEE_FIX[True]}",
                    chrome="lucas@lcsv: ~", glow=True, crt=4)


def write(name, build):
    OUT.mkdir(exist_ok=True)
    files = {f"{name}-dark.svg": build("dark", True), f"{name}-light.svg": build("light", True),
             f"{name}-phone.svg": twin(build("dark", False), build("light", False))}
    for fname, svg in files.items():
        (OUT / fname).write_text(svg, encoding="utf8")
        print(f"{fname:20} {len(svg.encode()):6} bytes")


if __name__ == "__main__":
    write("boot", boot)
    write("coffee", coffee)
