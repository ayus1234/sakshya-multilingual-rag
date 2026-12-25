import csv,json,glob,pathlib
src=pathlib.Path('../study')
def read(name):
 return list(csv.DictReader(open(src/(name+'.csv'),encoding='utf-8-sig')))
rows=[]
for name in ('xquad','synthetic'):
 for r,a in zip(map(json.loads,next(src.glob(name+'*.jsonl')).open()),read(name+'_audit'),strict=True):
  assert r['key']==a['key']
  rows.append({k:r[k] for k in ('lang','question','mode','condition','answer','gold','citations','cited_evidence','abstained','error','seconds')}|{'match':a.get('em',a.get('correct'))})
assert len(rows)==480
docs=[]
for lang in ['en','hi']:
 for article in json.load(open(src/f'data/xquad/xquad.{lang}.json'))['data']:
  for p in article['paragraphs']:
   docs.append([lang,article['title'],p['context'],[q['question'] for q in p['qas']]])
def dump(key,value):
 pathlib.Path('dist/'+key+'.js').write_text('const '+key+'='+json.dumps(value,ensure_ascii=False))
dump('docs',docs)
dump('rows',rows)
dump('tables',{n:read(n) for n in ['xquad_modes','synthetic_modes','xquad_language','synthetic_language','synthetic_condition']})
print(len(docs),rows[3]['answer'],rows[3]['citations'])
