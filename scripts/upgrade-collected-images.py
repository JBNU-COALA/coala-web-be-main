#!/usr/bin/env python3
"""Stage higher-resolution originals in S3; never mutate attachment rows or upscale pixels.
Run inside the media image with a read-only export of managed attachment metadata.
Each receipt retains the old checksum so an operator can apply an optimistic replacement.
"""
import argparse
import concurrent.futures
import io
import json
import sqlite3
import sys
from pathlib import Path
from PIL import Image
import worker


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attachments',type=Path,required=True);args=parser.parse_args()
    rows=json.loads(args.attachments.read_text());directory=worker.STATE/'upgrades';directory.mkdir(exist_ok=True)
    client=worker.s3_client()
    def upgrade(old):
        receipt=directory/(str(old['id'])+'-'+old['checksum']+'.json')
        if receipt.exists():return json.loads(receipt.read_text())
        result={'old':old,'state':'unchanged'};db=sqlite3.connect(worker.STATE/'catalog.sqlite',timeout=30)
        try:
            metadata=db.execute('SELECT metadata FROM objects WHERE sha=?',(old['checksum'],)).fetchone()
            if not metadata:raise ValueError('Original provenance is missing')
            original=json.loads(metadata[0]);cached=worker.STATE/'ocr-input'/(old['checksum']+'.jpg')
            with Image.open(cached) as image:before=image.size
            url,_,raw=worker.fetch(original['sourceUrl'],12_000_000)
            with Image.open(io.BytesIO(raw)) as image:source=image.size
            result.update(sourceUrl=url,before=before,source=source)
            if source[0]>before[0] and source[1]>before[1]:
                asset=worker.save_object(db,client,url,raw)
                with Image.open(worker.STATE/'ocr-input'/(asset['sha256']+'.jpg')) as image:after=image.size
                if after[0]>before[0] and after[1]>before[1]:result.update(state='ready',asset=asset,after=after)
        except Exception as error:result.update(state='error',error=type(error).__name__+': '+str(error)[:160])
        finally:db.close()
        worker.atomic_json(receipt,result)
        print(json.dumps({'id':old['id'],'state':result['state'],'before':result.get('before'),'after':result.get('after'),'error':result.get('error')}),flush=True)
        return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(upgrade,rows))
    worker.atomic_json(directory/'report.json',{'items':results})


if __name__=='__main__':main()
