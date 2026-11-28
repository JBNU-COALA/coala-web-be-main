from ops_common import REPO_ROOT, OPS_DATA, CONTEST_DATA, database_environment
import sys,json,concurrent.futures
sys.path.insert(0,str(REPO_ROOT/'infra/media'));from worker import fetch,LICENSE
urls=['https://api.openalex.org/works/https://doi.org/10.2196/25869','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8170555/fullTextXML','https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=PMC8170555','https://api2.openreview.net/notes?id=PZYr22zFyE']
def f(u):
 try:
  final,mime,b=fetch(u,3000000)
  if 'openalex'in u:
   d=json.loads(b);r={k:d.get(k)for k in ['title','best_oa_location','locations']}
  elif 'openreview'in u:r=json.loads(b)
  else:r=b.decode()[:1500] if 'oa.fcgi'in u else {'license':LICENSE.findall(b.decode()),'prefix':b.decode()[:250]}
  return {'url':u,'data':r}
 except Exception as e:return {'url':u,'error':str(e)[:160]}
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as p:r=list(p.map(f,urls))
open(CONTEST_DATA/'research-audit/oa-probe.json','w').write(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False)[:10000])
