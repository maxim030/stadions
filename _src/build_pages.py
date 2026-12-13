"""Genereert per stadion een Duitstalige pagina + sitemap.xml + robots.txt.
Gebruik: python3 build_pages.py <repo-map>
Leest /tmp/sm.json (S en M uit _data.js) en _ratings.json (momentopname Supabase).
"""
import json, sys, os, re, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _anreise import A as ANREISE, LINKS

REPO = sys.argv[1]
BASE = 'https://duitsevoetbalbeleving.be'
d = json.load(open('/tmp/sm.json'))
S, M = d['S'], d['M']
R = json.load(open(os.path.join(os.path.dirname(__file__), '_ratings.json')))
RS = {r['stadium']: float(r['stars']) for r in R['s']}
RM = {r['match_id']: float(r['stars']) for r in R['m']}
RA = {r['match_id']: float(r['stars']) for r in R['a']}
TODAY = datetime.date.today()

CITY = {'Keulen': 'Köln', 'Aken': 'Aachen'}
DAYS = {'Ma': 'Mo', 'Di': 'Di', 'Wo': 'Mi', 'Do': 'Do', 'Vr': 'Fr', 'Za': 'Sa', 'Zo': 'So'}
CLUB = {  # nette schrijfwijze i.p.v. HOOFDLETTERS
    'sip': 'Borussia Dortmund', 'msa': 'Fortuna Düsseldorf', 'vel': 'FC Schalke 04', 'msv': 'MSV Duisburg',
    'bpk': 'Borussia Mönchengladbach', 'rhe': '1. FC Köln', 'boc': 'VfL Bochum', 'mew': '1. FSV Mainz 05',
    'lps': '1. FC Saarbrücken', 'fws': '1. FC Kaiserslautern', 'ksc': 'Karlsruher SC', 'tsg': 'TSG Hoffenheim',
    'tiv': 'Alemannia Aachen'}

e = lambda s: html.escape(str(s), quote=True)
de1 = lambda x: f'{x:.1f}'.replace('.', ',')
de2 = lambda x: f'{x:.2f}'.replace('.', ',')
mean = lambda l: sum(l) / len(l) if l else 0
shrink = lambda l, m: (sum(l) + m) / (len(l) + 1) if l else 0
mid = lambda m: m[0] + '|' + m[6]
friendly = lambda m: 'oefenmatch' in m[7].lower()


def crowd(s):
    s = s.replace('Uitverkocht', 'Ausverkauft').replace('oefenmatch', 'Testspiel').replace('coronamaatregelen', 'Corona-Maßnahmen')
    return re.sub(r'(\d[\d.]*) fans', r'\1 Zuschauer', s)


def slug(k):
    s = (S[k]['name'] + '-' + CLUB[k]).lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


allHome = mean(list(RM.values()))
score = {}
for k in S:
    sf = [RM[mid(m)] for m in M if m[6] == k and not friendly(m) and mid(m) in RM]
    parts = [p for p in (RS.get(k, 0), shrink(sf, allHome)) if p]
    score[k] = dict(st=RS.get(k, 0), avg=mean(sf), n=len(sf), total=sum(parts) / len(parts) if parts else 0)
order = sorted([k for k in S if score[k]['total']], key=lambda k: -score[k]['total'])
pos = {k: i + 1 for i, k in enumerate(order)}

