#!/usr/bin/env python3
"""Public snapshot tools and validated proposals; no general moderator credentials."""
import argparse
import importlib.util
import json
import time
from pathlib import Path
from maintenance_common import ROOT, atomic, call_model, digest, documents, identity, today, validate

spec=importlib.util.spec_from_file_location('maintenance_reviewer',Path(__file__).with_name('review-hermes-content.py'))
reviewer=importlib.util.module_from_spec(spec);spec.loader.exec_module(reviewer)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['list','read','thread','source','review','submit','status'])
    parser.add_argument('--kind',choices=['INFO','POST','COMMENT','RECRUIT','RECRUIT_COMMENT'])
    parser.add_argument('--id');parser.add_argument('--url');parser.add_argument('--file',type=Path)
    parser.add_argument('--provider',choices=['openai','deepseek'],default='deepseek');parser.add_argument('--limit',type=int,default=30)
    args=parser.parse_args()
    if not 1<=args.limit<=100:parser.error('limit must be 1..100')
    if args.command=='status':
        result={}
        for name in ('status','decisions'):
            path=ROOT/'maintenance'/(name+'.json');result[name]=json.loads(path.read_text()) if path.exists() else None
    else:
        items=documents()
        if args.command=='list':
            selected=[d for d in items if not args.kind or d['kind']==args.kind]
            result={'total':len(selected),'items':[{k:d[k] for k in ('kind','targetId','title','documentHash','managed','replyEligible')} for d in selected[:args.limit]]}
        elif args.command=='thread':
            result=[d for d in items if d['kind']=='POST' and d['targetId']==args.id or d['kind']=='COMMENT' and d['parentId']==args.id][:args.limit]
        elif args.command=='source':
            if args.url not in {u for d in items for u in d.get('sourceUrls',[])}:raise ValueError('Source must occur in the public snapshot')
            result=reviewer.source(args.url)
        else:
            document=next((d for d in items if d['kind']==args.kind and d['targetId']==args.id),None)
            if document is None:raise ValueError('Visible target not found')
            if args.command=='read':result=document
            else:
                if args.command=='review':result=reviewer.review(document,args.provider)
                else:
                    if not args.file or args.file.stat().st_size>1000000:raise ValueError('A proposal JSON under 1 MB is required')
                    result=json.loads(args.file.read_text());result.pop('verification',None)
                    item=reviewer.prepare(document);validate(result,document,item['sources'])
                    result.update(version=1,kind=document['kind'],targetId=document['targetId'],documentHash=document['documentHash'],
                                  asOfDate=today(),reviewedAt=time.time(),model='gpt-6.2-sol' if args.provider=='openai' else 'deepseek-v4-flash')
                    if result['recommendation'] in ('REPLY','CORRECT'):
                        check,model,usage=call_model(reviewer.VERIFY,dict(item,proposal=result),args.provider,2000)
                        if type(check.get('approved')) is not bool:raise ValueError('Invalid verification')
                        proposal=result['reply'] if result['recommendation']=='REPLY' else result['patch']['before']+'\0'+result['patch']['after']
                        check.update(model=model,documentHash=document['documentHash'],proposalHash=digest(proposal));result['verification']=check
                        result['usage']=[usage]
                        if not check['approved']:result['recommendation']='REVIEW'
                path=ROOT/'maintenance/reviews'/(identity(document,result['asOfDate'])+'.json');atomic(path,result)
                result={'status':'STAGED','path':str(path),'recommendation':result['recommendation'],
                        'notice':'Proposal saved. This is not an executed public action; read backend decision receipts.'}
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
