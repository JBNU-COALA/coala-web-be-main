from ops_common import REPO_ROOT, OPS_DATA, CONTEST_DATA, database_environment
import sys,json,sqlite3,concurrent.futures,hashlib
from pathlib import Path
sys.path.insert(0,str(REPO_ROOT/'infra/media'));import worker as w
root=CONTEST_DATA;manifest=json.load(open(root/'media/manifest.json'));known={(x.get('labName'),w.title_key(x.get('paperTitle','')),x.get('publicationYear')) for x in manifest['items'] if any(a['extension']=='pdf' for a in x['assets'])}
items=[]
for f in sorted((root/'research').glob('*.json')):
 c=json.load(open(f))
 for p in c['papers']:
  if p.get('doi') and (c['labName'],w.title_key(p['title']),p['year'])not in known:items.append(dict(p,labName=c['labName']))
client=w.s3_client()
def process(item):
 db=sqlite3.connect(root/'media/catalog.sqlite',timeout=30)
 try:
  a=w.repository_pdf(db,client,item)
  if a:
   result=dict(sourceUrl=item['sourceUrl'],paperTitle=item['title'],publicationYear=item['year'],labName=item['labName'],assets=[a],gaps=[])
   k='mirror:'+hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
   db.execute('INSERT OR REPLACE INTO results VALUES(?,?)',(k,json.dumps(result,ensure_ascii=False)));db.commit()
   return dict(title=item['title'],lab=item['labName'],downloaded=True,bytes=a['size'])
  return dict(title=item['title'],downloaded=False)
 except Exception as e:return dict(title=item['title'],error=type(e).__name__)
 finally:db.close()
print('Candidates',len(items),flush=True)
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
 for result in pool.map(process,items):
  results.append(result)
  (root/'research-audit/mirror-downloads.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
  if result.get('downloaded'):print('Downloaded',result['title'],result['bytes'],flush=True)
print('Finished',len(results),'downloaded',sum(x.get('downloaded',False)for x in results),flush=True)
