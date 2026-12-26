# Draws every card of the profile README into src/: the hand-made ones (hero, terminal, stack) and the ones from live
# GitHub data (stats, heatmap, months, project cards). Run: GH_TOKEN=... python draw.py && python build.py
# A GitHub Action runs both every night, so the numbers stay current.
import datetime as dt, json, os, subprocess, textwrap, urllib.request
from collections import defaultdict
from xml.sax.saxutils import escape as esc

LOGIN = 'oric212'
ACC = '#5cb8ff'      # accent colour: change this one value to re-theme every card
ACC_DIM = ['#102a44', '#18487a', '#2f7fd0', ACC]   # heatmap shades, low -> high
ACC_INK = '#0b2a45'  # small text on an accent background

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
DOTS = '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>'
def card(w, h, stroke='#26262d'):
    return f'<rect width="{w}" height="{h}" rx="22" fill="#0e0e11"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{stroke}"/>'
def w(name, s): open(f'src/{name}.svg', 'w', encoding='utf-8').write(s)
os.makedirs('src', exist_ok=True)

# ---- hero: pixel-art gamepad + name ----
PAD = ['..############..',
       '.##############.',
       '###D#######A####',
       '##DDD#####A#A###',
       '###D#######A####',
       '################',
       '#####......#####',
       '####........####',
       '.##..........##.']
px, cells = 11, []
for r, row in enumerate(PAD):
    for c, ch in enumerate(row):
        if ch == '.': continue
        col = {'#': '#f1f1ec', 'D': '#0e0e11', 'A': ACC}[ch]
        cells.append(f'<rect x="{c*px}" y="{r*px}" width="{px}" height="{px}" fill="{col}"/>')
chips = [('game recompilation', 1), ('C++ · C#', 0), ('apps & backends', 0)]
x, cs = 252, []
for i, (t, hot) in enumerate(chips):
    cw = len(t) * 8.4 + 30
    cs.append(f'<g class="up" style="animation-delay:{.45 + i*.08:.2f}s"><rect x="{x:.0f}" y="214" width="{cw:.0f}" height="36" rx="18" fill="#15151a" stroke="{ACC if hot else "#2c2c34"}"/><text x="{x + 15:.0f}" y="237" class="m" font-size="14" fill="#f1f1ec">{esc(t)}</text></g>')
    x += cw + 12
w('hero', HEAD.format(w=1200, h=300, a="Hi, I'm Ori. CS student and software developer. I take old games apart and get them running on modern PCs.",
  css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}') + DOTS + card(1200, 300) + f'''
<g class="up" transform="translate(44,100)">{''.join(cells)}</g>
<text x="250" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="#f1f1ec" style="animation-delay:.1s">Hi, I'm</text>
<rect x="454" y="60" width="128" height="76" rx="12" fill="{ACC}" class="up" style="animation-delay:.2s"/>
<text x="466" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="#0e0e11" style="animation-delay:.2s">Ori</text>
<text x="252" y="176" class="s up" font-size="23" fill="#b9b9c0" style="animation-delay:.3s">CS student. I take old games apart and get them running on modern PCs.</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 1060 70)"><rect x="985" y="44" width="150" height="50" rx="10" fill="{ACC}"/><text x="1060" y="76" class="m" font-size="19" font-weight="700" fill="#0e0e11" text-anchor="middle">@oric212</text></g></g>
</svg>''')

# ---- terminal ----
lines = [('$', 'whoami', 'p'), ('', 'ori cohen  ·  cs student  ·  software developer', 'b'),
         ('', 'I take old games apart and get them running on modern PCs.', 'o'),
         ('$', 'cat now.txt', 'p'),
         ('→', "Ultimate Budokai Tenkaichi: BT3's combat and BT2's story in one PC game", 'n'),
         ('→', 'BT2-Recomp: Budokai Tenkaichi 2 (PS2), native on Windows and Linux', 'n'),
         ('→', 'recompiling Hugo: The Evil Mirror (PS1) into a native Windows game', 'n'),
         ('→', 'LyricsMatch: live, line-by-line lyrics for karaoke in the car', 'n'),
         ('→', 'building apps and backends with FastAPI, React Native and JavaFX', 'n'),
         ('→', 'learning big data: Hadoop, Spark and Spark SQL', 'n')]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i: y += 12
    pc = ACC if p == '$' else '#7f7f88'
    tc = {'p': '#f1f1ec', 'b': '#f1f1ec', 'o': '#b9b9c0', 'n': '#d9d9d4'}[k]
    fw = '700' if k in 'pb' else '400'
    out.append(f'<g class="ty" style="animation-delay:{.4 + i*.35:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{p}</text>' if p else '') +
               f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{esc(t)}</text></g>')
    y += 34
H = y + 52
out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines)*.35:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{ACC}">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="{ACC}" class="bl"/></g>')
w('terminal', HEAD.format(w=1200, h=H + 20, a='whoami: Ori Cohen, CS student and software developer. Now: Ultimate Budokai Tenkaichi, BT2-Recomp for Windows and Linux, recompiling Hugo: The Evil Mirror, LyricsMatch, apps and backends, learning Hadoop, Spark and Spark SQL.',
  css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}') + DOTS + card(1200, H + 20) + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="#121217" stroke="#26262d"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="{ACC}"/>
<text x="600" y="57" class="m" font-size="14" fill="#7f7f88" text-anchor="middle">ori@{LOGIN}: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="#26262d"/>
{''.join(out)}
</svg>''')