CSS = """*{box-sizing:border-box}body{margin:0;background:#0D1117;color:#E9ECF1;font-family:'Archivo',system-ui,sans-serif;line-height:1.55}
a{color:#F5C542}.wrap{max-width:720px;margin:0 auto;padding:0 20px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:20px 0}
.brand{font-family:'Archivo Black',sans-serif;color:#fff;text-decoration:none;font-size:15px;letter-spacing:.5px}
.cta{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:#F5C542;color:#0D1117;font-weight:700;text-decoration:none;white-space:nowrap}
.k{margin:24px 0 6px;color:#FF6B61;font-weight:700;font-size:13px;letter-spacing:1.5px;text-transform:uppercase}
h1{font-family:'Archivo Black',sans-serif;font-weight:400;font-size:clamp(30px,8vw,46px);line-height:1.05;margin:0 0 10px}
h2{font-family:'Archivo Black',sans-serif;font-weight:400;font-size:22px;margin:36px 0 12px}
.meta{color:#9AA4B2;margin:0 0 22px}
.score{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.box{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:14px}
.box b{display:block;font-family:'Archivo Black',sans-serif;font-weight:400;font-size:26px;color:#F5C542}
.box span{font-size:13px;color:#9AA4B2}
.m{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:14px 16px;margin:0 0 10px}
.m .d{font-size:13px;color:#9AA4B2}.m .t{font-weight:700;font-size:17px;margin:2px 0}
.m .s{font-size:14px;color:#C9D1D9}.m a{font-size:14px;margin-right:12px}
.lead{font-size:17px;color:#C9D1D9}
.others{display:flex;flex-wrap:wrap;gap:8px}.others a{background:#161B22;border:1px solid #262D38;border-radius:999px;padding:8px 14px;text-decoration:none;font-size:14px}
.arr{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:6px 16px}.arr div{display:flex;gap:12px;padding:12px 0;border-bottom:1px solid #262D38}.arr div:last-child{border:0}.arr .i{font-size:20px;line-height:1.4}.arr b{display:block;font-size:13px;color:#9AA4B2;font-weight:700;letter-spacing:.5px;text-transform:uppercase}.arr p{margin:2px 0 0}.small{font-size:13px;color:#9AA4B2}.warn{margin:12px 0 0;padding:12px 14px;border-radius:14px;background:rgba(245,197,66,.10);border:1px solid rgba(245,197,66,.35);font-size:14px;color:#E9ECF1}.warn a{font-weight:700;white-space:nowrap}
.vote{background:linear-gradient(135deg,#2A1518,#161B22);border:1px solid #FF6B61;border-radius:18px;padding:18px;margin:32px 0}
.vote p{margin:0 0 12px}
footer{margin:48px 0 0;padding:24px 0 40px;border-top:1px solid #262D38;color:#9AA4B2;font-size:14px}
@media (max-width:420px){.score{grid-template-columns:1fr 1fr}.score .box:first-child{grid-column:1/-1}}"""

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Archivo:wght@400;500;700&display=swap" rel="stylesheet">'


def stars(x):
    return f'{de1(x)}★' if x else '–'


