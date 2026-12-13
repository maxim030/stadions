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
links=''.join(f'<a href="/nl/stadion/{v["slug"]}/">{html.escape(d["S"][k]["name"])}</a>' for k,v in sl.items())
out=t.replace('/*DATA*/',data).replace('<!--STADLINKS-->',links)
open('out/index.html','w').write(out); open(sys.argv[1]+'/index.html','w').write(out)
PY
echo built
