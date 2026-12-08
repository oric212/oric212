# Inlines subset copies of the fonts (Schibsted Grotesk, JetBrains Mono, both SIL Open Font License) into each SVG,
# so GitHub shows the real type. Run: python build.py (needs fonttools + brotli). Reads src/*.svg, writes img/*.svg
import base64, glob, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont
FONTS = {'SG': 'fonts/SchibstedGrotesk.woff2', 'JB': 'fonts/JetBrainsMono.woff2'}
os.makedirs('img', exist_ok=True)

def face(name, text):
    f = TTFont(FONTS[name])
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}" % (name, base64.b64encode(b.getvalue()).decode())

for src in sorted(glob.glob('src/*.svg')):
    svg = open(src, encoding='utf-8').read()
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = ''.join(re.findall(r'>([^<>]+)<', body)).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>') + ' '
    used = [n for n in FONTS if f"'{n}'" in svg]
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in used))
    out = 'img/' + os.path.basename(src)
    open(out, 'w', encoding='utf-8').write(svg)
    print(out, round(len(svg) / 1024), 'KB')

# Point the README at each card with a content hash (img/x.svg?v=abc123), so browsers and GitHub's cache
# fetch the new image whenever a card changes instead of showing a stale copy.
import hashlib
readme = open('README.md', encoding='utf-8').read()
for out in glob.glob('img/*.svg'):
    v = hashlib.sha1(open(out, 'rb').read()).hexdigest()[:8]
    name = 'img/' + os.path.basename(out)
    readme = re.sub(re.escape(name) + r'(\?v=\w+)?"', f'{name}?v={v}"', readme)
open('README.md', 'w', encoding='utf-8').write(readme)
