from ops_common import REPO_ROOT, OPS_DATA, database_environment
from pathlib import Path
from urllib.parse import urlsplit
import os,subprocess,json,re,hashlib,datetime
env=database_environment()

query="""SELECT COALESCE(json_agg(t),'[]'::json) FROM (
SELECT a.attachment_id id,a.target_id,a.checksum,a.storage_path,a.file_size,a.stored_name,a.content_type,a.extension,a.original_name
FROM attachments a JOIN info_articles i ON i.info_article_id=a.target_id JOIN users u ON u.user_id=i.author_id
WHERE a.target_type='INFO_ARTICLE' AND a.status='ACTIVE' AND a.content_type LIKE 'image/%' AND a.storage_path LIKE 's3:%'
AND u.email='kora-bot@coala.invalid') t"""
r=subprocess.run(['psql','-X','-A','-t','-c',query],env=env,capture_output=True,text=True,check=True)
rows=json.loads(r.stdout);(OPS_DATA/'image-attachments.json').write_text(json.dumps(rows,ensure_ascii=False));print('Managed image attachments:',len(rows))
