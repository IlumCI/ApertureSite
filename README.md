# ApertureSite

Official home of <https://aperture.institute/>.

Static HTML and one stylesheet, assembled by a 200-line script. No JavaScript,
no framework, no dependencies beyond a Python interpreter, and nothing to
install.

## Layout

    content/       page bodies -- the inside of #main, and nothing else
    build.py       stamps the shared chrome onto each one; also --check
    style.css      the whole of the design
    img/           assets, copied from the GLaDOS repo rather than hotlinked
    *.html         generated; edit content/ instead

```
python build.py --build     write every page from content/
python build.py --check     resolve every internal link, non-zero on a break
```

The generator exists for one reason. Seven pages means seven copies of the
same navigation, and the sibling repository already records what that costs:
its download page went stale twice in a row and both times silently, because
a link that has rotted looks exactly like one that has not until somebody
clicks it. The chrome is written once, in `build.py`, and `--check` refuses to
pass on a broken internal link.

## Why this is a separate repository

GitHub Pages allows one custom domain per repository, and
[IlumCI/GLaDOS](https://github.com/IlumCI/GLaDOS) holds
`glados.aperture.institute`. The apex therefore needs its own repository, which
is this one. The two sites share a palette and nothing else — no shared build,
no submodule, no common tooling.

Assets in `img/` are copied from the GLaDOS repository rather than referenced
across domains, so this site has no runtime dependency on that one.

## The design, in one paragraph

Two references, deliberately crossed. The *arrangement* is linux.org as it
stands today: a sticky tab bar over a grid of cards with a right rail. The
*rendering* is SourceForge around 2005 — hard one-pixel bevels, a header strip
on every box, dense 12px Verdana, underlined links, dotted rules, and no
rounded corner or blurred shadow anywhere. The palette is lifted unchanged from
the GLaDOS stylesheet, which itself copies linux.org's 2005 layout, so the two
properties read as one organisation seen at two moments.

The page is full width on purpose. The GLaDOS stylesheet argues the point in
its own header: the 2005 original was fixed at 850px because screens were
1024x768, and reproducing that today is not period accuracy, it is a narrow
strip of content between two fields of grey. Prose flows into two, three or
four columns by viewport instead, which keeps a readable measure while still
using the window.

## What goes on it

GLaDOS and its research output, and nothing else for now. Every figure on the
page was counted rather than recalled, and every date comes from git history.
The two research cards carry the numbers that make the point — a variant that
scored 0.0% and a benchmark row that reads 0.0% for every model including the
largest — because a page showing only the successes is not a record of
research.

Nothing is listed here that has not been published elsewhere first.

## Previewing it

Any static server; there is nothing to compile.

```
python -m http.server 8731
```

Then open <http://127.0.0.1:8731/>. Check it at a wide viewport as well as a
narrow one: the column rules engage at 1100px and again at 1600px, and the
layout is at its emptiest in between if a card is added without content to
fill it.

## Deployment

GitHub Pages, from `main` at the repository root. `CNAME` carries
`aperture.institute`. DNS is Cloudflare; the record must be **DNS-only** while
GitHub provisions its certificate, since the proxy intercepts the ACME
challenge. If the proxy is enabled afterwards, the SSL/TLS mode must be **Full**
or **Full (strict)** — **Flexible** makes Cloudflare talk HTTP to Pages, which
redirects to HTTPS, which loops.

## Licence

Copyright 2026. All rights reserved. The source is published so it can be read.

GLaDOS, Aperture Science and Portal are properties of Valve Corporation. This
project is independent and is not affiliated with, endorsed by, or connected to
Valve in any way.
