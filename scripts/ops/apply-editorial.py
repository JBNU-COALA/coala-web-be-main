from ops_common import REPO_ROOT, OPS_DATA, database_environment
from pathlib import Path
import json,subprocess,os,sys,hashlib,datetime
base=OPS_DATA
env=database_environment()
def query(sql):
 r=subprocess.run(['psql','-X','-A','-t','-v','ON_ERROR_STOP=1'],input=sql,env=env,capture_output=True,text=True)
 if r.returncode:raise RuntimeError('Database operation failed: '+r.stderr[:160])
 return r.stdout.strip()
def literal(value):return "'"+value.replace("'","''")+"'"
baseline_query="""SELECT coalesce(json_agg(t ORDER BY kind,id),'[]'::json) FROM (
SELECT 'INFO' kind,i.info_article_id id,md5(coalesce(i.title,'')||coalesce(i.content,'')) hash FROM info_articles i LEFT JOIN users u ON i.author_id=u.user_id WHERE u.email IS DISTINCT FROM 'kora-bot@coala.invalid' OR i.human_edited OR (i.publication_year IS NOT NULL AND NOT i.publication_managed)
UNION ALL SELECT 'POST',post_id,md5(coalesce(title,'')||coalesce(content,'')||coalesce(status,'')) FROM posts
UNION ALL SELECT 'COMMENT',comment_id,md5(coalesce(content,'')||coalesce(status,'')) FROM comments
) t;"""
# After this explicit, user-authorized batch, regular imports remain review-only.
items=json.load((base/'editorial-apply.json').open());at=datetime.datetime.now(datetime.timezone.utc).isoformat()
current=json.loads(query("SELECT coalesce(json_agg(t),'[]'::json) FROM (SELECT i.info_article_id id,i.title,i.content,i.image_url,i.source_date,i.publication_year,i.publication_managed,i.human_edited,u.email='kora-bot@coala.invalid' bot FROM info_articles i LEFT JOIN users u ON u.user_id=i.author_id) t;"));lookup={str(d['id']):d for d in current}
valid=[];skipped=[]
for item in items:
 d=item['document'];c=lookup.get(d['targetId'])
 if not c or not c['bot'] or c['human_edited'] or (c['publication_year'] is not None and not c['publication_managed']) or c['content']!=item['before'] or c['title']!=d['title'] or (c['image_url'] or '')!=d['imageUrl']:
  skipped.append(d['targetId']);continue
 item['date']=c['source_date'];item['year']=c['publication_year'];item['title']=c['title'];item['image']=c['image_url'];item['target']=int(d['targetId']);item['hash']=d['documentHash']
 item['report']={'version':1,'category':'EDITORIAL','title':d['title'],'asOfDate':at[:10],'summary':'사용자 요청에 따라 코라봇 글의 한국어 표현을 다듬었습니다.','editorial':{'before':item['before'],'after':item['after'],'edits':item['edits'],'verification':{'approved':True,'reason':'모델의 의미 대조 또는 직접 검토한 고정 표현, 수치와 링크 보존 검사를 통과했습니다.'}},'priorProposal':item['priorProposal']}
 item['receipt']={'action':'CORRECT','at':at,'reason':'사용자의 명시적 요청에 따른 코라봇 글 일괄 윤문','beforeContent':item['before'],'afterContent':item['after'],'beforeHash':d['documentHash']}
 valid.append(item)
print(json.dumps({'eligible':len(valid),'skipped':skipped},ensure_ascii=False))
if '--apply' not in sys.argv:raise SystemExit
baseline=json.loads(query(baseline_query));(base/'editorial-human-before.json').write_text(json.dumps(baseline));(base/'editorial-before.json').write_text(json.dumps(current,ensure_ascii=False));os.chmod(base/'editorial-before.json',0o600)
records=[{k:v[k] for k in ['id','target','title','date','year','image','hash','before','after','model','report','receipt']} for v in valid]
payload=literal(json.dumps(records,ensure_ascii=False));env['PGOPTIONS']='-c default_transaction_read_only=off'
sql="""BEGIN; SET LOCAL standard_conforming_strings=on;
CREATE TEMP TABLE editorial_batch AS SELECT * FROM jsonb_to_recordset("""+payload+"""::jsonb) AS x(id text,target bigint,title text,date date,year integer,image text,hash text,before text,after text,model text,report jsonb,receipt jsonb);
CREATE TEMP TABLE editorial_changed AS WITH changed AS (
UPDATE info_articles i SET content=b.after,publication_managed=FALSE,updated_at=LOCALTIMESTAMP FROM editorial_batch b,users u
WHERE i.info_article_id=b.target AND i.author_id=u.user_id AND u.email='kora-bot@coala.invalid' AND NOT i.human_edited
AND (i.publication_year IS NULL OR i.publication_managed) AND i.content=b.before AND i.title=b.title
AND i.image_url IS NOT DISTINCT FROM b.image AND i.source_date=b.date AND i.publication_year IS NOT DISTINCT FROM b.year
RETURNING i.info_article_id) SELECT * FROM changed;
INSERT INTO agent_content_reviews(id,target_type,target_id,source_hash,recommendation,status,model,review_json,receipt_json,version,created_at,updated_at)
SELECT b.id,'INFO',b.target::text,b.hash,'REVIEW','APPLIED',b.model,b.report::text,b.receipt::text,0,LOCALTIMESTAMP,LOCALTIMESTAMP FROM editorial_batch b JOIN editorial_changed c ON c.info_article_id=b.target
ON CONFLICT(id) DO UPDATE SET status='APPLIED',review_json=EXCLUDED.review_json,receipt_json=EXCLUDED.receipt_json,updated_at=LOCALTIMESTAMP,version=agent_content_reviews.version+1 WHERE agent_content_reviews.status='PENDING';
SELECT json_build_object('applied',count(*),'ids',json_agg(info_article_id)) FROM editorial_changed;
COMMIT;"""
out=query(sql);(base/'editorial-apply-receipt.txt').write_text(out);print(out)
# Paper opt-out flags changed for the approved batch; compare only the exact pre-existing protected set.
old={(d['kind'],d['id']):d['hash'] for d in baseline};after=json.loads(query(baseline_query));new={(d['kind'],d['id']):d['hash'] for d in after}
assert all(new.get(k)==v for k,v in old.items()),'Protected content changed'
print(json.dumps({'protectedContentVerified':len(old),'changed':0}))
