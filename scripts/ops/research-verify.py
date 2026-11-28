from ops_common import REPO_ROOT, OPS_DATA, CONTEST_DATA, database_environment
from pathlib import Path
import urllib.request,urllib.error,json,time,hashlib,collections,subprocess
import os
base=os.environ.get('COALA_BASE_URL','http://127.0.0.1:8080')
for attempt in range(30):
 try:
  rows=json.load(urllib.request.urlopen(base+'/api/archive?category=labs',timeout=15))
  if sum('/attachments/'in r['sourceUrl']for r in rows)>=16:break
 except (urllib.error.URLError,TimeoutError):pass
 time.sleep(5)
else:raise RuntimeError('Expected 16 archived PDFs were not imported')
env=database_environment()
q="SELECT attachment_id,checksum,file_size FROM attachments WHERE target_type='ARCHIVE' AND status='ACTIVE'"
r=subprocess.run(['psql','-X','-A','-t','-c',q],env=env,capture_output=True,text=True,check=True)
expected={parts[0]:(parts[1],int(parts[2])) for line in r.stdout.splitlines()if len(parts:=line.split('|'))==3}
checks=[]
for row in rows:
 if '/attachments/'not in row['sourceUrl']:continue
 url=row['sourceUrl'].replace('/media/','/api/');aid=url.split('/')[3]
 with urllib.request.urlopen(base+url,timeout=40)as response:
  sha=hashlib.sha256();size=0;header=b'';mime=response.headers.get('Content-Type')
  while b:=response.read(1024*1024):
   if not header:header=b[:5]
   sha.update(b);size+=len(b)
 checks.append({'archiveId':row['id'],'attachmentId':int(aid),'bytes':size,'sha256':sha.hexdigest(),'ok':header==b'%PDF-' and mime=='application/pdf' and expected[aid]==(sha.hexdigest(),size)})
report={'papers':len(rows),'labs':dict(collections.Counter(x['labName']for x in rows)),'localPdfs':len(checks),'sourceLinks':len(rows)-len(checks),'downloads':checks,'allDownloadsVerified':all(x['ok']for x in checks)}
(OPS_DATA/'archive-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in report.items()if k!='downloads'},ensure_ascii=False))
assert report['allDownloadsVerified']
