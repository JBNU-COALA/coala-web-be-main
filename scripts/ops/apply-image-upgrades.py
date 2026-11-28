from ops_common import REPO_ROOT, OPS_DATA, database_environment
from pathlib import Path
from urllib.parse import urlsplit
import os,subprocess,json,re,hashlib,datetime
env=database_environment()

import sys
if '--apply' not in sys.argv:
    raise SystemExit('Review image-upgrade-report.json, then pass --apply to write changes.')
env['PGOPTIONS']='-c default_transaction_read_only=off'
report=json.loads((OPS_DATA/'image-upgrade-report.json').read_text())
rows=[r for r in report['items'] if r['state']=='ready']
for r in rows:
 assert r['after'][0]>r['before'][0] and r['after'][1]>r['before'][1]
 assert re.fullmatch('[a-f0-9]{64}',r['asset']['sha256'])
 assert r['asset']['objectKey']=='objects/'+r['asset']['sha256'][:2]+'/'+r['asset']['sha256']+'.jpg'
data=json.dumps(rows).replace("'","''")
sql="""BEGIN;
CREATE TEMP TABLE upgrades AS SELECT v->'old' old,v->'asset' asset FROM jsonb_array_elements('%s'::jsonb) v;
SELECT a.attachment_id FROM attachments a JOIN upgrades x ON a.attachment_id=(x.old->>'id')::bigint FOR UPDATE OF a;
DO $check$ BEGIN IF (SELECT count(*) FROM upgrades x JOIN attachments a ON a.attachment_id=(x.old->>'id')::bigint
JOIN info_articles i ON i.info_article_id=a.target_id JOIN users u ON u.user_id=i.author_id
WHERE a.checksum=x.old->>'checksum' AND a.storage_path=x.old->>'storage_path' AND a.status='ACTIVE'
AND a.target_type='INFO_ARTICLE' AND u.email='kora-bot@coala.invalid') != %d THEN RAISE EXCEPTION 'Image changed after audit'; END IF; END $check$;
UPDATE attachments a SET storage_path='s3:'||(x.asset->>'objectKey'),checksum=x.asset->>'sha256',
stored_name=(x.asset->>'sha256')||'.jpg',file_size=(x.asset->>'size')::bigint,content_type='image/jpeg',extension='jpg',updated_at=LOCALTIMESTAMP
FROM upgrades x WHERE a.attachment_id=(x.old->>'id')::bigint AND a.checksum=x.old->>'checksum' RETURNING a.attachment_id;
COMMIT;
"""%(data,len(rows))
r=subprocess.run(['psql','-X','-v','ON_ERROR_STOP=1'],input=sql,env=env,capture_output=True,text=True,check=True)
(OPS_DATA/'image-upgrade-apply.log').write_text(r.stdout)
print('Upgraded image attachments:',len(rows))