def page(k):
    st, c, sc = S[k], CLUB[k], score[k]
    city = CITY.get(st['city'], st['city'])
    cap = st['capacity'].replace(' plaatsen', ' Plätze')
    ms = [m for m in M if m[6] == k]
    ms_sorted = sorted(ms, key=lambda m: m[0][6:] + m[0][3:5] + m[0][:2])
    first, last = ms_sorted[0][0], ms_sorted[-1][0]
    n = len(ms)
    p = pos.get(k)
    aw = [RA[mid(m)] for m in ms if mid(m) in RA]
    url = f'{BASE}/stadion/{slug(k)}/'
    title = f"{st['name']} ({c}) – Anreise, Stimmung & Bewertung"
    desc = (f"Meine persönliche Bewertung von {st['name']} in {city}: Platz {p} von {len(order)} in meinem Stadion-Ranking "
            f"({de2(sc['total'])}/5) nach {n} {'Spiel' if n == 1 else 'Spielen'}. Stimmung, Anreise mit Bus & Bahn, Parken & Essen.")
    note = st.get('note', {}).get('de')
    visits = (f"Ich war bisher <b>{'einmal' if n == 1 else str(n) + '-mal'}</b> im {e(st['name'])} – " + ('am' if n == 1 else 'zum ersten Mal am') + f" {first.replace('/', '.')}" + (f", zuletzt am {last.replace('/', '.')}" if n > 1 else '') + '.')
    lead = (f"{e(st['name'])} ist das Stadion von {e(c)} in {e(city)} ({e(cap)}). {visits} "
            f"In meinem persönlichen Ranking aller {len(order)} deutschen Stadien, die ich besucht habe, liegt es auf <b>Platz {p}</b>.")
    if note:
        lead += f" Hinweis: {e(note)}."
    ar = ANREISE.get(k)
    anreise = ''
    if ar:
        items = [('📍', 'Lage', ar['lage']), ('🚆', 'Mit Bus & Bahn', ar['oepnv']), ('🎟️', 'Ticket = Fahrkarte?', ar['ticket'])] + ([('🚗', 'Mit dem Auto', ar['auto'])] if ar['auto'] else [])
        anreise = f'<h2>Anreise zum {e(st["name"])}</h2><div class="arr">' + ''.join(f'<div><span class="i">{i}</span><span><b>{h}</b><p>{e(x)}</p></span></div>' for i, h, x in items) + f'</div><div class="warn">⚠️ <b>Vor dem Besuch bitte immer selbst prüfen.</b> Linien, Shuttles und Ticketregeln ändern sich regelmäßig (Stand {TODAY.strftime("%m/%Y")}, ohne Gewähr). Maßgeblich sind die aktuellen Infos des Vereins und der Aufdruck auf deinem Ticket.' + (f' <a href="{LINKS[k]}" rel="noopener">Offizielle Anreise-Infos →</a>' if k in LINKS else '') + '</div>'
    rows = []
    for m in sorted(ms, key=lambda m: m[0][6:] + m[0][3:5] + m[0][:2], reverse=True):
        tt = m[10] if len(m) > 10 and m[10] else []
        tt = [tt] if isinstance(tt, str) else tt
        sc_l = ' · '.join(x for x in (m[8], m[9]) if x)
        rows.append(f"""<div class="m"><div class="d">{DAYS.get(m[1], m[1])}, {m[0].replace('/', '.')} · {m[2]} Uhr · {e(crowd(m[7]))}</div>
<div class="t">{e(m[3])} {e(m[4])} {e(m[5])}</div>
<div class="s">Heimfans {stars(RM.get(mid(m), 0))} · Gästefans {stars(RA.get(mid(m), 0))}{(' · Tore: ' + e(sc_l)) if sc_l else ''}</div>
{''.join(f'<a href="{e(u)}" rel="noopener">▶ TikTok-Video {i + 1 if len(tt) > 1 else ""}</a>'.replace(' </a>', '</a>') for i, u in enumerate(tt))}</div>""")
    others = ''.join(f'<a href="/stadion/{slug(o)}/">{pos[o]}. {e(S[o]["name"])}</a>' for o in order if o != k)
    ld = json.dumps({"@context": "https://schema.org", "@type": "StadiumOrArena", "name": st['name'],
                     "address": {"@type": "PostalAddress", "addressLocality": city, "addressCountry": "DE"},
                     "url": url}, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta name="theme-color" content="#0D1117">
<link rel="icon" type="image/png" href="/icon-192.png">
{FONTS}
<style>{CSS}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div class="wrap">
<div class="top"><a class="brand" href="/">DUITSEVOETBALBELEVING</a><a class="cta" href="https://www.tiktok.com/@duitsevoetbalbeleving">TikTok</a></div>
<p class="k">{e(c)} · {e(city)}</p>
<h1>{e(st['name'])}</h1>
<p class="meta">Platz {p} von {len(order)} in meinem Stadion-Ranking · Stand {TODAY.strftime('%d.%m.%Y')}</p>
<div class="score">
<div class="box"><b>{de2(sc['total'])}</b><span>Gesamt (von 5)</span></div>
<div class="box"><b>{de1(sc['st']) if sc['st'] else '–'}</b><span>Stadion ★</span></div>
<div class="box"><b>{de1(sc['avg']) if sc['avg'] else '–'}</b><span>Heimfans ★ (Ø)</span></div>
</div>
<p class="lead">{lead}</p>
<p class="lead">Beim Stadion zählen für mich Sicht, Komfort, Essen &amp; Trinken und das Parken (falls ich mit dem Auto da bin). Bei den Fans bewerte ich die Stimmung bei jedem Spiel – getrennt für Heim- und Gästefans{(', die Gästefans kamen bei mir im Schnitt auf ' + stars(mean(aw))) if aw else ''}. Alles ist meine persönliche Erfahrung und eine Momentaufnahme.</p>
{anreise}
<h2>Meine {'Spiele' if n > 1 else 'Spiel'} im {e(st['name'])}</h2>
{''.join(rows)}
<div class="vote"><p><b>Bist du Fan von {e(c)}?</b> Stimm in der Fan-Tabelle für deinen Verein ab – anonym, eine Stimme pro Gerät.</p><a class="cta" href="/#fans">Jetzt abstimmen</a></div>
<h2>Weitere Stadien in meinem Ranking</h2>
<div class="others">{others}</div>
<p style="margin-top:24px"><a href="/">← Komplettes Ranking &amp; alle Spiele</a></p>
<footer>© {TODAY.year} Duitse Voetbalbeleving · <a href="https://www.tiktok.com/@duitsevoetbalbeleving">@duitsevoetbalbeleving</a></footer>
</div>
</body>
</html>
"""


os.makedirs(os.path.join(REPO, 'stadion'), exist_ok=True)
urls = [BASE + '/']
for k in S:
    if k not in pos:
        continue
    dd = os.path.join(REPO, 'stadion', slug(k))
    os.makedirs(dd, exist_ok=True)
    open(os.path.join(dd, 'index.html'), 'w').write(page(k))
    urls.append(f'{BASE}/stadion/{slug(k)}/')
open(os.path.join(REPO, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(REPO, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
# lijst voor de hoofdsite (footer-links + link per stadion)
json.dump({k: {'slug': slug(k), 'pos': pos[k]} for k in order}, open('/tmp/slugs.json', 'w'), ensure_ascii=False)
print(len(urls) - 1, 'pagina\'s')