# ---- stack ----
STACK = [('languages', ['C', 'C++', 'C#', 'Java', 'Kotlin', 'Python', 'JavaScript', 'TypeScript']),
         ('frameworks', ['FastAPI', 'React Native', 'JavaFX', 'WPF', 'Unity', 'SDL2']),
         ('tools', ['PostgreSQL', 'SQLite', 'Docker', 'CMake', 'Git'])]
rows, y = [], 132
for i, (label, items) in enumerate(STACK):
    rows.append(f'<text x="48" y="{y + 23}" class="m up" font-size="14" fill="#7f7f88" style="animation-delay:{.1 + i*.1:.2f}s">{label}</text>')
    x = 200
    for j, t in enumerate(items):
        cw = len(t) * 9 + 32
        hot = i == 0 and j < 3
        rows.append(f'<g class="up" style="animation-delay:{.15 + i*.1 + j*.03:.2f}s"><rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="36" rx="18" fill="#15151a" stroke="{ACC if hot else "#2c2c34"}"/><text x="{x + 16:.0f}" y="{y + 24}" class="m" font-size="15" fill="#f1f1ec">{esc(t)}</text></g>')
        x += cw + 10
    y += 56
w('stack', HEAD.format(w=1200, h=y + 30, a='Stack. Languages: ' + ', '.join(STACK[0][1]) + '. Frameworks: ' + ', '.join(STACK[1][1]) + '. Tools: ' + ', '.join(STACK[2][1]) + '.', css='') + DOTS + card(1200, y + 30) + f'''
<text x="48" y="80" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#f1f1ec">What I build with</text>
{''.join(rows)}
</svg>''')

# ---- live GitHub numbers ----
token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
HDR = {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'}
def gql(q): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), HDR)))['data']
def rest(path): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/' + path, headers=HDR)))

cal = gql('{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN)['user']['contributionsCollection']['contributionCalendar']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in cal['weeks']]
days = [d for w_ in weeks for d in w_]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
months = defaultdict(int)
for d, n in days: months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)}
bk = max(full, key=full.get)
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

# stats: 3 tiles
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
         (fmt(full[bk]), ['my most productive month,', dt.date(bk[0], bk[1], 1).strftime("%B %Y")], 0),
         (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0)]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 376
    fg, sub, bg = ('#0e0e11', ACC_INK, ACC) if hot else ('#f1f1ec', '#9d9da5', '#15151a')
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{ACC if hot else '#26262d'}"/>
<text x="{x+22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>
<text x="{x+22}" y="220" class="m" font-size="14" fill="{sub}">{small[0]}</text><text x="{x+22}" y="242" class="m" font-size="14" fill="{sub}">{small[1]}</text></g>''')
w('stats', HEAD.format(w=1200, h=316, a=f"On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in my most productive month, {tiles[2][0]} as my record for a single day.", css='') + DOTS + card(1200, 316) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#f1f1ec">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="#7f7f88" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')

# heatmap: the last 26 weeks, one cell per day with its count
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
def shade(n):
    if not n: return '#17171c', None
    lv = sum(n > c for c in cut)
    return ACC_DIM[lv], ['#a9d4ff', '#f1f1ec', '#0e0e11', '#0e0e11'][lv]
cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month); labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="#9d9da5">{d.strftime("%b")}</text>')
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        bg, fg = shade(n)
        cells.append(f'<g class="pop" style="animation-delay:{ci*.025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>' + (f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>' if n else '') + '</g>')
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate(['#17171c'] + ACC_DIM))
w('heatmap', HEAD.format(w=1200, h=490, a=f'{fmt(six)} contributions in the last 6 months, shown per day.', css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}') + DOTS + card(1200, 490) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{ACC}">{fmt(six)}<tspan fill="#f1f1ec" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="#7f7f88">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="#7f7f88" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="#7f7f88">more</text>
</svg>''')

