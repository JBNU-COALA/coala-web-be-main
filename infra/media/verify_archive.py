"""Read back private S3 objects and public attachment bytes; emit reproducible receipts."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import sqlite3
import time
import urllib.request
import re
from worker import STATE,s3_client,atomic_json


def verify_object(client,asset,bucket):
    started=time.time();body=None
    try:
        response=client.get_object(Bucket=bucket,Key=asset['objectKey']);body=response['Body']
        checksum=hashlib.sha256();size=0;prefix=b''
        while True:
            chunk=body.read(262144)
            if not chunk:break
            if not prefix:prefix=chunk[:8]
            size+=len(chunk);checksum.update(chunk)
        valid=size==asset['size'] and checksum.hexdigest()==asset['sha256']
        valid=valid and response.get('ContentType')==asset['contentType']
        valid=valid and (prefix.startswith(b'%PDF-') if asset['extension']=='pdf' else prefix.startswith(b'\xff\xd8\xff'))
        return {'objectKey':asset['objectKey'],'sha256':checksum.hexdigest(),'bytes':size,'passed':valid,'seconds':round(time.time()-started,3)}
    except Exception as error:return {'objectKey':asset['objectKey'],'passed':False,'error':type(error).__name__}
    finally:
        if body is not None:body.close()


def main():
    import os
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int,default=0)
    parser.add_argument('--public-base',default='https://coala.jbnu.ac.kr')
    parser.add_argument('--api-url',default='http://coala-web-be-main:8080/api/info')
    parser.add_argument('--legacy-receipts',type=Path,default=STATE/'legacy-attachment-receipts.json')
    args=parser.parse_args();client=s3_client()
    db=sqlite3.connect(f'file:{STATE}/catalog.sqlite?mode=ro',uri=True)
    rows=[json.loads(r[0]) for r in db.execute('SELECT metadata FROM objects ORDER BY sha')]
    if args.limit:rows=rows[:args.limit]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        receipts=list(pool.map(lambda a:verify_object(client,a,os.getenv('APP_S3_BUCKET','coala-collected')),rows))
    attachments=[]
    legacy={a['id']:a for a in json.loads(args.legacy_receipts.read_text()).get('attachments',[])} if args.legacy_receipts.exists() else {}
    with urllib.request.urlopen(args.api_url,timeout=20) as response:articles=json.load(response)
    identifiers=sorted({int(i) for a in articles for i in re.findall(r'/media/attachments/(\d+)/download',a.get('content',''))})
    for identifier in identifiers:
        try:
            with urllib.request.urlopen(args.public_base+f'/api/attachments/{identifier}/download',timeout=20) as response:
                raw=response.read(30_000_001);mime=response.headers.get_content_type()
            checksum=hashlib.sha256(raw).hexdigest()
            row=db.execute('SELECT metadata FROM objects WHERE sha=?',(checksum,)).fetchone()
            expected=json.loads(row[0]) if row else legacy.get(identifier)
            known=(expected.get('sha256')==checksum and expected.get('contentType')==mime and expected.get('size')==len(raw)) if expected else None
            attachments.append({'id':identifier,'passed':known,'archiveObject':bool(row),'bytes':len(raw),'contentType':mime,'sha256':checksum})
        except Exception as error:attachments.append({'id':identifier,'passed':False,'error':type(error).__name__})
    report={'checkedAt':time.time(),'objectsChecked':len(receipts),'objectsFailed':sum(not r['passed'] for r in receipts),
            'attachmentsChecked':len(attachments),'attachmentsFailed':sum(a['passed'] is False for a in attachments),
            'attachmentsUnverified':sum(a['passed'] is None for a in attachments),
            'objectReceipts':receipts,'attachmentReceipts':attachments}
    atomic_json(STATE/'integrity-report.json',report)
    db.close()
    print(json.dumps({k:v for k,v in report.items() if not k.endswith('Receipts')}),flush=True)
    if report['objectsFailed'] or report['attachmentsFailed'] or report['attachmentsUnverified']:raise SystemExit(1)


if __name__=='__main__':main()
