#!/usr/bin/env python3
"""Assemble the site from content fragments, and check that it hangs together.

The chrome -- head metadata, masthead, tab bar, breadcrumb, footer -- is
written once here and stamped onto every page. The alternative is six copies
of the same navigation, and the sibling repository already records what that
costs: the GLaDOS download page went stale twice in a row and both times
silently, because a link that has rotted looks exactly like a link that has
not until somebody clicks it.

    build.py --build     write every page from content/
    build.py --check     resolve every internal link and exit non-zero on a break

Content fragments live in content/. Each is the inside of <div id="main">
and nothing else, so a fragment is editable without meeting a <head>.
"""

import argparse
import os
import re
import sys

SITE = "https://aperture.institute"
HERE = os.path.dirname(os.path.abspath(__file__))

# path, content fragment, nav key, <title>, meta description, breadcrumb trail
PAGES = [
    ("index.html", "index", "home",
     "Aperture Institute: operating systems and machine reasoning, measured",
     "Aperture Institute builds operating systems and machine reasoning from "
     "scratch, measures them before claiming anything, and publishes the "
     "negative results alongside the working ones.",
     []),
    ("projects/index.html", "projects", "projects",
     "Projects -- Aperture Institute",
     "What is built here. GLaDOS: a from-scratch ring-0 operating system in "
     "Rust with a language model running inside the kernel.",
     [("Projects", None)]),
    ("research/index.html", "research", "research",
     "Research -- Aperture Institute",
     "How a language model runs inside a kernel with no syscalls, no process "
     "isolation and one address space. Written up from the source.",
     [("Research", None)]),
    ("research/model-in-the-kernel.html", "post-model", "research",
     "The model is in the kernel, so a tool call is a function call",
     "What changes when the language model lives in ring 0 with the drivers: "
     "no syscalls, no serialisation, and a checkpoint that is never copied.",
     [("Research", "/research/"), ("The model is in the kernel", None)]),
    ("research/constrained-decoding.html", "post-decoding", "research",
     "Constrained decoding: making a wrong answer unreachable",
     "The grammar is built from the live applet table, so an applet that does "
     "not exist cannot be spelled. Read-only mode removes applets before "
     "sampling rather than checking afterwards.",
     [("Research", "/research/"), ("Constrained decoding", None)]),
    ("research/routing-without-inference.html", "post-routing", "research",
     "The router that never runs the model",
     "A closed-form ridge regression over one hidden state decides which "
     "applet to run in about 1.6 ms, with no transformer forward pass, and "
     "beats the decoder that does.",
     [("Research", "/research/"), ("Routing without inference", None)]),
    ("research/wrong-without-being-broken.html", "post-wrong",
     "research",
     "A model can be wrong without being broken",
     "RoPE pairing, QK-Norm, head width and the pre-tokenizer regex each "
     "produce a network that loads, runs, stays numerically well behaved and "
     "writes fluent text while being wrong.",
     [("Research", "/research/"), ("Wrong without being broken", None)]),
    ("research/felixitas-and-glados.html", "post-felixitas", "research",
     "Felixitas, and the road into ring 0",
     "A local 18.5B-A1.3B coding model with measured results, and the three routes "
     "by which its verified traces, harness and architecture could meet a "
     "ring-0 operating system.",
     [("Research", "/research/"), ("Felixitas and GLaDOS", None)]),
]

NAV = [
    ("home",     "Home",     "/",              False),
    ("projects", "Projects", "/projects/",     False),
    ("research", "Research", "/research/",     False),
    ("glados",   "GLaDOS",   "https://glados.aperture.institute/", True),
    ("download", "Download", "https://glados.aperture.institute/download/", True),
    ("source",   "Source",   "https://github.com/IlumCI/GLaDOS", True),
]


