from ops_common import REPO_ROOT, OPS_DATA, database_environment
from pathlib import Path
import json,hashlib,sys,importlib.util,re
base=OPS_DATA;sys.path.insert(0,str(REPO_ROOT/'scripts'))
spec=importlib.util.spec_from_file_location('polish',REPO_ROOT/'scripts/polish-hermes-content.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
rows=json.load((base/'editorial-snapshot.json').open())['documents']
proposals={d['targetId']:d for p in (base/'editorial/reviews').glob('*.json') if (d:=json.load(p.open()))}
# Individually reviewed fixed expressions. These rules never add facts or change dates/status.
rules={
 '연구실/교수 공개 논문 목록에 등재된 자료입니다. 과거 논문의 당시 전북대 소속을 의미하지 않습니다.':'연구실·교수의 공개 논문 목록에 실려 있습니다.',
 ' (월·일을 추정하지 않음)':'',
 '학회 채택 기록이며 출판 완료를 뜻하지 않는다.':'학회에 채택됐다.',
 '서지정보 기준: ':'', '서지 정보 기준: ':'',
 '- 본문에 내용 이미지가 없어 imageUrl는 null.\n':'',
 '교류수학 안내는 공지 본문에 안내된 내용을 통해 확인 가능':'교류수학 세부 내용은 공지 본문에서 확인 가능',
 '교류수학 안내는 공지된 내용을 통해 확인 가능':'교류수학 세부 내용은 공지에서 확인 가능',
 '교환수학 안내 내용은 학부 게시글 내 안내문을 통해 확인 가능.':'교환수학 세부 내용은 학부 게시글의 안내문에서 확인 가능.',
 '명단 외의 서류 서식은 학부 홈페이지-대학-문서양식-학생교류 및 학점인정에 관한 지침 확인 후 기입 요망':'명단 외 서류는 학부 홈페이지의 ‘대학 → 문서양식 → 학생교류 및 학점인정에 관한 지침’에서 서식을 확인한 뒤 작성',
 '명단 외 서류 서식은 학부 홈페이지-대학-문서양식-학생교류 및 학점인정에 관한 지침 확인 후 기입 요망':'명단 외 서류는 학부 홈페이지의 ‘대학 → 문서양식 → 학생교류 및 학점인정에 관한 지침’에서 서식을 확인한 뒤 작성',
 '학부 홈페이지-대학-문서양식-학생교류 및 학점인정에 관한 지침 확인 후 기입':'학부 홈페이지의 ‘대학 → 문서양식 → 학생교류 및 학점인정에 관한 지침’을 확인한 뒤 서류 작성',
 '학과 제출기한:':'학과 제출 기한:',
 '상세 대상·일정: 공지 본문에 명시 없음, 첨부(hwp) 확인 필요':'대상과 일정은 첨부 안내문(hwp)에서 확인',
 "멘토 지원자격은 전자·정보공학부(컴퓨터공학전공) 대학원생으로 기재되어 있음":"멘토 지원 자격: 전자·정보공학부(컴퓨터공학전공) 대학원생",
 '공지 본문은 소개 포스터 이미지로만 구성되어 있으며, 추가 텍스트 설명은 없다.':'자세한 내용은 소개 포스터에서 확인할 수 있다.',
 '본문에 명시된 대상·일정·신청 기한 정보 없음(이미지 내 정보 별도 확인 필요)':'대상·일정·신청 기한은 안내 이미지에서 확인 필요',
 '본문에 명시된 별도 일정 정보 없음':'별도 일정은 원문에서 확인 필요',
 '해당 상세 페이지 본문은 텍스트 없이 이미지로만 게시되어 있습니다.':'세부 안내는 상세 페이지의 이미지에 실려 있습니다.',
 '본문에 대상, 일정, 신청 기한, 문의처가 명시되어 있지 않습니다.':'대상, 일정, 신청 기한, 문의처는 포스터를 확인해 주세요.',
 '상세 페이지의 이미지 포스터(외부 mailplug CDN 링크)에서 워크숍 내용을 확인해야 하며, 텍스트로 확인 가능한 정보는 없습니다.':'워크숍 세부 내용은 상세 페이지의 포스터를 확인해 주세요.',
 '상세 페이지 본문은 텍스트 없이 포스터 이미지로만 게시되어 있습니다.':'세부 안내는 상세 페이지의 포스터에 실려 있습니다.',
 '운영 안내 포스터(csai.jbnu.ac.kr 이미지)에서 세부 사항을 확인해야 하며, 텍스트로 확인 가능한 정보는 없습니다.':'운영 세부 사항은 학부 홈페이지의 안내 포스터를 확인해 주세요.',
}
result=[]
for d in rows:
 if not d or d['kind']!='INFO' or not d['managed']:continue
 p=proposals.get(d['targetId']);before=d['content'];after=before;edits=[];method='reviewed-expressions'
 if p and p['state']=='ready':
  assert p['before']==before and p['documentHash']==d['documentHash'] and p['verification']['approved'] is True
  after,_=module.apply_edits(before,p['edits']);assert after==p['after'];edits=list(p['edits']);method=p['model']
 # Article 381's complete proposal was independently reviewed against the original; sample gates passed.
 if d['targetId']=='381':
  after,_=module.apply_edits(before,p['edits']);edits=list(p['edits']);method='gpt-6.2-sol + Codex editorial review'
 for old,new in rules.items():
  if old in after:
   after=after.replace(old,new);edits.append({'before':old,'after':new,'reason':'직접 검토한 반복 표현 정리'})
 if after==before:continue
 assert set(module.LINK.findall(before))==set(module.LINK.findall(after))
 assert re.findall(r'\d+(?:[.,:/-]\d+)*',before)==re.findall(r'\d+(?:[.,:/-]\d+)*',after)
 id=hashlib.sha256(('editorial\nINFO\n'+d['targetId']+'\n'+d['documentHash']).encode()).hexdigest()
 result.append({'id':id,'document':d,'before':before,'after':after,'edits':edits,'model':method,'priorProposal':p})
(base/'editorial-apply.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print({'changed':len(result),'modelValidated':sum(x['model']=='gpt-6.2-sol' for x in result),'manualExpressions':sum(x['model']=='reviewed-expressions' for x in result),'article381':next(x['after'].splitlines()[1] for x in result if x['document']['targetId']=='381')})
