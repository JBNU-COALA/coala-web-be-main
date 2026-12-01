"""Model-independent contracts, source receipts and bounded model calls for Hermes maintenance."""
import hashlib
import html.parser
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urljoin, quote
from zoneinfo import ZoneInfo

ROOT = Path(os.getenv('DISCOVERY_ROOT', '/contest-data'))
STOP = threading.Event()
ISSUES = {'MISSING_SOURCE','UNSUPPORTED_CLAIM','STALE_NOTICE','BROKEN_MEDIA','SPAM','ABUSE','QUESTION','DUPLICATE','PROMPT_INJECTION','OTHER'}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def today():
    return datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()


def identity(document, date=None):
    return digest('\n'.join([document['kind'], document['targetId'], document['documentHash'], date or today()]))


def atomic(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary=path.with_name(path.name+'.'+str(threading.get_ident())+'.tmp')
    temporary.write_text(json.dumps(document,ensure_ascii=False,indent=2));temporary.chmod(0o644);temporary.replace(path)


def compact(value):
    return re.sub(r'\s+','',value)


def documents():
    source=json.loads((ROOT/'maintenance/snapshot.json').read_text())
    if source.get('version')!=1:raise ValueError('Unsupported snapshot version')
    return source['documents']


def model_name(provider):
    if provider == 'openai':
        return 'gpt-6.2-sol'
    # Retain the old CLI alias for persisted jobs created before provider/model separation.
    if provider in ('jpu', 'deepseek'):
        return os.getenv('HERMES_DISCOVERY_MODEL', '').strip() or 'auto'
    raise ValueError('Unsupported provider')


def call_model(system, item, provider, tokens=5000, timeout=180):
    model = model_name(provider)
    messages=[{'role':'system','content':system},{'role':'user','content':json.dumps(item,ensure_ascii=False)}]
    if provider=='openai':
        endpoint='http://openai-budget:8090/v1/responses';key=os.environ['HERMES_API_SERVER_KEY']
        payload={'model':model,'input':messages,'reasoning':{'effort':'low'},'max_output_tokens':tokens,'store':False,
                 'text':{'format':{'type':'json_object'}}}
    else:
        endpoint='https://share.jedutools.io/v1/llm/chat/completions';key=os.environ['JPU_API_KEY']
        payload={'model':model,'messages':messages,'max_tokens':tokens,'response_format':{'type':'json_object'}}
    request=urllib.request.Request(endpoint,data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(request,timeout=timeout) as response:result=json.load(response)
    except urllib.error.HTTPError as error:
        message=error.read(5000).decode(errors='replace')
        if 'budget exhausted' in message.lower():STOP.set()
        raise ValueError(f'Model HTTP {error.code}') from None
    if provider=='openai':
        if result.get('status')!='completed':raise ValueError('Incomplete model response')
        text='\n'.join(c.get('text','') for out in result.get('output',[]) for c in out.get('content',[]) if c.get('type')=='output_text')
    else:
        if result['choices'][0].get('finish_reason')!='stop':raise ValueError('Incomplete model response')
        text=result['choices'][0]['message'].get('content')
    if not isinstance(text,str) or not text.strip():raise ValueError('Empty model response')
    # JPU auto selects a currently available model; preserve that identity in receipts.
    actual_model = result.get('model')
    return json.loads(text),actual_model if isinstance(actual_model,str) and actual_model else model,result.get('usage')


class PageText(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.skip=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript','svg'):self.skip+=1
        if tag=='meta':
            values=dict(attrs)
            if values.get('name','').startswith(('citation_','DC.')):self.parts.append(values.get('content',''))
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript','svg'):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip and data.strip():self.parts.append(data.strip())


def fetch_public(url):
    """No cookies or credentials; pin every checked public address including redirects."""
    for _ in range(5):
        parsed=urlsplit(url)
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None,443):
            raise ValueError('Only public HTTPS sources are accepted')
        addresses=socket.getaddrinfo(parsed.hostname,443,type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):raise ValueError('Non-public source')
        connection=http.client.HTTPSConnection(parsed.hostname,timeout=20)
        raw=socket.create_connection((addresses[0][4][0],443),timeout=20)
        try:connection.sock=ssl.create_default_context().wrap_socket(raw,server_hostname=parsed.hostname)
        except Exception:raw.close();raise
        try:
            path=quote(parsed.path or '/',safe="/%:@!$&'()*+,;=-._~")
            if parsed.query:path+='?'+quote(parsed.query,safe='%=&/:?+,-._~')
            connection.request('GET',path,headers={'User-Agent':'COALA-Hermes-Public-Review/1.0','Accept-Encoding':'identity'})
            response=connection.getresponse()
            if response.status in (301,302,303,307,308):url=urljoin(url,response.getheader('Location',''));continue
            if response.status!=200:raise ValueError(f'HTTP {response.status}')
            if int(response.getheader('Content-Length') or 0)>5_000_000:raise ValueError('Source too large')
            data=response.read(5_000_001)
            if len(data)>5_000_000:raise ValueError('Source too large')
            if data.startswith(b'%PDF-') or b'\x00' in data[:1000]:raise ValueError('Source requires document extraction; retain link')
            charset=response.headers.get_content_charset() or 'utf-8'
            try:text=data.decode(charset,errors='replace')
            except LookupError:text=data.decode('utf-8',errors='replace')
            parser=PageText();parser.feed(text)
            return '\n'.join(parser.parts)[:24000]
        finally:connection.close()
    raise ValueError('Too many redirects')


SOURCE_LOCK=threading.Lock()


def source(url):
    path=ROOT/'maintenance/evidence'/(digest(url)+'.json')
    with SOURCE_LOCK:
        if path.exists():
            cached=json.loads(path.read_text())
            if time.time()-cached.get('capturedAt',0)<86400:return cached
        official=ROOT/'media/evidence'/(digest(url)+'.json')
        if official.exists():
            item=json.loads(official.read_text());parts=[item.get('rawOfficialPageText','')]
            for image in item.get('images',[]):
                ocr=ROOT/'media/ocr'/(image['sha256']+'.json')
                if ocr.exists():parts.append(json.loads(ocr.read_text()).get('text',''))
            text='\n'.join(parts)[:24000]
        else:text=fetch_public(url)
        result={'url':url,'text':text,'textHash':digest(text),'capturedAt':time.time()}
        atomic(path,result);return result


def validate(report, document, sources):
    if report.get('recommendation') not in {'KEEP','REVIEW','REPLY','CORRECT','ESCALATE'}:raise ValueError('Unknown recommendation')
    summary=report.get('summary')
    if not isinstance(summary,str) or not 3<=len(summary)<=1500:raise ValueError('Invalid summary')
    issues=report.get('issues')
    if not isinstance(issues,list) or len(issues)>12:raise ValueError('Invalid issues')
    if (report['recommendation']=='KEEP')!= (len(issues)==0):raise ValueError('Verdict and issues disagree')
    text='\n'.join(document.get(k,'') for k in ('title','content','context'))
    for issue in issues:
        if issue.get('type') not in ISSUES:raise ValueError('Unknown issue type')
        quote=issue.get('quote','');detail=issue.get('detail','')
        if not isinstance(quote,str) or not 1<=len(quote)<=150 or compact(quote) not in compact(text):raise ValueError('Invented issue quote')
        if not isinstance(detail,str) or not 3<=len(detail)<=700:raise ValueError('Invalid issue detail')
    evidence=report.get('evidence',[])
    if not isinstance(evidence,list) or len(evidence)>3:raise ValueError('Invalid evidence')
    known={s['url']:s for s in sources}
    for item in evidence:
        url=item.get('url','');quote=item.get('quote','')
        original=known.get(url,{}).get('text') if url else text
        if not isinstance(quote,str) or not 3<=len(quote)<=120 or len(quote.split())>12 or original is None or compact(quote) not in compact(original):
            raise ValueError('Invented evidence quote or source')
        item['textHash']=known[url]['textHash'] if url else digest(text)
    if report['recommendation']=='REPLY':
        if document['kind']!='COMMENT' or not isinstance(report.get('reply'),str) or not 5<=len(report['reply'])<=2000 or not evidence:
            raise ValueError('Reply lacks evidence or comment target')
        footer='\n\n근거:'+''.join('\n- “'+e['quote']+'”'+(' · [원문]('+e['url']+')' if e.get('url') else ' (이 글의 본문·댓글)') for e in evidence)
        if len('[코라 AI 답변]\n'+report['reply']+footer)>1000:raise ValueError('Reply including citations exceeds the 1000-character comment limit')
    if report['recommendation']=='CORRECT':
        patch=report.get('patch',{});before=patch.get('before','');after=patch.get('after','')
        if not document.get('managed') or document['kind'] not in ('INFO','POST') or not 8<=len(before)<=2500 or not 1<=len(after)<=2500 or document['content'].count(before)!=1 or not evidence:
            raise ValueError('Correction lacks exact owned span and evidence')
    for value in [report.get('reply',''),report.get('patch',{}).get('after','')]:
        if any(url not in set(document.get('sourceUrls',[])) | set(known) for url in re.findall(r'https?://[^\s<>"\)]+',value)):
            raise ValueError('Unverified link in proposed content')
        if re.search(r'(?i)<\s*(script|iframe|object|embed|style)\b|\son[a-z]+\s*=|javascript\s*:',value):raise ValueError('Unsafe proposed content')
    return report
