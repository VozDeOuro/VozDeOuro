<!-- Picture rule: a source that tests the width must not also test prefers-color-scheme. GitHub rewrites the media of
     theme sources for viewers with a fixed theme, and the width test would be lost. Phone files theme themselves. -->

<img src="assets/header.svg" width="100%" alt="Lucas Carvalho, Security Automation Engineer in Toronto. The CN Tower and the waterfront under a sage moon.">

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/tagline-dark.svg">
    <img src="assets/tagline.svg" width="540" alt="I automate security work in Python, hunt threats, write YARA rules, run an Unraid homelab with 85 containers and reverse engineer malware.">
  </picture>
  <br>
  <a href="https://www.linkedin.com/in/lucasgcarvalho/"><img src="assets/linkedin.svg" width="110" alt="Lucas Carvalho on LinkedIn"></a>
  <a href="mailto:lucas@lcsv.com.br"><img src="assets/email.svg" width="184" alt="Email lucas@lcsv.com.br"></a>
  <a href="https://carvalho.to"><img src="assets/site.svg" width="134" alt="carvalho.to"></a>
</p>

## Boot log

<picture>
  <source media="(max-width: 600px)" srcset="assets/boot-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/boot-dark.svg">
  <img src="assets/boot-light.svg" width="100%" alt="Terminal: journalctl -b -u lucas. A boot log with years as timestamps. 2012: BackTrack 5, before Kali existed. WEP and WPS cracking, RFID and NFC card cloning, MITM, session hijacking. The rest is classified. 2016: first home server, an old notebook with Ubuntu Server, Samba and LGSM. 201x: ran a Garry's Mod server, read third-party Lua plugins, found malicious code. 2019: CTF podiums, Santander Security Cup 2nd and BSides São Paulo 3rd. Went to H2HC. 2020: first security job. First paycheck, 4 years after the first server. 2020: eCPPTv2. FIAP Cyber Defense, 2nd in class. Fireshell CTF 2nd. 2021: ISP router, rooted it and patched its kernel, a month of work. They swapped the model instead. 2021: DFIR and threat hunting, LockBit response for banks and retailers. Unbricked a friend's motherboard with an SPI clip on the BIOS chip. 2022: unlocked my own Xbox 360, NAND dump and glitch chain. 2024: vulnerability management, Tenable on 800+ assets, triage time down 96%. 2026: Seneca graduate certificate in cybersecurity, Honours, GPA 3.9. 2026: Security Automation Engineer, Toronto. Homelab today: an Unraid server, 85 containers, 22 scheduled jobs. OK: up 10 years, on payroll for 6.">
</picture>

## Arsenal

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/defense-dark.svg">
    <img src="assets/defense.svg" width="396" alt="Detection and response: Tenable, Nessus, Wazuh, YARA, MITRE ATT&amp;CK, Wireshark, threat hunting and DFIR">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/testing-dark.svg">
    <img src="assets/testing.svg" width="396" alt="Testing and reversing: Burp Suite, Nmap, Metasploit, Frida, x64dbg, IDA, Kali Linux and OSINT">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/automation-dark.svg">
    <img src="assets/automation.svg" width="396" alt="Automation: Python, Bash, PHP, Lua, Git, GitHub Actions, PostgreSQL, SAST and DAST">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/lab-dark.svg">
    <img src="assets/lab.svg" width="396" alt="Homelab: Unraid, Docker, Trivy, CrowdSec, Authentik SSO, Cloudflare WAF and Arch Linux">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/network-dark.svg">
    <img src="assets/network.svg" width="396" alt="Network: UniFi, firewalls and geo-blocking, IPv4 subnetting, policy-based routing, dual-WAN failover, DNS and Traefik">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hardware-dark.svg">
    <img src="assets/hardware.svg" width="396" alt="Hardware: SPI flash dump and reflash, router rooting and boot patching, and Xbox 360 NAND dumps">
  </picture>
</p>

## Quest log

<p align="center">
  <a href="https://github.com/VozDeOuro/voz.cron"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/feat-voz-cron-dark.svg">
    <img src="assets/feat-voz-cron.svg" width="396" alt="Main quest: voz.cron. Unraid plugin, a full rewrite of User Scripts. PHP 8.4, MIT, 305 tests. Submitted to Community Applications. Open the repo.">
  </picture></a>
  <a href="https://github.com/VozDeOuro/FiveM-Backdoor-find"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/feat-fivem-dark.svg">
    <img src="assets/feat-fivem.svg" width="396" alt="Side quest: FiveM-Backdoor-find. Python static scanner that hunts malicious Lua and JS in FiveM scripts. It began with a Garry's Mod server and a habit of reading plugins first. Open the repo.">
  </picture></a>
  <a href="https://github.com/VozDeOuro/LCSV_Launcher"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/feat-launcher-dark.svg">
    <img src="assets/feat-launcher.svg" width="396" alt="Side quest: LCSV_Launcher. A PrismLauncher fork (C++/Qt6) with a SHA-512 content store. Credit to the PrismLauncher team upstream. Open the repo.">
  </picture></a>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/feat-clickfix-dark.svg">
    <img src="assets/feat-clickfix.svg" width="396" alt="Boss defeated: a 5-stage ClickFix infection chain, reversed in one day. Moves: UA cloaking, payload hidden in a BMP, process hollowing into calc.exe, hash-resolved APIs, Steam dead-drop C2, Chrome app-bound encryption bypass. Private case: no write-up, no link.">
  </picture>
</p>

## Activity

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
    <img src="assets/stats.svg" width="396" alt="Last 12 months: active days, longest streak in days, and the share of contributions made in private repositories.">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/weekly-dark.svg">
    <img src="assets/weekly.svg" width="396" alt="Bar chart of my contributions per week over the last 12 months, with the busiest week highlighted in sage.">
  </picture>
</p>

<p align="center">
<picture>
  <source media="(max-width: 600px)" srcset="assets/snake-phone.svg">
  <img src="assets/snake.svg" width="100%" alt="My GitHub contribution calendar for the last year as one purple and sage grid, one square per day, bigger squares for busier days. A snake eats every active day in date order and grows with each bite, a little for a small square and a lot for a big one, then curls up in the empty days after today while the calendar grows back.">
</picture>
</p>

<picture>
  <source media="(max-width: 600px)" srcset="assets/coffee-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/coffee-dark.svg">
  <img src="assets/coffee-light.svg" width="100%" alt="Terminal: sudo pacman -S coffee. error: target not found: coffee. Fine. Scheduling it in voz.cron: 0 7 * * *">
</picture>