def head(path, title, desc):
    url = SITE + "/" + ("" if path == "index.html" else path.replace("index.html", ""))
    # Depth decides how many levels up the stylesheet and images are. Absolute
    # paths would be simpler and would break every local preview.
    up = "../" * path.count("/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Aperture Institute">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/img/og.png">
<link rel="icon" href="{up}img/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="{up}img/icon-180.png">
<link rel="stylesheet" href="{up}style.css">
<script>
(function () {{
  try {{
    var t = localStorage.getItem('aperture-theme');
    if (t === 'light' || t === 'dark')
      document.documentElement.setAttribute('data-theme', t);
  }} catch (e) {{}}
}})();
document.addEventListener('DOMContentLoaded', function () {{
  var b = document.querySelector('[data-theme-toggle]');
  if (!b) return;
  b.addEventListener('click', function () {{
    var root = document.documentElement;
    var dark = root.getAttribute('data-theme') === 'dark' ||
      (!root.hasAttribute('data-theme') &&
       window.matchMedia('(prefers-color-scheme: dark)').matches);
    var next = dark ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try {{ localStorage.setItem('aperture-theme', next); }} catch (e) {{}}
  }});
}});
</script>
</head>
<body>
<a class="skip" href="#body">Skip to content</a>
<div id="page">
"""


def masthead(up):
    return f"""
<div id="masthead">
  <a class="mark" href="{up or './'}"><img src="{up}img/wordmark.png" alt="Aperture Institute" width="666" height="169"></a>
  <div class="tag">
    <b>Operating systems and machine reasoning.</b><br>
    Built from scratch. Measured before it is claimed.
  </div>
  <button class="themebtn" type="button" data-theme-toggle aria-label="Switch between the light and dark theme" title="Light or dark"><span class="tmoon" aria-hidden="true">&#9790;</span><span class="tsun" aria-hidden="true">&#9788;</span></button>
</div>
"""


def nav(active):
    out = ['<div id="nav">', "  <ul>"]
    for key, label, href, external in NAV:
        cls = []
        if key == active:
            cls.append("here")
        if external:
            cls.append("ext")
        c = f' class="{" ".join(cls)}"' if cls else ""
        out.append(f'    <li><a{c} href="{href}">{label}</a></li>')
    out += ["  </ul>", "</div>"]
    return "\n".join(out) + "\n"


def crumb(trail):
    parts = ['<a href="/">Home</a>'] if trail else ["Home"]
    for label, href in trail:
        parts.append(f'<a href="{href}">{label}</a>' if href else label)
    return '<div id="crumb">' + " &rsaquo; ".join(parts) + "</div>\n"


FOOTER = """
<div id="footer">
  <p>GLaDOS, Aperture Science and Portal are properties of Valve Corporation. This project is independent and is not affiliated with, endorsed by, or connected to Valve in any way.</p>
  <p>Copyright 2026. All rights reserved. The source is published so it can be read; redistribution and derivatives need asking. One file (<code>src/dev/rtl8188eu_tables.rs</code>) is GPL-2.0 from the Linux kernel and carries its own terms; borrowed diagrams are listed on <a href="https://glados.aperture.institute/credits.html">the credits page</a>.</p>
  <p>No cookies, no analytics, no telemetry of any kind. Last updated 2026-12-09.</p>
</div>

</div>
</body>
</html>
"""


def build():
    written = 0
    for path, frag, active, title, desc, trail in PAGES:
        src = os.path.join(HERE, "content", frag + ".html")
        with open(src, encoding="utf-8") as f:
            body = f.read()
        up = "../" * path.count("/")
        body = body.replace("{{UP}}", up)
        page = (head(path, title, desc) + masthead(up) + nav(active)
                + crumb(trail) + body.rstrip() + "\n" + FOOTER)
        dst = os.path.join(HERE, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
        written += 1
    sitemap(PAGES)
    print("build: %d pages, 1 sitemap" % written)


def sitemap(pages):
    urls = []
    for path, _, _, _, _, _ in pages:
        loc = SITE + "/" + ("" if path == "index.html" else path.replace("index.html", ""))
        pri = "1.0" if path == "index.html" else "0.8"
        urls.append('<url><loc>%s</loc><lastmod>2026-12-09</lastmod>'
                    '<changefreq>weekly</changefreq><priority>%s</priority></url>' % (loc, pri))
    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                + "".join(urls) + "</urlset>\n")


def check():
    """Every internal href must resolve to a file that exists.

    Only internal ones. Reaching across the network would make the check a
    test of somebody else's uptime, and a link checker that fails when GitHub
    is slow gets ignored, which is worse than not having one.
    """
    ok, broken = 0, []
    for path, _, _, _, _, _ in PAGES:
        full = os.path.join(HERE, path)
        if not os.path.exists(full):
            broken.append((path, "<page not built>"))
            continue
        with open(full, encoding="utf-8") as f:
            text = f.read()
        for href in re.findall(r'(?:href|src)="([^"]+)"', text):
            if href.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = href.split("#")[0].split("?")[0]
            if not target:
                continue
            if target.startswith("/"):
                cand = os.path.join(HERE, target.lstrip("/"))
            else:
                cand = os.path.join(os.path.dirname(full), target)
            if target.endswith("/") or os.path.isdir(cand):
                cand = os.path.join(cand, "index.html")
            if os.path.exists(cand):
                ok += 1
            else:
                broken.append((path, href))
    for page, href in broken:
        print("  BROKEN  %s -> %s" % (page, href))
    print("check: %d internal ok, %d broken" % (ok, len(broken)))
    return 1 if broken else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build", action="store_true", help="write every page")
    ap.add_argument("--check", action="store_true", help="resolve every internal link")
    a = ap.parse_args()
    if not (a.build or a.check):
        ap.error("pick --build or --check")
    if a.build:
        build()
    sys.exit(check() if a.check else 0)
