#!/usr/bin/env python3
"""Inventory before model summarization, so image-only notices also enter archival/OCR."""
import importlib.util
import json
from datetime import datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

root=Path('/contest-data')
spec=importlib.util.spec_from_file_location('inventory',Path(__file__).with_name('build-department-notice-inventory.py'))
inventory=importlib.util.module_from_spec(spec);spec.loader.exec_module(inventory)

def main():
    end=datetime.now(ZoneInfo('Asia/Seoul')).date();start=end-timedelta(days=7)
    notices=[]
    for tag,board in inventory.BOARDS:notices.extend(inventory.collect_board(tag,board,start,end))
    unique={n['sourceUrl']:n for n in notices}
    verified=inventory.verify_notice_details(list(unique.values()))
    target=root/'department-notice-inventory-current.json';temporary=target.with_suffix('.tmp')
    temporary.write_text(json.dumps({'generatedAt':datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
        'startDate':start.isoformat(),'endDate':end.isoformat(),'notices':sorted(verified,key=lambda n:n['sourceDate'],reverse=True)},ensure_ascii=False,indent=2))
    temporary.chmod(0o644);temporary.replace(target)
    print(json.dumps({'inventoried':len(verified),'startDate':start.isoformat(),'endDate':end.isoformat()}))

if __name__=='__main__':main()
