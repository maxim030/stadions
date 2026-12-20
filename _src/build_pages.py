"""Genereert per stadion een pagina in DE (/stadion/), NL (/nl/stadion/) en EN (/en/stadion/),
plus sitemap.xml (met hreflang) en robots.txt.
Gebruik: python3 build_pages.py <repo-map>
Leest /tmp/sm.json (S en M uit _data.js) en _ratings.json (momentopname Supabase).
"""
import json, math, sys, os, re, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _anreise import A as A_DE, LINKS
from _anreise_i18n import NL as A_NL, EN as A_EN
from _eigen import E as EIGEN

REPO = sys.argv[1]
BASE = 'https://duitsevoetbalbeleving.be'
d = json.load(open('/tmp/sm.json'))
S, M, KM = d['S'], d['M'], d.get('KM', {})
MNOTE = d.get('MNOTE', {})
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_ratings.json')))
RS = {r['stadium']: float(r['stars']) for r in R['s']}
RM = {r['match_id']: float(r['stars']) for r in R['m']}
RA = {r['match_id']: float(r['stars']) for r in R['a']}
TODAY = datetime.date.today()
LANGS = ['de', 'nl', 'en']
PREFIX = {'de': '', 'nl': '/nl', 'en': '/en'}
HOME = {'de': '/?lang=de', 'nl': '/nl/', 'en': '/en/'}
SHARE_JS = "<script>(()=>{try{const a=document.querySelector('.back[data-ov]');const r=document.referrer?new URL(document.referrer):null;if(a&&r&&r.origin===location.origin&&r.pathname===a.dataset.ov){a.href=a.dataset.ov;a.textContent=a.dataset.ovt}}catch(e){}})();(()=>{const b=document.getElementById('shareBtn');if(!b)return;b.addEventListener('click',async()=>{const u=location.href.split('#')[0],t=document.title;try{if(window.goatcounter&&goatcounter.count)goatcounter.count({path:'klik-deel-gids',title:'deel-gids',event:true})}catch(e){}if(navigator.share){try{await navigator.share({title:t,url:u})}catch(e){}return}try{await navigator.clipboard.writeText(u);const s=b.querySelector('span'),o=s.textContent;s.textContent=b.dataset.done;setTimeout(()=>s.textContent=o,2000)}catch(e){location.href='https://wa.me/?text='+encodeURIComponent(t+' '+u)}})})();</script>"
GC_JS = "<script>(()=>{try{if(localStorage.getItem('stadionsPin'))return}catch(e){}if(location.protocol==='file:')return;const s=document.createElement('script');s.async=true;s.src='https://gc.zgo.at/count.js';s.dataset.goatcounter='https://duitsevoetbalbeleving.goatcounter.com/count';document.body.appendChild(s);document.addEventListener('click',e=>{const a=e.target.closest('a');if(!a||!window.goatcounter||!window.goatcounter.count)return;const h=a.getAttribute('href')||'';const n=/tiktok\\.com/.test(h)?'tiktok-video':/^https?:/.test(h)?'externe-link':null;if(n)window.goatcounter.count({path:'klik-'+n,title:n,event:true})})})();</script>"

CLUB = {
    'sip': 'Borussia Dortmund', 'msa': 'Fortuna Düsseldorf', 'vel': 'FC Schalke 04', 'msv': 'MSV Duisburg',
    'bpk': 'Borussia Mönchengladbach', 'rhe': '1. FC Köln', 'boc': 'VfL Bochum', 'mew': '1. FSV Mainz 05',
    'lps': '1. FC Saarbrücken', 'fws': '1. FC Kaiserslautern', 'ksc': 'Karlsruher SC', 'tsg': 'TSG Hoffenheim',
    'tiv': 'Alemannia Aachen'}
