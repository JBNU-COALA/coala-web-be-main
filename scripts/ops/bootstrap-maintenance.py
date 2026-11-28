from ops_common import REPO_ROOT, OPS_DATA, database_environment
from pathlib import Path
from urllib.parse import urlsplit
import os,subprocess,json,re,hashlib,datetime
env=database_environment()
query="""
WITH RECURSIVE visible_comments AS (
 SELECT c.* FROM comments c JOIN posts p ON p.post_id=c.post_id JOIN boards b ON b.board_id=p.board_id
 WHERE c.parent_comment_id IS NULL AND COALESCE(c.status,'ACTIVE')='ACTIVE' AND COALESCE(p.status,'ACTIVE')='ACTIVE' AND b.is_active
 UNION ALL SELECT c.* FROM comments c JOIN visible_comments parent ON parent.comment_id=c.parent_comment_id WHERE COALESCE(c.status,'ACTIVE')='ACTIVE'
), documents AS (
 SELECT 'INFO' kind,i.info_article_id::text id,i.title,COALESCE(i.content,'') content,'' context,
 COALESCE(i.publication_year::text,i.source_date::text,'') date,
 COALESCE(u.email='kora-bot@coala.invalid' AND (i.publication_year IS NULL OR i.publication_managed),false) managed,
 false reply,'' parent_id,'ACTIVE' state,COALESCE(i.image_url,'') image
 FROM info_articles i LEFT JOIN users u ON u.user_id=i.author_id
 UNION ALL SELECT 'POST',p.post_id::text,p.title,COALESCE(p.content,''),'',COALESCE(p.created_at::date::text,''),
 u.email='kora-bot@coala.invalid',false,'',CASE WHEN p.is_locked THEN 'LOCKED' ELSE 'ACTIVE' END,''
 FROM posts p JOIN users u ON u.user_id=p.user_id JOIN boards b ON b.board_id=p.board_id WHERE COALESCE(p.status,'ACTIVE')='ACTIVE' AND b.is_active
 UNION ALL SELECT 'COMMENT',c.comment_id::text,p.title,c.content,
 p.title||E'\n'||COALESCE(p.content,'')||CASE WHEN parent.comment_id IS NULL THEN '' ELSE E'\n상위 댓글: '||parent.content END,
 COALESCE(c.created_at::date::text,''),u.email='kora-bot@coala.invalid',
 u.email!='kora-bot@coala.invalid' AND NOT COALESCE(p.is_locked,false) AND COALESCE(b.category_key,'')!='notice'
 AND (c.content ~ '(코라|헤르메스|Hermes)' OR pu.email='kora-bot@coala.invalid' OR COALESCE(parent_user.email='kora-bot@coala.invalid',false)),
 p.post_id::text,CASE WHEN p.is_locked THEN 'LOCKED' ELSE 'ACTIVE' END,''
 FROM visible_comments c JOIN posts p ON p.post_id=c.post_id JOIN boards b ON b.board_id=p.board_id JOIN users u ON u.user_id=c.user_id
 JOIN users pu ON pu.user_id=p.user_id LEFT JOIN comments parent ON parent.comment_id=c.parent_comment_id LEFT JOIN users parent_user ON parent_user.user_id=parent.user_id
) SELECT COALESCE(json_agg(documents),'[]'::json) FROM documents;
"""
r=subprocess.run(['psql','-X','-A','-t','-c',query],env=env,capture_output=True,text=True,check=True)
rows=[]
for row in json.loads(r.stdout):
    values=[row[k] for k in ('kind','id','title','content','context','date')]+[str(row['managed']).lower(),str(row['reply']).lower(),row['parent_id'],row['state'],row['image']]
    digest=hashlib.sha256('\0'.join(values).encode()).hexdigest()
    urls=list(dict.fromkeys(re.findall(r'https://[^\s<>"\)]+',row['content']+'\n'+row['context'],re.I)))[:30]
    rows.append(dict(kind=row['kind'],targetId=row['id'],documentHash=digest,title=row['title'],content=row['content'],context=row['context'],sourceDate=row['date'],sourceUrls=urls,managed=row['managed'],replyEligible=row['reply'],parentId=row['parent_id'],status=row['state'],imageUrl=row['image']))
(OPS_DATA/'maintenance-snapshot.json').write_text(json.dumps({'version':1,'exportedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'documents':rows,'notice':'Read-only bootstrap; backend revalidates exact content before importing any review.'},ensure_ascii=False))
from collections import Counter
print(dict(Counter(r['kind'] for r in rows)))
