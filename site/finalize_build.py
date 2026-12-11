#!/usr/bin/env python3
"""Last build step, after build_site.py and build_audio.py (or build_audio.py --off: then there is no build/audio and
nothing under it is versioned): cache-busting.
The host lets browsers keep css/js for hours, so a reader could get a new page with an old stylesheet or player script
(seen 7 Dec 2026: "Play everything" hidden because Chrome still held the old site.css).
Each link to a css/js file gets a short hash of that file, and on Cloudflare Pages `_headers` makes pages, css, js and
audio manifests revalidate on every visit. MP3s are named by content hash and stay cached."""
import hashlib, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "build")
def h(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:10]
n = 0
for d, _, fs in os.walk(OUT):
    for f in fs:
        if not f.endswith(".html"): continue
        q = os.path.join(d, f); t = open(q).read()
        def sub(m):
            target = os.path.normpath(os.path.join(d, m.group(2)))
            return f'{m.group(1)}"{m.group(2)}?v={h(target)}"' if os.path.exists(target) else m.group(0)
        t2 = re.sub(r'((?:src|href)=)"((?:\.\./)*(?:assets|audio)/[A-Za-z0-9_./-]+\.(?:css|js))(?:\?v=[0-9a-f]+)?"', sub, t)
        if t2 != t: open(q, "w").write(t2); n += 1
# No _headers file: pages and audio manifests already revalidate on every visit on Cloudflare Pages; only css/js/mp3 are kept (4 hours),
# and css/js are versioned above. MP3s are named by content hash.
import shutil
shutil.copy(os.path.join(HERE, "static", "404.html"), os.path.join(OUT, "404.html"))   # a real 404: without it the host answers a missing file with the home page and browsers cache that for hours
print(f"finalize_build: versioned asset links on {n} pages")
