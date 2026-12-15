#!/bin/bash
# Bouwt hoofdsite + stadionpagina's in de repo-map ($1)
set -e
cd /home/claude/site
REPO=${1:-/home/claude/stadions-repo}
node -e "eval(require('fs').readFileSync('_data.js','utf8').replace(/^const /gm,'global.'));require('fs').writeFileSync('/tmp/sm.json',JSON.stringify({S,M,KM,MNOTE}))"
python3 build_pages.py "$REPO"
python3 - "$REPO" <<'PY'
import json,sys,html
sl=json.load(open('/tmp/slugs.json'));d=json.load(open('/tmp/sm.json'))
t=open('_template.html').read()
data=open('_data.js').read()+'\nconst PAGES = '+json.dumps(sl,ensure_ascii=False)+';\n'
rs=json.load(open('_ratings.json'))
data+='const RSNAP = '+json.dumps({'stadium':{r['stadium']:r['stars'] for r in rs['s']},'match':{r['match_id']:r['stars'] for r in rs['m']},'away':{r['match_id']:r['stars'] for r in rs['a']}})+';\n'
links=''.join(f'<a href="/nl/stadion/{v["slug"]}/">{html.escape(d["S"][k]["name"])}</a>' for k,v in sl.items())
out=t.replace('/*DATA*/',data).replace('<!--STADLINKS-->',links)
open('out/index.html','w').write(out); open(sys.argv[1]+'/index.html','w').write(out)
import os
M={'nl':('Duitse Voetbalbeleving · Ranking van Duitse stadions','13 Duitse stadions beoordeeld na 40 wedstrijden: stadion, sfeer van thuis- en uitfans, stadiongids en fanklassement van @duitsevoetbalbeleving.','Duitse Voetbalbeleving · Op de tribune'),
   'en':('Duitse Voetbalbeleving · German stadium ranking','13 German stadiums rated after 40 matches: stadium, home and away fan atmosphere, stadium guide and fan table by @duitsevoetbalbeleving.','Duitse Voetbalbeleving · On the terraces')}
B='https://duitsevoetbalbeleving.be'
for l,(ti,de,ot) in M.items():
    o=out.replace('<html lang="de">',f'<html lang="{l}">',1)
    o=o.replace('<title>Duitse Voetbalbeleving · Stadion-Ranking Deutschland</title>',f'<title>{ti}</title>',1)
    o=o.replace('<meta name="description" content="13 deutsche Stadien nach 40 Spielen bewertet: Stadion, Stimmung der Heim- und Gästefans. Persönliches Ranking + Fan-Tabelle von @duitsevoetbalbeleving.">',f'<meta name="description" content="{de}">',1)
    o=o.replace(f'<link rel="canonical" href="{B}/">',f'<link rel="canonical" href="{B}/{l}/">',1)
    o=o.replace('<meta property="og:title" content="Duitse Voetbalbeleving · Auf der Tribüne">',f'<meta property="og:title" content="{ot}">',1)
    o=o.replace('<meta property="og:description" content="13 deutsche Stadien nach 40 Spielen bewertet: Stadion, Stimmung der Heim- und Gästefans, Stadionführer und Fan-Tabelle.">',f'<meta property="og:description" content="{de}">',1)
    o=o.replace(f'<meta property="og:url" content="{B}/">',f'<meta property="og:url" content="{B}/{l}/">',1)
    o=o.replace(f'{B}/og-de.png',f'{B}/og-{l}.png',1)
    o=o.replace("const PAGE_LANG = '';",f"const PAGE_LANG = '{l}';",1)
    assert o.count(f'/{l}/')>=3 and f"PAGE_LANG = '{l}'" in o, l
    os.makedirs(sys.argv[1]+f'/{l}',exist_ok=True); open(sys.argv[1]+f'/{l}/index.html','w').write(o)
PY
echo built
