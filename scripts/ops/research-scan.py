from ops_common import REPO_ROOT, OPS_DATA, CONTEST_DATA, database_environment
import sys,json,re,concurrent.futures
from pathlib import Path
from urllib.parse import urljoin
sys.path.insert(0,str(REPO_ROOT/'infra/media'))
from worker import fetch,BeautifulSoup,title_key
root=(CONTEST_DATA/'research-audit');root.mkdir(exist_ok=True)
u='https://jbnu.macs.or.kr/ko/publication/'
_,_,raw=fetch(u,5000000);s=BeautifulSoup(raw,'html.parser')
links=sorted({urljoin(u,a['href']) for a in s.select('a[href]') if re.search(r'/ko/publication/\d',a['href'])})
def get(url):
 try:
  _,_,raw=fetch(url,5000000);soup=BeautifulSoup(raw,'html.parser');title=soup.find('meta',attrs={'name':'citation_title'});h=soup.find('h1');
  return dict(url=url,title=title.get('content') if title else h.get_text(' ',strip=True) if h else '',links=[dict(text=a.get_text(' ',strip=True),url=urljoin(url,a['href'])) for a in soup.select('a[href]') if any(x in a['href'] for x in ('.pdf','doi.org','arxiv.org','openreview','thecvf','aclanthology'))],text=soup.get_text(' ',strip=True)[:30000])
 except Exception as e:return dict(url=url,error=type(e).__name__)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(get,links))
(root/'macs-pages.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
old=json.load(open(CONTEST_DATA/'research/lab-5.json'));known={title_key(p['title']) for p in old['papers']}
print(json.dumps(dict(pages=len(rows),errors=sum('error'in p for p in rows),new=[dict(title=p.get('title'),url=p['url']) for p in rows if p.get('title') and title_key(p['title'])not in known],links=sum(len(p.get('links',[])) for p in rows)),ensure_ascii=False))
