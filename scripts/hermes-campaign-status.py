#!/usr/bin/env python3
"""Report durable ingestion, knowledge, OCR and budget counts without exposing credentials."""
import json
import textwrap
import subprocess
import urllib.request
from pathlib import Path

DOCKER='/snap/docker/current/bin/docker' if Path('/snap/docker/current/bin/docker').exists() else 'docker'
def inside(container, code):
    result=subprocess.run([DOCKER,'exec',container,'python','-c',textwrap.dedent(code)],capture_output=True,text=True,check=True)
    return json.loads(result.stdout)

def main():
    status=inside('coala-hermes',r'''
    import json,pathlib,sqlite3,collections
    root=pathlib.Path('/contest-data');out={}
    for directory in ('research','research-validation'):
     data=[json.load(p.open()) for p in (root/directory).glob('*.json')]
     out[directory]=[{'lab':d.get('labName'),'papers':len(d.get('papers',[])), 'rejected':len(d.get('rejected',[])), 'complete':d.get('coverage',{}).get('complete',False)} for d in data]
    c=sqlite3.connect('file:'+str(root/'media/catalog.sqlite')+'?mode=ro',uri=True)
    out['mediaJobs']=dict(c.execute('select state,count(*) from jobs group by state'))
    out['objects']={'count':c.execute('select count(*) from objects').fetchone()[0], 'bytes':c.execute('select coalesce(sum(size),0) from objects').fetchone()[0], 'pdfs':c.execute("select count(*) from objects where json_extract(metadata,'$.extension')='pdf'").fetchone()[0]}
    c.close()
    c=sqlite3.connect('file:'+str(root/'knowledge/corpus.sqlite')+'?mode=ro',uri=True)
    out['knowledge']=dict(c.execute('select state,count(*) from corpus group by state'));c.close()
    out['evaluationQuestions']=out['knowledge'].get('complete',0)*2
    out['ocr']=dict(collections.Counter(json.load(p.open()).get('model') for p in (root/'media/ocr').glob('*.json')))
    quality=root/'quality/status.json'
    out['quality']=json.load(quality.open()) if quality.exists() else None
    maintenance=root/'maintenance/status.json'
    out['maintenance']=json.load(maintenance.open()) if maintenance.exists() else None
    maintenance_eval=root/'maintenance/evaluation/summary.json'
    out['maintenanceEvaluation']=json.load(maintenance_eval.open()) if maintenance_eval.exists() else None
    integrity=root/'media/integrity-report.json'
    out['integrity']={k:v for k,v in json.load(integrity.open()).items() if not k.endswith('Receipts')} if integrity.exists() else None
    print(json.dumps(out,ensure_ascii=False))
    ''')
    budget_container='coala-web-be-main-openai-budget-1'
    inspection=subprocess.run([DOCKER,'inspect','--format','{{.State.Status}}',budget_container],capture_output=True,text=True)
    state=inspection.stdout.strip() if inspection.returncode==0 else 'absent'
    if state=='running':
        status['budget']=inside('coala-web-be-main-openai-budget-1',r'''
        import json,sqlite3,os
        c=sqlite3.connect('file:/state/budget.sqlite?mode=ro',uri=True);rows=c.execute('select state,count(*),sum(cost) from calls group by state').fetchall()
        print(json.dumps({'limitUsd':float(os.environ['CAMPAIGN_BUDGET_USD']),'ledger':[{'state':s,'requests':n,'usd':round(cost,6)} for s,n,cost in rows]}))
        ''')
    else:
        status['budget']={'status':'inactive','containerState':state,'ledgerRead':False}

    worker='coala-web-be-main-maintenance-worker-1'
    inspection=subprocess.run([DOCKER,'inspect','--format','{{.State.Status}}',worker],capture_output=True,text=True)
    state=inspection.stdout.strip() if inspection.returncode==0 else 'absent'
    if state=='running':
        try:
            status['maintenanceWorker']=inside(worker,r'''
            import json,time
            state=json.load(open('/state/status.json'))
            print(json.dumps({'heartbeatAge':round(time.time()-state['heartbeat'],1),
                'jobs':{name:{k:v for k,v in job.items() if k!='output'} for name,job in state['jobs'].items()}}))
            ''')
        except subprocess.CalledProcessError:
            status['maintenanceWorker']={'status':'unavailable','containerState':state}
    else:
        status['maintenanceWorker']={'status':'inactive','containerState':state}

    try:
        with urllib.request.urlopen('http://127.0.0.1:8080/api/info',timeout=20) as response:articles=json.load(response)
        status['published']={'articles':len(articles),'papers':sum(a.get('publicationYear') is not None for a in articles),
                             'withLocalImage':sum('/media/attachments/' in a.get('imageUrl','') for a in articles)}
    except Exception as error:status['published']={'error':type(error).__name__}
    print(json.dumps(status,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