# months: the last 12 months as bars, the current month marked "so far"
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]; h = max(3, 190 * n / top); x = 48 + i * 92.5; y = 300 - h
    hot = k == bk
    bars.append(f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{ACC if hot else '#2e2e36'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{ACC if hot else '#d9d9d4'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="#9d9da5" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>''' + (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="#7f7f88" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''))
w('months', HEAD.format(w=1200, h=370, a=f'Contributions per month over the last 12 months, up to {fmt(full[bk])} in the best month.', css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}') + DOTS + card(1200, 370) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#f1f1ec">Up to <tspan fill="{ACC}">{fmt(full[bk])}</tspan> contributions a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="#26262d"/>
{''.join(bars)}
</svg>''')

# project cards: live star counts, two cards per row in the README
PROJECTS = [  # (file, repo, description, tech, team project?)
    ('p-bt2', 'oric212/BT2-Recomp', 'Budokai Tenkaichi 2 from the PS2, recompiled to run natively on Windows and Linux.', 'C++', 0),
    ('p-ubt', 'oric212/Ultimate-Budokai-Tenkaichi', "Budokai Tenkaichi 3's combat and Budokai Tenkaichi 2's story, in one PC game.", 'C · Python', 0),
    ('p-lyrics', 'oric212/LyricsMatch', 'Live lyrics for karaoke in the car, on Android, Android Auto and Windows.', 'Kotlin · C#', 0),
    ('p-blipblop', 'oric212/BlipBlop-Modern', 'A game from my childhood, updated for modern Windows.', 'C++ · SDL2', 0),
    ('p-fridge', 'netanel770/Fridge9000', 'Smart fridge that recognizes products and tracks expiration dates.', 'Python · FastAPI · React Native', 1),
    ('p-guess', 'oric212/GuessMarket', 'Prediction market with LMSR pricing and order book trading.', 'Java · Tomcat · JavaFX', 0),
    ('p-grade', 'oric212/GradePilot', 'Degree grade tracker without the ads, in Hebrew and English.', 'C# · JavaScript · SQLite', 0),
    ('p-spacex', 'idanyossi/SpaceXonix', 'AirXonix with a space theme.', 'C# · Unity', 1),
]
for i, (fname, repo, desc, tech, team) in enumerate(PROJECTS):
    try: stars = rest(f'repos/{repo}')['stargazers_count']
    except Exception as e: print('stars unavailable for', repo, e); stars = 0
    name = repo.split('/')[1]
    hot = i == 0
    dl = textwrap.wrap(desc, 50)[:2]
    tag = f'<rect x="{532 - 128}" y="158" width="128" height="30" rx="15" fill="#15151a" stroke="#2c2c34"/><text x="{532 - 64}" y="178" class="m" font-size="13" fill="#9d9da5" text-anchor="middle">team project</text>' if team else ''
    w(fname, HEAD.format(w=580, h=220, a=f'{name}: {desc} {tech}. {stars} stars.', css='') + DOTS + card(580, 220, ACC if hot else '#26262d') + f'''
<text x="46" y="70" class="s up" font-size="{32 if len(name) < 22 else 26}" font-weight="800" letter-spacing="-1" fill="#f1f1ec">{esc(name)}</text>
<text x="532" y="68" class="m up" font-size="16" font-weight="700" fill="{ACC if stars else '#7f7f88'}" text-anchor="end">★ {stars}</text>
''' + ''.join(f'<text x="48" y="{108 + j*24}" class="m up" font-size="15" fill="#b9b9c0" style="animation-delay:.1s">{esc(l)}</text>' for j, l in enumerate(dl)) + f'''
<circle cx="54" cy="173" r="6" fill="{ACC}"/><text x="70" y="178" class="m up" font-size="14" fill="#d9d9d4" style="animation-delay:.2s">{esc(tech)}</text>
{tag}
</svg>''')
print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk])
