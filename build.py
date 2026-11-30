#!/usr/bin/env python3
"""Stamps a release into Team: the build's fingerprint in app.js (`var BUILD = '…'`) and /version.txt, and `?v=` on
index.html's app.css, app.js and filedrop.js – so a tab running yesterday's code reloads itself once, and the first load
after a release never takes old files from a cache. Run it after changing anything in public/.

    python3 build.py          stamp
    python3 build.py --check  exit 1 if the stamps are out of date (the tests run this)
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
check = '--check' in sys.argv
stale = []

import hashlib
PUB = os.path.join(HERE, 'public')
def _pubfiles():
    L = []
    for root, _, fs in os.walk(PUB):
        for f in sorted(fs):
            if f.endswith(('.js', '.css', '.html')) and f not in ('sw.js',) and root.find(os.sep + 'vendor') < 0:
                L.append(os.path.join(root, f))
    return sorted(L)
_h = hashlib.sha256()
for f in _pubfiles():
    b = open(f, 'rb').read()
    if f.endswith(os.sep + 'app.js'): b = re.sub(rb"var BUILD = '[0-9a-f]*';", b"var BUILD = '';", b)
    if f.endswith(os.sep + 'index.html'): b = re.sub(rb'\?v=[0-9a-f]*"', b'"', b)   # its own ?v= stamps don't count
    _h.update(f[len(PUB):].encode() + b'\0' + b)
_sig = _h.hexdigest()[:12]
_app = os.path.join(PUB, 'app.js'); _a = io.open(_app, encoding='utf-8').read()
_a2 = re.sub(r"var BUILD = '[0-9a-f]*';", "var BUILD = '%s';" % _sig, _a)
# the page asks for its scripts and styles with this release, so the first load after a release never takes yesterday's from a cache (2026-11-29)
_ix = os.path.join(PUB, 'index.html'); _i = io.open(_ix, encoding='utf-8').read()
_i2 = re.sub(r'(src|href)="(/app\.css|/app\.js|/dc/filedrop\.js)(\?v=[0-9a-f]*)?"', lambda m: '%s="%s?v=%s"' % (m.group(1), m.group(2), _sig), _i)
for _rel, _data in (('app.js', _a2), ('version.txt', _sig + '\n'), ('index.html', _i2)):
    _p = os.path.join(PUB, _rel); _old = open(_p, 'rb').read() if os.path.exists(_p) else None
    if _old != _data.encode('utf-8'):
        if check: stale.append(_rel)
        else: open(_p, 'wb').write(_data.encode('utf-8'))

if check:
    if stale: print('Team stamps out of date (run python3 build.py):', ', '.join(stale)); sys.exit(1)
    print('Team stamps up to date')
else:
    print('Team: stamped', _sig)
