from ops_common import REPO_ROOT, OPS_DATA, CONTEST_DATA, database_environment
import sys,json
from urllib.parse import quote
sys.path.insert(0,str(REPO_ROOT/'infra/media'));from worker import fetch
u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&query='+quote('DOI:10.2196/25869')
try:
 _,_,d=fetch(u,2000000);r=json.loads(d)['resultList']['result'];print([(x.get('pmcid'),x.get('isOpenAccess'),x.get('title'))for x in r])
 if r:
  pmc=r[0]['pmcid'];url='https://europepmc.org/articles/'+pmc+'?pdf=render';final,mime,b=fetch(url);print(final,mime,len(b),b[:5].hex())
except Exception as e:print(type(e).__name__,str(e)[:180])