GEN = {'sip': 'm', 'msa': 'f', 'vel': 'f', 'msv': 'f', 'bpk': 'm', 'rhe': 'n', 'boc': 'n', 'mew': 'f', 'lps': 'n', 'fws': 'n', 'ksc': 'm', 'tsg': 'f', 'tiv': 'm'}
ART = {'m': ('Der', 'im', 'zum'), 'f': ('Die', 'in der', 'zur'), 'n': ('Das', 'im', 'zum')}
CITY = {'de': {'Keulen': 'Köln', 'Aken': 'Aachen'}, 'nl': {}, 'en': {'Keulen': 'Cologne', 'Aken': 'Aachen'}}
MONTHS = {
    'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
    'nl': ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']}
WDAYS = {'de': ['Mo.', 'Di.', 'Mi.', 'Do.', 'Fr.', 'Sa.', 'So.'], 'nl': ['ma', 'di', 'wo', 'do', 'vr', 'za', 'zo'],
         'en': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']}

e = lambda s: html.escape(str(s), quote=True)
mean = lambda l: sum(l) / len(l) if l else 0
shrink = lambda l, m: (sum(l) + m) / (len(l) + 1) if l else 0
mid = lambda m: m[0] + '|' + m[6]
friendly = lambda m: 'oefenmatch' in m[7].lower()
soft = lambda s: re.sub(r'([a-zäöü])(stadion)', r'\1&shy;\2', re.sub(r'([a-zäöü])([A-Z])', r'\1<wbr>\2', e(s)))
pdate = lambda s: datetime.date(int(s[6:]), int(s[3:5]), int(s[:2]))


def num(x, dec, lang):
    s = f'{x:.{dec}f}'
    return s if lang == 'en' else s.replace('.', ',')


def longdate(dt, lang):
    m = MONTHS[lang][dt.month - 1]
    return f'{dt.day}. {m} {dt.year}' if lang == 'de' else f'{dt.day} {m} {dt.year}'


def crowd(s, lang):
    if lang == 'de':
        s = s.replace('Uitverkocht', 'Ausverkauft').replace('oefenmatch', 'Testspiel').replace('coronamaatregelen', 'Corona-Maßnahmen')
        return re.sub(r'(\d[\d.]*) fans', r'\1 Zuschauer', s)
    if lang == 'en':
        s = s.replace('Uitverkocht', 'Sold out').replace('oefenmatch', 'friendly').replace('coronamaatregelen', 'COVID restrictions')
        s = re.sub(r'(\d+)\.(\d{3})', r'\1,\2', s)
        return re.sub(r'(\d[\d,]*) fans', r'\1 spectators', s)
    return re.sub(r'(\d[\d.]*) fans', r'\1 toeschouwers', s)


def cap(s, lang):
    n = s.replace(' plaatsen', '')
    return {'de': f'{n} Plätze', 'nl': f'{n} plaatsen', 'en': n.replace('.', ',') + ' seats'}[lang]


def slug(k):
    s = (S[k]['name'] + '-' + CLUB[k]).lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


url = lambda k, lang: f'{BASE}{PREFIX[lang]}/stadion/{slug(k)}/'
path = lambda k, lang: f'{PREFIX[lang]}/stadion/{slug(k)}/'

allHome = mean(list(RM.values()))
score = {}
for k in S:
    sf = [RM[mid(m)] for m in M if m[6] == k and not friendly(m) and mid(m) in RM]
    parts = [p for p in (RS.get(k, 0), shrink(sf, allHome)) if p]
    score[k] = dict(st=RS.get(k, 0), avg=mean(sf), n=len(sf), total=sum(parts) / len(parts) if parts else 0)
order = sorted([k for k in S if score[k]['total']], key=lambda k: -score[k]['total'])
pos = {k: i + 1 for i, k in enumerate(order)}
N = len(order)

T = {
 'de': dict(
    title=lambda nm, c: f'{nm} ({c}) – Erfahrungen, Bewertung & Anreise',
    desc=lambda nm, city, p, sc, n: f'Meine persönliche Bewertung von {nm} in {city}: Platz {p} von {N} in meinem Stadion-Ranking ({sc}/5) nach {n} {"Spiel" if n == 1 else "Spielen"}. Stimmung, Anreise mit Bus & Bahn, Parken und Essen.',
    meta=lambda p, dt: f'Platz {p} von {N} in meinem Stadion-Ranking',
    b1='Gesamt (von 5)', b2='Stadion ★', b3='Heimfans ★ (Ø)', b4='Gästefans ★ (Ø)', howH='Wie bewerte ich?',
    lead=lambda nm, c, city, cp, n, first, last, p: (
        f'{A[0]} {nm} bietet Platz für {cp} Zuschauer. '
        + (f'Ich war bisher <b>einmal</b> dort.' if n == 1 else f'Ich war bisher <b>{n}-mal</b> dort.')),
    note=lambda t: f' Hinweis: {t}.',
    how=lambda aw: ('Beim Stadion achte ich auf Sicht, Komfort, Essen & Trinken und das Parken (wenn ich mit dem Auto komme). '
        'Bei den Fans bewerte ich die Stimmung bei jedem Spiel, getrennt für Heim- und Gästefans'
        + '. Alles ist meine persönliche Erfahrung und eine Momentaufnahme.'),
    arrH=lambda nm: f'Anreise {A[2]} {nm}', lab=['Lage', 'Mit Bus & Bahn', 'Gilt das Ticket als Fahrkarte?', 'Mit dem Auto'],
    warn=lambda dt: f'<b>Vor dem Besuch bitte immer selbst prüfen.</b> Linien, Shuttles und Ticketregeln ändern sich regelmäßig (Stand: {dt}, ohne Gewähr). Maßgeblich sind die aktuellen Infos des Vereins und der Aufdruck auf deinem Ticket.',
    warnLink='Offizielle Anreise-Infos →',
    games=lambda nm, n: f'Meine {"Spiele" if n > 1 else "Spiel"} {A[1]} {nm}', clock='Uhr',
    home='Heimfans', away='Gästefans', goals='Tore', tt='TikTok-Video',
    vote=lambda c: f'<b>Fan von {c}?</b> Stimm in der Fan-Tabelle für deinen Verein ab – anonym, eine Stimme pro Gerät.',
    share='Diesen Stadionführer teilen', copied='Link kopiert ✓', voteBtn='Jetzt abstimmen', others='Weitere Stadien in meinem Ranking', back='← Komplettes Ranking & alle Spiele',
    km=lambda n: f'{n} km hin und zurück ab Antwerpen.',
    open='Anzeigen', showAll=lambda n: f'Alle {n} Spiele anzeigen', back2='Zurück',
    tipH='Tipp', own='Mein Eindruck', ownBy='Maxim, @duitsevoetbalbeleving',
    langName='Deutsch'),
 'nl': dict(
    title=lambda nm, c: f'{nm} ({c}) – bereikbaarheid, sfeer en beoordeling',
    desc=lambda nm, city, p, sc, n: f'Mijn persoonlijke beoordeling van {nm} in {city}: plaats {p} van {N} in mijn stadionranking ({sc}/5) na {n} {"wedstrijd" if n == 1 else "wedstrijden"}. Sfeer, bereikbaarheid met het openbaar vervoer, parkeren en eten.',
    meta=lambda p, dt: f'Plaats {p} van {N} in mijn stadionranking',
    b1='Totaal (op 5)', b2='Stadion ★', b3='Thuisfans ★ (gem.)', b4='Uitfans ★ (gem.)', howH='Hoe beoordeel ik?',
    lead=lambda nm, c, city, cp, n, first, last, p: (
        f'{nm} biedt plaats aan {cp} toeschouwers. '
        + (f'Ik was er tot nu toe <b>één keer</b>.' if n == 1 else f'Ik was er tot nu toe <b>{n} keer</b>.')),
    note=lambda t: f' Let op: {t[0].lower() + t[1:]}.',
    how=lambda aw: ('Bij het stadion let ik op het zicht, het comfort, eten en drinken en het parkeren (als ik met de auto kom). '
        'Bij de fans beoordeel ik de sfeer bij elke wedstrijd, apart voor thuis- en uitfans'
        + '. Alles is mijn persoonlijke ervaring en een momentopname.'),
    arrH=lambda nm: f'Zo kom je naar {nm}', lab=['Ligging', 'Met bus en trein', 'Geldt je ticket als vervoersbewijs?', 'Met de auto'],
    warn=lambda dt: f'<b>Kijk dit voor je bezoek altijd zelf na.</b> Lijnen, shuttles en ticketregels veranderen regelmatig (stand: {dt}, zonder garantie). Wat de club meldt en wat op je ticket staat, is altijd doorslaggevend.',
    warnLink='Officiële info over de bereikbaarheid →',
    games=lambda nm, n: f'Mijn {"wedstrijden" if n > 1 else "wedstrijd"} in {nm}', clock='',
    home='Thuisfans', away='Uitfans', goals='Doelpunten', tt='TikTok-video',
    vote=lambda c: f'<b>Supporter van {c}?</b> Stem in het fanklassement voor je club – anoniem, één stem per toestel.',
    share='Deel deze gids', copied='Link gekopieerd ✓', voteBtn='Stem nu', others='Andere stadions in mijn ranking', back='← Volledige ranking en alle wedstrijden',
    km=lambda n: f'{n} km heen en terug vanaf Antwerpen.',
    open='Toon', showAll=lambda n: f'Toon alle {n} wedstrijden', back2='Terug',
    tipH='Tip', own='Mijn ervaring', ownBy='Maxim, @duitsevoetbalbeleving',
    langName='Nederlands'),
 'en': dict(
    title=lambda nm, c: f'{nm} ({c}) – getting there, atmosphere & rating',
    desc=lambda nm, city, p, sc, n: f'My personal review of {nm} in {city}: #{p} of {N} in my stadium ranking ({sc}/5) after {n} {"match" if n == 1 else "matches"}. Atmosphere, public transport, parking and food.',
    meta=lambda p, dt: f'#{p} of {N} in my stadium ranking',
    b1='Overall (out of 5)', b2='Stadium ★', b3='Home fans ★ (avg)', b4='Away fans ★ (avg)', howH='How do I rate?',
    lead=lambda nm, c, city, cp, n, first, last, p: (
        f'{nm} holds {cp} spectators. '
        + (f'I’ve been there <b>once</b> so far.' if n == 1 else f'I’ve been there <b>{n} times</b> so far.')),
    note=lambda t: f' Note: {t[0].lower() + t[1:]}.',
    how=lambda aw: ('For the stadium I look at the view, comfort, food and drinks, and parking (when I go by car). '
        'For the fans I rate the atmosphere at every match, separately for home and away supporters'
        + '. It’s all my personal experience and a snapshot in time.'),
    arrH=lambda nm: f'Getting to {nm}', lab=['Location', 'By public transport', 'Does your ticket include transport?', 'By car'],
    warn=lambda dt: f'<b>Always double-check before you go.</b> Lines, shuttles and ticket rules change regularly (as of {dt}, no guarantee). The club’s latest information and what’s printed on your ticket always take precedence.',
    warnLink='Official travel info →',
    games=lambda nm, n: f'My {"matches" if n > 1 else "match"} at {nm}', clock='',
    home='Home fans', away='Away fans', goals='Goals', tt='TikTok video',
    vote=lambda c: f'<b>Do you support {c}?</b> Vote for your club in the fan table – anonymous, one vote per device.',
    share='Share this guide', copied='Link copied ✓', voteBtn='Vote now', others='Other stadiums in my ranking', back='← Full ranking & all matches',
    km=lambda n: f'{n} km round trip from Antwerp.',
    open='Show', showAll=lambda n: f'Show all {n} matches', back2='Back',
    tipH='Tip', own='My experience', ownBy='Maxim, @duitsevoetbalbeleving',
    langName='English'),
}
ARR = {'de': A_DE, 'nl': A_NL, 'en': A_EN}

CSS = """*{box-sizing:border-box}body{margin:0;background:#161D27;color:#E9ECF1;font-family:'Archivo',system-ui,sans-serif;line-height:1.6;-webkit-text-size-adjust:100%}
a{color:#EBC55F}.wrap{max-width:680px;margin:0 auto;padding:0 20px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:20px 0 6px}
.brand{font-family:'Archivo Black',sans-serif;color:#fff;text-decoration:none;font-size:14px;letter-spacing:.5px}
.langs{display:flex;gap:4px;background:#161B22;border:1px solid #262D38;border-radius:999px;padding:3px}
.langs a{min-width:40px;text-align:center;padding:6px 10px;border-radius:999px;text-decoration:none;color:#9AA4B2;font-weight:700;font-size:13px}
.langs a[aria-current]{background:#262D38;color:#EBC55F}
.k{margin:26px 0 6px;color:#FF6B61;font-weight:700;font-size:13px;letter-spacing:1.5px;text-transform:uppercase}
h1{overflow-wrap:break-word;hyphens:manual;-webkit-hyphens:manual;font-family:'Archivo Black',sans-serif;font-weight:400;font-size:clamp(32px,8.5vw,48px);line-height:1.05;margin:0 0 10px}
h2{font-family:'Archivo Black',sans-serif;font-weight:400;font-size:22px;line-height:1.2;margin:40px 0 14px}
.meta{color:#9AA4B2;margin:0 0 22px;font-size:15px}
.score{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:24px}
.box{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:14px}
.box b{display:block;font-family:'Archivo Black',sans-serif;font-weight:400;font-size:28px;color:#EBC55F;line-height:1.2}
.box span{font-size:13px;color:#9AA4B2}
.lead{font-size:17px;color:#D5DBE3;margin:0 0 16px}
.m{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:14px 16px;margin:0 0 10px}
.m .d{font-size:13px;color:#9AA4B2}.m .t{font-weight:700;font-size:17px;margin:4px 0}
.m .s{font-size:14px;color:#C9D1D9}.m .v{margin-top:8px;display:flex;flex-wrap:wrap;gap:6px 14px}.m .v a{font-size:14px;font-weight:700;text-decoration:none}
.arr{background:#161B22;border:1px solid #262D38;border-radius:16px;padding:4px 16px}
.arr div{display:flex;gap:12px;padding:14px 0;border-bottom:1px solid #262D38}.arr div:last-child{border:0}
.arr .i{font-size:20px;line-height:1.4}.arr b{display:block;font-size:12px;color:#9AA4B2;font-weight:700;letter-spacing:.6px;text-transform:uppercase}
.arr p{margin:3px 0 0;font-size:16px}
.warn{margin:12px 0 0;padding:13px 15px;border-radius:14px;background:rgba(235,197,95,.10);border:1px solid rgba(235,197,95,.35);font-size:14px;line-height:1.55}
.warn a{font-weight:700}
.others{display:flex;flex-wrap:wrap;gap:8px}.others a{background:#161B22;border:1px solid #262D38;border-radius:999px;padding:8px 14px;text-decoration:none;font-size:14px}
.own{margin:0 0 24px;padding:18px 20px;border-left:4px solid #FF6B61;border-radius:6px 16px 16px 6px;background:#161B22}.own p{margin:0 0 10px;font-size:17px;line-height:1.65;color:#E9ECF1}.own .tip{margin:14px 0 12px;padding:14px 16px;border-radius:12px;background:rgba(235,197,95,.10);border:1px solid rgba(235,197,95,.35)}.own .tip b{display:block;color:#EBC55F;font-size:14px;letter-spacing:.4px;text-transform:uppercase;margin-bottom:4px}.own .tip p{margin:0;font-size:16px}
.own cite{font-style:normal;font-size:13px;color:#9AA4B2;font-weight:700}
.how{margin:-10px 0 22px;color:#9AA4B2;font-size:14px}.how summary{cursor:pointer;font-weight:700;color:#C9D1D9;list-style:none}.how summary::-webkit-details-marker{display:none}.how summary::before{content:'▸ '}.how[open] summary::before{content:'▾ '}.how p{margin:8px 0 0;line-height:1.6}
.back{display:inline-flex;align-items:center;min-height:42px;padding:0 16px;border-radius:999px;background:#161B22;border:1px solid #262D38;color:#E9ECF1;font-weight:700;font-size:15px;text-decoration:none}
.sec{margin:34px 0 0}.sec summary{display:flex;align-items:center;justify-content:space-between;gap:12px;cursor:pointer;list-style:none;padding:14px 16px;border-radius:16px;background:#161B22;border:1px solid #262D38}
.sec summary::-webkit-details-marker{display:none}.sec summary h2{margin:0;font-size:19px}.sec .tap{flex:none;font-size:13px;font-weight:700;color:#EBC55F}.sec .tap::after{content:' ▾'}.sec[open] .tap{visibility:hidden}.sec[open] summary{margin-bottom:12px}
.m .mn{margin-top:8px;padding:8px 10px;border-radius:10px;background:rgba(235,197,95,.10);color:#EBC55F;font-size:14px}
.more summary{cursor:pointer;list-style:none;text-align:center;padding:12px;border-radius:14px;border:1px dashed #39424F;color:#EBC55F;font-weight:700;font-size:15px;margin:4px 0 10px}.more summary::-webkit-details-marker{display:none}.more[open] summary{display:none}
.vote{background:linear-gradient(135deg,#2A1518,#161B22);border:1px solid #FF6B61;border-radius:18px;padding:18px;margin:36px 0}
.vote p{margin:0 0 14px}
.cta{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:999px;background:#EBC55F;color:#161D27;font-weight:700;text-decoration:none}
footer{margin:48px 0 0;padding:24px 0 40px;border-top:1px solid #262D38;color:#9AA4B2;font-size:14px}
@media (max-width:560px){.score{grid-template-columns:1fr 1fr}}@media (max-width:420px){.brand{font-size:12px}}"""

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Archivo:wght@400;500;700&display=swap" rel="stylesheet">'



LIVE_JS = """(()=>{const D=__D__;const SB='https://orciotkstclbqgahyozi.supabase.co',K='sb_publishable_-wxXyzm5BNlb_sMhQUDvtw_Uju_UBnX';
const h={apikey:K,Authorization:'Bearer '+K};const f=(n,d)=>{const s=n.toFixed(d);return D.lang==='en'?s:s.replace('.',',')};
const mean=l=>l.length?l.reduce((a,b)=>a+b,0)/l.length:0;const shrink=(l,m)=>l.length?(l.reduce((a,b)=>a+b,0)+m)/(l.length+1):0;
const set=(id,v)=>{const e=document.getElementById(id);if(e)e.textContent=v};const star=x=>x?f(x,1)+'\\u2605':'\\u2013';
Promise.all(['stadium_ratings','match_ratings','away_ratings'].map(t=>fetch(SB+'/rest/v1/'+t+'?select=*',{headers:h}).then(r=>r.ok?r.json():Promise.reject()))).then(([a,b,c])=>{
if(!a.length)return;const RS={},RM={},RA={};a.forEach(r=>RS[r.stadium]=+r.stars);b.forEach(r=>RM[r.match_id]=+r.stars);c.forEach(r=>RA[r.match_id]=+r.stars);
const all=mean(Object.values(RM)),sc={};Object.keys(D.names).forEach(k=>{const sf=D.mids.filter(m=>m[1]===k&&!m[2]).map(m=>RM[m[0]]).filter(Boolean);const st=RS[k]||0;const p=[st,shrink(sf,all)].filter(Boolean);sc[k]={st,avg:mean(sf),total:p.length?p.reduce((x,y)=>x+y,0)/p.length:0}});
const order=Object.keys(sc).filter(k=>sc[k].total).sort((x,y)=>sc[y].total-sc[x].total);const me=sc[D.k];if(!me||!me.total)return;
set('vTot',f(me.total,2));set('vSt',me.st?f(me.st,1):'\\u2013');set('vAvg',me.avg?f(me.avg,1):'\\u2013');
document.querySelectorAll('.vPos').forEach(e=>e.textContent=order.indexOf(D.k)+1);
document.querySelectorAll('[data-h]').forEach(e=>e.textContent=star(RM[e.dataset.h]));document.querySelectorAll('[data-a]').forEach(e=>e.textContent=star(RA[e.dataset.a]));
const aw=D.mids.filter(m=>m[1]===D.k).map(m=>RA[m[0]]).filter(Boolean);if(aw.length)set('vAw',f(mean(aw),1));
const o=document.getElementById('others');if(o){o.textContent='';order.filter(k=>k!==D.k).forEach(k=>{const x=document.createElement('a');x.href=D.paths[k];x.textContent=(order.indexOf(k)+1)+'. '+D.names[k];o.appendChild(x)})}
}).catch(()=>{})})();"""


def live(k, lang):
    D = {'k': k, 'lang': lang, 'mids': [[mid(m), m[6], friendly(m)] for m in M],
         'names': {o: S[o]['name'] for o in S}, 'paths': {o: path(o, lang) for o in S}}
    return LIVE_JS.replace('__D__', json.dumps(D, ensure_ascii=False).replace('</', '<\\/'))

A = ART['n']


def page(k, lang):
    global A
    A = ART[GEN[k]]
    L = T[lang]
    st, c, sc = S[k], CLUB[k], score[k]
    nm = st['name']
    city = CITY[lang].get(st['city'], st['city'])
    ms = sorted([m for m in M if m[6] == k], key=lambda m: pdate(m[0]))
    n = len(ms)
    p = pos[k]
    P = f'<span class="vPos">{p}</span>'
    aw = [RA[mid(m)] for m in ms if mid(m) in RA]
    star = lambda x: f'{num(x, 1, lang)}★' if x else '–'
    today = longdate(TODAY, lang)
    mmyy = f'{MONTHS[lang][TODAY.month - 1]} {TODAY.year}'
    capn = st['capacity'].replace(' plaatsen', '')
    capn = capn.replace('.', ',') if lang == 'en' else capn
    lead = L['lead'](e(nm), e(c), e(city), e(capn), n,
                     longdate(pdate(ms[0][0]), lang), longdate(pdate(ms[-1][0]), lang), P)
    if st.get('note'):
        lead += {'nl': ' Tijdens mijn bezoek was het stadion in verbouwing.', 'de': ' Während meines Besuchs wurde das Stadion umgebaut.', 'en': ' The stadium was being renovated during my visit.'}[lang]
    ot = EIGEN.get(k, {}).get(lang)
    tt_ = EIGEN.get(k, {}).get('tip', {}).get(lang)
    tipbox = f'<div class="tip"><b>💡 {L["tipH"]}</b><p>{e(tt_)}</p></div>' if tt_ else ''
    own = f'<h2>{L["own"]}</h2><blockquote class="own">{"".join("<p>" + e(x) + "</p>" for x in ot.split(chr(10) * 2))}' + tipbox + f'<cite>– {L["ownBy"]}</cite></blockquote>' if ot else ''
    ar = ARR[lang].get(k)
    anreise = ''
    if ar:
        items = [('📍', L['lab'][0], ar['lage']), ('🚆', L['lab'][1], ar['oepnv']), ('🎟️', L['lab'][2], ar['ticket'])]
        kmline = L['km'](KM[k]) if k in KM else ''
        autotxt = ' '.join(x for x in (kmline, ar['auto']) if x)
        if autotxt:
            items.append(('🚗', L['lab'][3], autotxt))
        anreise = (f'<details class="sec"><summary><h2>{L["arrH"](soft(nm))}</h2><span class="tap">{L["open"]}</span></summary><div class="arr">'
                   + ''.join(f'<div><span class="i" aria-hidden="true">{i}</span><span><b>{h}</b><p>{e(x)}</p></span></div>' for i, h, x in items)
                   + f'</div><div class="warn">⚠️ {L["warn"](mmyy)}'
                   + (f' <a href="{LINKS[k]}" rel="noopener">{L["warnLink"]}</a>' if k in LINKS else '') + '</div></details>')
    rows = []
    for m in reversed(ms):
        dt = pdate(m[0])
        tt = m[10] if len(m) > 10 and m[10] else []
        tt = [tt] if isinstance(tt, str) else tt
        goals = ' · '.join(x for x in (m[8], m[9]) if x)
        when = f'{WDAYS[lang][dt.weekday()]} {longdate(dt, lang)} · {m[2]}' + (f' {L["clock"]}' if L['clock'] else '')
        vids = ''.join(f'<a href="{e(u)}" rel="noopener">▶ {L["tt"]}{" " + str(i + 1) if len(tt) > 1 else ""}</a>' for i, u in enumerate(tt))
        rows.append(f'<div class="m"><div class="d">{e(when)} · {e(crowd(m[7], lang))}</div>'
                    f'<div class="t">{e(m[3])} {e(m[4])} {e(m[5])}</div>'
                    f'<div class="s">{L["home"]} <span data-h="{e(mid(m))}">{star(RM.get(mid(m), 0))}</span> · {L["away"]} <span data-a="{e(mid(m))}">{star(RA.get(mid(m), 0))}</span>'
                    + (f' · {L["goals"]}: {e(goals)}' if goals else '') + '</div>'
                    + (f'<div class="mn">ℹ️ {e(MNOTE[mid(m)][lang])}</div>' if mid(m) in MNOTE else '')
                    + (f'<div class="v">{vids}</div>' if vids else '') + '</div>')
    others = ''.join(f'<a href="{path(o, lang)}">{pos[o]}. {e(S[o]["name"])}</a>' for o in order if o != k)
    langs = ''.join(f'<a href="{path(k, l)}" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else '') + f' title="{T[l]["langName"]}">{l.upper()}</a>' for l in LANGS)
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{url(k, l)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{url(k, "en")}">'
    title = L['title'](nm, c)
    desc = L['desc'](nm, city, p, num(sc['total'], 2, lang), n)
    ld = json.dumps({"@context": "https://schema.org", "@type": "StadiumOrArena", "name": nm,
                     "address": {"@type": "PostalAddress", "addressLocality": CITY['de'].get(st['city'], st['city']), "addressCountry": "DE"},
                     "url": url(k, lang)}, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(k, lang)}">
{alt}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(k, lang)}">
<meta property="og:image" content="{BASE}/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="article">
<meta name="theme-color" content="#161D27">
<link rel="icon" type="image/png" href="/icon-192.png">
{FONTS}
<style>{CSS}{TMAP_CSS}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div class="wrap">
<div class="top"><a class="back" href="{HOME[lang]}" data-ov="{PREFIX[lang]}/stadion/" data-ovt="← {OVT[lang]['all']}">← {L['back2']}</a><nav class="langs" aria-label="Language">{langs}</nav></div>
<p class="k">{e(c)} · {e(city)}</p>
<h1>{soft(nm)}</h1>
{travel_map(k, lang, CITY[lang].get(st["city"], st["city"]))}
<p class="meta">{L['meta'](P, today)}</p>
<div class="score">
<div class="box"><b id="vTot">{num(sc['total'], 2, lang)}</b><span>{L['b1']}</span></div>
<div class="box"><b id="vSt">{num(sc['st'], 1, lang) if sc['st'] else '–'}</b><span>{L['b2']}</span></div>
<div class="box"><b id="vAvg">{num(sc['avg'], 1, lang) if sc['avg'] else '–'}</b><span>{L['b3']}</span></div>
<div class="box"><b id="vAw">{num(mean(aw), 1, lang) if aw else '–'}</b><span>{L['b4']}</span></div>
</div>
<details class="how"><summary>{L['howH']}</summary><p>{L['how']('')}</p></details>
<p class="lead">{lead}</p>
{own}
{anreise}
<h2>{L['games'](soft(nm), n)}</h2>
{''.join(rows[:3])}{(f'<details class="more"><summary>{L["showAll"](n)}</summary>' + ''.join(rows[3:]) + '</details>') if n > 3 else ''}
<div class="vote"><p>{L['vote'](e(c))}</p><a class="cta" href="{HOME[lang]}#fans">{L['voteBtn']}</a></div>
<p class="shr"><button type="button" id="shareBtn" data-done="{L['copied']}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12v7a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7"/><path d="M16 6l-4-4-4 4"/><path d="M12 2v14"/></svg><span>{L['share']}</span></button></p>
<h2>{L['others']}</h2>
<div class="others" id="others">{others}</div>
<p style="margin-top:18px"><a class="cta" href="{PREFIX[lang]}/stadion/">📖 {OVT[lang]['all']}</a></p>
<p style="margin-top:24px"><a href="{HOME[lang]}#ranking">{L['back']}</a></p>
<footer>© {TODAY.year} Duitse Voetbalbeleving · <a href="https://www.tiktok.com/@duitsevoetbalbeleving">@duitsevoetbalbeleving</a></footer>
</div>
<script>{live(k, lang)}</script>
{SHARE_JS}{GC_JS}
</body>
</html>
"""


COL = {'sip': ('#FDE100', '#111111'), 'msa': ('#E30613', '#FFFFFF'), 'vel': ('#004D9D', '#FFFFFF'), 'msv': ('#00519E', '#FFFFFF'),
       'bpk': ('#111111', '#00A651'), 'rhe': ('#ED1C24', '#FFFFFF'), 'boc': ('#005CA9', '#FFFFFF'), 'mew': ('#C3141E', '#FFFFFF'),
       'lps': ('#005BA1', '#111111'), 'fws': ('#E2001A', '#FFFFFF'), 'ksc': ('#00428E', '#FFFFFF'), 'tsg': ('#1961B5', '#FFFFFF'),
       'tiv': ('#111111', '#FFD500')}
OVT = {
 'de': dict(all='Alle Stadionführer', h1='Stadionführer', title='Stadionführer: alle deutschen Stadien, die ich besucht habe',
            desc=f'{N} deutsche Fußballstadien mit meiner persönlichen Bewertung, Tipps, Anreise mit Bus & Bahn und allen Spielen, die ich dort gesehen habe.',
            intro=f'Alle {N} Stadien, die ich besucht habe, sortiert nach meinem Ranking. Tippe auf ein Stadion für meinen Eindruck, Tipps und die Anreise.',
            x=lambda n: f'{n}× dort gewesen', back='Zur Startseite'),
 'nl': dict(all='Alle stadiongidsen', h1='Stadiongids', title='Stadiongids: alle Duitse stadions die ik bezocht',
            desc=f'{N} Duitse voetbalstadions met mijn persoonlijke beoordeling, tips, bereikbaarheid met bus en trein en alle wedstrijden die ik er zag.',
            intro=f'Alle {N} stadions die ik bezocht, volgens mijn ranking. Tik op een stadion voor mijn ervaring, tips en hoe je er geraakt.',
            x=lambda n: f'{n}× geweest', back='Naar de startpagina'),
 'en': dict(all='All stadium guides', h1='Stadium guide', title='Stadium guide: every German stadium I have visited',
            desc=f'{N} German football stadiums with my personal rating, tips, how to get there by public transport and every match I saw there.',
            intro=f'All {N} stadiums I have visited, in order of my ranking. Tap a stadium for my experience, tips and how to get there.',
            x=lambda n: f'{n}× visited', back='Back to home'),
}
OV_CSS = """.intro{font-size:17px;color:#D5DBE3;margin:0 0 22px}
.grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px}
.g{display:flex;flex-direction:column;overflow:hidden;padding:14px;border-radius:18px;background:#1F2733;border:1px solid #2A3340;text-decoration:none;color:#E9ECF1;transition:transform .15s}
.g:active{transform:scale(.97)}.g:hover{border-color:#4A5668}
.gt{display:flex;align-items:center;justify-content:space-between;gap:8px}
.rk{flex:none;width:30px;height:30px;border-radius:50%;background:#EBC55F;color:#161D27;font-family:'Archivo Black',sans-serif;font-size:14px;display:flex;align-items:center;justify-content:center}
.gs{font-size:14px;color:#EBC55F;white-space:nowrap}.gs b{font-family:'Archivo Black',sans-serif;font-weight:400;font-size:18px}
.fl{display:block;height:5px;margin:12px 0;border-radius:3px;background:linear-gradient(90deg,#111 0 33.3%,#DD0000 33.3% 66.6%,#FFCE00 66.6%)}
.g h3{font-family:'Archivo Black',sans-serif;font-weight:400;font-size:16px;line-height:1.15;margin:0;overflow-wrap:break-word;hyphens:manual}
.gk{margin:-14px -14px 12px;padding:10px 14px;background:#2A3340;border-bottom:1px solid #343E4D;font-weight:700;font-size:13.5px;line-height:1.3;color:#fff}
.gc{margin:6px 0 0;color:#8A94A3;font-size:13px}
.g.first{grid-column:1/-1}.g.first h3{font-size:22px}.g.first .gk{font-size:15px}
@media (min-width:600px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}"""
BOWL = '<svg viewBox="0 0 100 52" aria-hidden="true"><ellipse cx="50" cy="30" rx="47" ry="19" fill="#161D27" stroke="#fff" stroke-width="3"/><ellipse cx="50" cy="31" rx="29" ry="10" fill="#2E7D46" stroke="#fff" stroke-width="2"/><line x1="50" y1="21" x2="50" y2="41" stroke="#fff" stroke-width="1.5"/><path d="M6 24 L12 6 M94 24 L88 6 M30 13 L32 2 M70 13 L68 2" stroke="#fff" stroke-width="3" stroke-linecap="round"/></svg>'
OV_JS = """(()=>{const D=__D__;const SB='https://orciotkstclbqgahyozi.supabase.co',K='sb_publishable_-wxXyzm5BNlb_sMhQUDvtw_Uju_UBnX';
const h={apikey:K,Authorization:'Bearer '+K};const f=(n,d)=>{const s=n.toFixed(d);return D.lang==='en'?s:s.replace('.',',')};
const mean=l=>l.length?l.reduce((a,b)=>a+b,0)/l.length:0;const shrink=(l,m)=>l.length?(l.reduce((a,b)=>a+b,0)+m)/(l.length+1):0;
Promise.all(['stadium_ratings','match_ratings'].map(t=>fetch(SB+'/rest/v1/'+t+'?select=*',{headers:h}).then(r=>r.ok?r.json():Promise.reject()))).then(([a,b])=>{
if(!a.length)return;const RS={},RM={};a.forEach(r=>RS[r.stadium]=+r.stars);b.forEach(r=>RM[r.match_id]=+r.stars);
const all=mean(Object.values(RM)),sc={};D.keys.forEach(k=>{const sf=D.mids.filter(m=>m[1]===k&&!m[2]).map(m=>RM[m[0]]).filter(Boolean);const p=[RS[k]||0,shrink(sf,all)].filter(Boolean);sc[k]=p.length?p.reduce((x,y)=>x+y,0)/p.length:0});
const g=document.getElementById('grid');const order=D.keys.filter(k=>sc[k]).sort((x,y)=>sc[y]-sc[x]);
order.forEach((k,i)=>{const c=g.querySelector('[data-k="'+k+'"]');if(!c)return;c.querySelector('.rk').textContent=i+1;c.querySelector('.gs b').textContent=f(sc[k],2);c.classList.toggle('first',i===0);g.appendChild(c)});
}).catch(()=>{})})();"""


def overview(lang):
    L, O = T[lang], OVT[lang]
    cards = []
    for i, k in enumerate(order):
        st = S[k]
        n = len([m for m in M if m[6] == k])
        city = CITY[lang].get(st['city'], st['city'])
        cards.append(f'<a class="g{" first" if i == 0 else ""}" data-k="{k}" href="{path(k, lang)}">'
                     f'<p class="gk">{e(CLUB[k]).replace("Mainz 05", "Mainz&nbsp;05").replace("1. ", "1.&nbsp;")}</p>'
                     f'<div class="gt"><span class="rk">{i + 1}</span><span class="gs"><b>{num(score[k]["total"], 2, lang)}</b> ★</span></div><span class="fl" aria-hidden="true"></span>'
                     f'<h3>{soft(st["name"])}</h3>'
                     + (f'<p class="gc">{e(city)}</p>' if CITY['de'].get(st['city'], st['city']) not in CLUB[k] and city not in CLUB[k] else '') + '</a>')
    ou = lambda l: f'{BASE}{PREFIX[l]}/stadion/'
    langs = ''.join(f'<a href="{PREFIX[l]}/stadion/" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else '') + f' title="{T[l]["langName"]}">{l.upper()}</a>' for l in LANGS)
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{ou(l)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{ou("en")}">'
    D = {'lang': lang, 'keys': order, 'mids': [[mid(m), m[6], friendly(m)] for m in M]}
    js = OV_JS.replace('__D__', json.dumps(D, ensure_ascii=False))
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(O['title'])}</title>
<meta name="description" content="{e(O['desc'])}">
<link rel="canonical" href="{ou(lang)}">
{alt}
<meta property="og:title" content="{e(O['title'])}">
<meta property="og:description" content="{e(O['desc'])}">
<meta property="og:url" content="{ou(lang)}">
<meta property="og:image" content="{BASE}/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#161D27">
<link rel="icon" type="image/png" href="/icon-192.png">
{FONTS}
<style>{CSS}{OV_CSS}</style>
</head>
<body>
<div class="wrap">
<div class="top"><a class="back" href="{HOME[lang]}">← {O['back']}</a><nav class="langs" aria-label="Language">{langs}</nav></div>
<p class="k">Duitse Voetbalbeleving</p>
<h1>{O['h1']}</h1>
<p class="intro">{O['intro']}</p>
<div class="grid" id="grid">{''.join(cards)}</div>
<footer>© {TODAY.year} Duitse Voetbalbeleving · <a href="https://www.tiktok.com/@duitsevoetbalbeleving">@duitsevoetbalbeleving</a></footer>
</div>
<script>{js}</script>
{GC_JS}
</body>
</html>
"""


GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_geo.json')))
XY = {'sip': (7.4517, 51.4926), 'msa': (6.7333, 51.2615), 'vel': (7.0675, 51.5546), 'msv': (6.7786, 51.4084),
      'bpk': (6.3855, 51.1746), 'rhe': (6.8750, 50.9336), 'boc': (7.2365, 51.4900), 'mew': (8.2244, 49.9842),
      'lps': (6.9880, 49.2455), 'fws': (7.7765, 49.4345), 'ksc': (8.4128, 49.0201), 'tsg': (8.8877, 49.2381),
      'tiv': (6.0939, 50.7932)}
TM = {'nl': ('Antwerpen', 'heen en terug', 'vanaf Antwerpen'), 'de': ('Antwerpen', 'hin und zurück', 'ab Antwerpen'),
      'en': ('Antwerp', 'round trip', 'from Antwerp')}


def travel_map(k, lang, city):
    if k not in XY or k not in KM:
        return ''
    slon, slat = XY[k]
    alon, alat = 4.40, 51.22
    W, R, pad = 360, 2.1, 1.5
    kk = math.cos(math.radians((alat + slat) / 2))
    lo0, lo1 = min(alon, slon) - pad, max(alon, slon) + pad
    la0, la1 = min(alat, slat) - pad * .75, max(alat, slat) + pad * .75
    w, h = (lo1 - lo0) * kk, la1 - la0
    if w / h < R:
        dd = (h * R / kk - (lo1 - lo0)) / 2; lo0 -= dd; lo1 += dd
    else:
        dd = ((lo1 - lo0) * kk / R - h) / 2; la0 -= dd; la1 += dd
    sc = W / ((lo1 - lo0) * kk); H = (la1 - la0) * sc
    P = lambda lo, la: ((lo - lo0) * kk * sc, (la1 - la) * sc)
    def pth(g):
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        out = ''
        for poly in polys:
            for ring in poly:
                pts, last = [], None
                for x, y in (P(*p) for p in ring):
                    if -60 < x < W + 60 and -60 < y < H + 60 or True:
                        if last is None or abs(x - last[0]) + abs(y - last[1]) > 1.0:
                            pts.append((x, y)); last = (x, y)
                if len(pts) > 3:
                    out += 'M' + 'L'.join('%.0f,%.0f' % p for p in pts) + 'Z'
        return out
    ax, ay = P(alon, alat); sx, sy = P(slon, slat); mx, my = (ax + sx) / 2, (ay + sy) / 2 - 22
    right = sx < W - 90
    a, rt, fr = TM[lang]
    svg = (f'<svg viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{e(a)} → {e(city)}"><defs><clipPath id="tmc"><rect width="{W}" height="{H:.0f}" rx="14"/></clipPath></defs>'
           f'<g clip-path="url(#tmc)"><rect width="{W}" height="{H:.0f}" fill="#1A212C"/>'
           f'<path d="{pth(GEO["fr"])}{pth(GEO["nl"])}{pth(GEO["lu"])}" fill="#202835" stroke="#2E3848" stroke-width="1"/>'
           f'<path d="{pth(GEO["be"])}" fill="#27303D" stroke="#3A4556" stroke-width="1"/>'
           f'<path d="{pth(GEO["de"])}" fill="#2F3A4A" stroke="#4A5668" stroke-width="1.2" stroke-linejoin="round"/>'
           f'<path d="M{ax:.0f},{ay:.0f} Q{mx:.0f},{my:.0f} {sx:.0f},{sy:.0f}" fill="none" stroke="#EBC55F" stroke-width="2.5" stroke-dasharray="5 5" stroke-linecap="round"/>'
           f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="5" fill="#E9ECF1" stroke="#161D27" stroke-width="2"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="8" fill="#EBC55F" stroke="#161D27" stroke-width="2"/>'
           f'<text x="{ax - 9:.0f}" y="{ay + 17:.0f}" text-anchor="end" fill="#C9D1D9" font-size="12" font-weight="700">{e(a)}</text>'
           f'<text x="{sx + (13 if right else -13):.0f}" y="{sy + 5:.0f}" text-anchor="{"start" if right else "end"}" fill="#fff" font-size="13" font-weight="700">{e(city)}</text></g></svg>')
    km = f'{KM[k]:,}'.replace(',', '.' if lang != 'en' else ',')
    return (f'<div class="tmap"><div class="tm-in">{svg}</div><div class="tm-f"><span>🚗 <b>{km} km</b> {rt}</span><span class="tm-a">{fr}</span></div></div>')

TMAP_CSS = ".shr{margin:26px 0 6px}.shr button{display:inline-flex;align-items:center;gap:8px;padding:9px 14px;border-radius:999px;border:1px solid #39424F;background:transparent;color:#C9D1D9;font:inherit;font-size:14px;font-weight:700;cursor:pointer}.shr button:hover{border-color:#EBC55F;color:#EBC55F}.tmap{margin:16px 0 20px;background:#1F2733;border:1px solid #2A3340;border-radius:20px;overflow:hidden}.tm-in{padding:6px}.tmap svg{display:block;width:100%;height:auto;font-family:Archivo,sans-serif}.tm-f{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:4px 16px 12px;font-size:15px;color:#C9D1D9}.tm-f b{color:#EBC55F}.tm-a{color:#8A94A3}"

_ha = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{PREFIX[l]}/"/>' for l in LANGS)
entries = [f'<url><loc>{BASE}{PREFIX[l]}/</loc><lastmod>{TODAY.isoformat()}</lastmod>{_ha}</url>' for l in LANGS]
for lang in LANGS:
    for k in order:
        dd = os.path.join(REPO, PREFIX[lang].strip('/'), 'stadion', slug(k))
        os.makedirs(dd, exist_ok=True)
        open(os.path.join(dd, 'index.html'), 'w').write(page(k, lang))
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(k, l)}"/>' for l in LANGS)
        entries.append(f'<url><loc>{url(k, lang)}</loc><lastmod>{TODAY.isoformat()}</lastmod>{alts}</url>')
    od = os.path.join(REPO, PREFIX[lang].strip('/'), 'stadion')
    open(os.path.join(od, 'index.html'), 'w').write(overview(lang))
    oalts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{PREFIX[l]}/stadion/"/>' for l in LANGS)
    entries.append(f'<url><loc>{BASE}{PREFIX[lang]}/stadion/</loc><lastmod>{TODAY.isoformat()}</lastmod>{oalts}</url>')
open(os.path.join(REPO, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + '\n'.join(entries) + '\n</urlset>\n')
open(os.path.join(REPO, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
json.dump({k: {'slug': slug(k), 'pos': pos[k]} for k in order}, open('/tmp/slugs.json', 'w'), ensure_ascii=False)
print(len(entries) - 1, 'pagina\'s')
