"""Fetch official public media, validate bytes, and archive immutable objects in private S3.

The model never receives S3 credentials. Durable SQLite jobs resume after restarts.
All downloaded network connections pin a checked public IP and verify TLS against the original host.
"""
import hashlib
import math
import functools
import unicodedata
import html
import http.client
import io
import ipaddress
import json
import os
import re
import socket
import shutil
import sqlite3
import ssl
import time
import threading
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from urllib.parse import quote, urljoin, urlsplit

import boto3
from botocore.config import Config
from bs4 import BeautifulSoup
from PIL import Image, ImageOps
import pyvips

ROOT = Path(os.getenv('DISCOVERY_ROOT', '/contest-data'))
STATE = ROOT / 'media'
MAX_BYTES = 30_000_000
MAX_TOTAL = int(os.getenv('MEDIA_MAX_BYTES', '2000000000'))
Image.MAX_IMAGE_PIXELS = 160_000_000
pyvips.cache_set_max_mem(16_000_000)
pyvips.cache_set_max(0)
pyvips.block_untrusted_set(True)
LICENSE = re.compile(r'https?://creativecommons\.org/(?:licenses/(?:by|by-sa)/[\d.]+|publicdomain/zero/[\d.]+)/?', re.I)
OBJECT_LOCK = threading.Lock()
NORMALIZER = ThreadPoolExecutor(max_workers=1)
TRACE = threading.local()
MEDIA_POLICY = 2


def event(stage, **fields):
    if hasattr(TRACE, 'events') and len(TRACE.events)<80:
        TRACE.events.append(dict(stage=stage, at=time.time(), **fields))


def atomic_json(path, value):
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2))
    temporary.chmod(0o644);temporary.replace(path)


def image_candidates(soup, page_url, explicit=None, notice=False):
    """Prefer the supplied poster and article body; exclude page chrome and social logos."""
    body=soup.select_one('.artclView, .view-con, .artclViewBody, article, [itemprop="articleBody"], .entry-content, .post-content')
    candidates=[]
    def add(value, origin):
        if not value or not isinstance(value,str):return
        url=urljoin(page_url,html.unescape(value.strip()))
        if url.startswith('http://') and urlsplit(url).hostname==urlsplit(page_url).hostname:
            url='https://'+url[7:]
        if not url.startswith('https://'):return
        if re.search(r'(?:logo|favicon|sprite|tracking|/icons?/|spacer|blank\.(?:gif|png))',url,re.I):return
        if url not in {x['url'] for x in candidates}:candidates.append({'url':url,'origin':origin})
    add(explicit,'explicit')
    if body:
        for element in body.select('img, picture source, a[href]'):
            if element.name=='a':
                if re.search(r'\.(?:png|jpe?g|webp)(?:[?#]|$)',element.get('href',''),re.I):add(element['href'],'body-attachment')
                continue
            if re.search(r'logo|icon|avatar|profile|tracker',element.get('alt',''),re.I):continue
            # Lazy-loaded full image takes precedence over a transparent placeholder.
            for attribute in ('data-original','data-src','data-lazy-src'):
                add(element.get(attribute),'body-lazy')
            srcset=element.get('data-srcset') or element.get('srcset','')
            variants=[]
            for candidate in srcset.split(','):
                parts=candidate.strip().split()
                if parts:
                    try:weight=float(re.sub(r'[wx]$','',parts[-1])) if len(parts)>1 else 1
                    except ValueError:weight=1
                    variants.append((weight,parts[0]))
            if variants:add(max(variants)[1],'body-srcset')
            if not any(element.get(a) for a in ('data-original','data-src','data-lazy-src')) and not variants:
                add(element.get('src'),'body-img')
    # OG is a last resort, and never used for a department notice's content.
    if not candidates and not notice:
        for meta in soup.select('meta[property="og:image"], meta[name="twitter:image"]'):
            add(meta.get('content'),'social-fallback')
    return candidates[:10]


def public_target(url):
    u = urlsplit(url)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.port not in (None, 443):
        raise ValueError('Only public HTTPS sources are accepted')
    addresses = socket.getaddrinfo(u.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):
        raise ValueError('Non-public source address')
    return u, addresses[0][4][0]


def fetch(url, limit=MAX_BYTES):
    for _ in range(6):
        u, address = public_target(url)
        connection = http.client.HTTPSConnection(u.hostname, timeout=30)
        raw = socket.create_connection((address, 443), timeout=30)
        try:connection.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=u.hostname)
        except Exception:
            raw.close();raise
        path = quote(u.path or '/', safe="/%:@!$&'()*+,;=-._~")
        if u.query:
            path += '?' + quote(u.query, safe="%=&/:?+,-._~")
        try:
            connection.request('GET', path, headers={'User-Agent': 'COALA-Public-Research-Archive/1.0', 'Accept-Encoding': 'identity'})
            response = connection.getresponse()
            event('fetch',url=url,status=response.status)
            if response.status in (301, 302, 303, 307, 308):
                url = urljoin(url, response.getheader('Location', ''))
                continue
            if response.status != 200:
                raise ValueError(f'Source returned HTTP {response.status}')
            if int(response.getheader('Content-Length') or 0) > limit:
                raise ValueError('Source exceeds size limit')
            data = response.read(limit + 1)
            if len(data) > limit:
                raise ValueError('Source exceeds size limit')
            event('download',url=url,bytes=len(data),contentType=response.getheader('Content-Type',''))
            return url, response.getheader('Content-Type', '').split(';')[0], data
        finally:
            connection.close()
    raise ValueError('Too many redirects')


def transient(error):
    return isinstance(error, (OSError, TimeoutError)) or bool(re.search(r'HTTP (429|5[0-9]{2})', str(error)))


@functools.lru_cache(maxsize=8)
def paper_page(url):
    return fetch(url, 5_000_000)


def title_key(value):
    return ''.join(c for c in unicodedata.normalize('NFKC', value).lower() if c.isalnum())


def normalize(data, is_pdf=False):
    if is_pdf:
        if not data.startswith(b'%PDF-'):
            raise ValueError('Downloaded document is not a PDF')
        return data, 'pdf', 'application/pdf'
    with Image.open(io.BytesIO(data)) as source:
        if source.width * source.height > 160_000_000:raise ValueError('Image pixel limit exceeded')
        if source.format not in ('JPEG','PNG','WEBP','GIF'):raise ValueError('Unsupported raster format')
        source.verify()
    with Image.open(io.BytesIO(data)) as source:
        if source.width < 180 or source.height < 100:
            raise ValueError('Decorative image excluded')
        if source.width * source.height > 8_000_000 or max(source.size)>8000:
            # Demand-driven decoding bounds working memory for tall PNGs and large posters.
            scale=max(1,source.width/3000,source.height/40000,math.sqrt(source.width*source.height/24_000_000))
            normalized=pyvips.Image.new_from_buffer(data,'',access='sequential',fail_on='error').thumbnail_image(
                max(1,int(source.width/scale)),height=max(1,int(source.height/scale)),size='down')
            return normalized.write_to_buffer('.jpg',Q=90,strip=True),'jpg','image/jpeg'
        image = ImageOps.exif_transpose(source).convert('RGB')
        image.thumbnail((3000, 40000))
        result = io.BytesIO()
        image.save(result, 'JPEG', quality=90, optimize=True)
        return result.getvalue(), 'jpg', 'image/jpeg'


def normalize_safely(data, is_pdf=False):
    if is_pdf:
        return normalize(data, True)
    # Native decoders can abort or retain large allocations. One bounded child per
    # image prevents a malformed poster from killing the durable job coordinator.
    try:
        result = subprocess.run([sys.executable, str(Path(__file__).with_name('normalize_image.py'))],
                                input=data, capture_output=True, timeout=90,
                                env=dict(os.environ, VIPS_CONCURRENCY='1', MALLOC_ARENA_MAX='2'))
    except subprocess.TimeoutExpired as error:
        raise ValueError('Image conversion exceeded time limit') from error
    if result.returncode:
        raise ValueError('Image conversion exceeded resource limits or image is invalid')
    if not result.stdout.startswith(b'\xff\xd8\xff'):
        raise ValueError('Image converter returned invalid JPEG')
    return result.stdout, 'jpg', 'image/jpeg'


def initialize():
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / 'evidence').mkdir(exist_ok=True)
    (STATE / 'ocr-input').mkdir(exist_ok=True)
    (STATE / 'traces').mkdir(exist_ok=True)
    db = sqlite3.connect(STATE / 'catalog.sqlite', timeout=30)
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,payload TEXT,state TEXT,attempts INTEGER DEFAULT 0,next_attempt REAL DEFAULT 0,error TEXT,updated REAL)')
    db.execute('CREATE TABLE IF NOT EXISTS objects(sha TEXT PRIMARY KEY,size INTEGER,metadata TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS results(id TEXT PRIMARY KEY,document TEXT)')
    return db


def enqueue(db):
    documents = []
    for path in sorted(ROOT.glob('*notice-inventory*.json')):
        try:
            documents += [dict(kind='notice', mediaPolicyVersion=MEDIA_POLICY, **item) for item in json.loads(path.read_text()).get('notices', [])]
        except (OSError, ValueError):
            continue
    for path in (ROOT / 'research').glob('*.json'):
        try:
            data = json.loads(path.read_text())
            for paper in data['papers']:
                documents.append(dict(kind='paper', registryPolicyVersion=2, labName=data['labName'], **paper))
        except (OSError, ValueError, KeyError):
            continue
    references=ROOT/'agent-references.json'
    if references.exists():
        try:
            documents += [dict(kind='paper',registryPolicyVersion=2,labName='Hermes harness references',**p)
                          for p in json.loads(references.read_text()).get('papers',[])]
        except (OSError,ValueError,KeyError):pass
    published = ROOT/'published-index.json'
    if published.exists():
        try:
            for item in json.loads(published.read_text()).get('articles',[]):
                if not item.get('automated'):continue
                urls = item.get('urls',[])
                if item.get('category')=='news':
                    official=next((u for u in urls if re.fullmatch(r'https://csai\.jbnu\.ac\.kr/bbs/csai/\d+/\d+/artclView\.do',u)),None)
                    if official and item.get('tag') and not any(d.get('kind')=='notice' and d['sourceUrl']==official for d in documents):
                        documents.append(dict(kind='notice',mediaPolicyVersion=MEDIA_POLICY,title=item['title'],tag=item['tag'],
                                              sourceUrl=official,sourceDate=item['sourceDate']))
                    continue
                if item.get('category') not in ('contest','resource','lab'):continue
                source=item.get('sourceUrl')
                if not source:continue
                original_image=item.get('imageUrl')
                if original_image and original_image.startswith(('/media/','/api/')):original_image=None
                documents.append(dict(kind='article', mediaPolicyVersion=MEDIA_POLICY, articleId=item['id'], title=item['title'],
                                      sourceUrl=source, sourceDate=item['sourceDate'], imageUrl=original_image))
        except (OSError,ValueError,KeyError):pass
    unique = {}
    for item in documents:
        identity = ('article:'+str(item['articleId'])) if item['kind']=='article' else item['sourceUrl'] if item['kind']=='notice' else item['labName'] + '\n' + item['title'] + '\n' + str(item['year'])
        unique[identity] = item
    for identity, item in unique.items():
        key = hashlib.sha256(identity.encode()).hexdigest()
        payload = json.dumps(item, ensure_ascii=False, sort_keys=True)
        old = db.execute('SELECT payload FROM jobs WHERE id=?', (key,)).fetchone()
        if not old:
            db.execute('INSERT INTO jobs(id,payload,state,updated) VALUES(?,?,?,?)', (key,payload,'pending',time.time()))
        elif old[0] != payload:
            db.execute("UPDATE jobs SET payload=?,state='pending',attempts=0,next_attempt=0 WHERE id=?", (payload,key))
    recent=(datetime.now(ZoneInfo('Asia/Seoul')).date()-timedelta(days=14)).isoformat()
    db.execute("UPDATE jobs SET state='pending',attempts=0,next_attempt=0 WHERE state='complete' AND updated<? AND json_extract(payload,'$.kind')='notice' AND json_extract(payload,'$.sourceDate')>=?",
               (time.time()-86400,recent))
    db.commit()


def s3_client():
    return boto3.client('s3', endpoint_url=os.environ['APP_S3_ENDPOINT'], region_name=os.getenv('APP_S3_REGION','garage'),
                        aws_access_key_id=os.environ['APP_S3_ACCESS_KEY'], aws_secret_access_key=os.environ['APP_S3_SECRET_KEY'],
                        config=Config(s3={'addressing_style':'path'}, retries={'max_attempts':2}, connect_timeout=5, read_timeout=30,
                                      request_checksum_calculation='when_required', response_checksum_validation='when_required'))


def save_object(db, client, url, data, is_pdf=False, license_url=None):
    payload, ext, mime = NORMALIZER.submit(normalize_safely, data, is_pdf).result()
    digest = hashlib.sha256(payload).hexdigest()
    key = f'objects/{digest[:2]}/{digest}.{ext}'
    asset = {'objectKey':key,'sha256':digest,'extension':ext,'contentType':mime,'size':len(payload),
             'originalName':('paper-' if is_pdf else 'notice-') + digest[:16] + '.' + ext,
             'sourceUrl':url,'license':license_url,'redistributionAllowed':bool(not is_pdf or license_url)}
    with OBJECT_LOCK:
        if not db.execute('SELECT 1 FROM objects WHERE sha=?',(digest,)).fetchone():
            used = db.execute('SELECT COALESCE(SUM(size),0) FROM objects').fetchone()[0]
            if used + len(payload) > MAX_TOTAL or shutil.disk_usage(STATE).free < 1_000_000_000:
                raise ValueError('Local archive byte budget reached')
            client.put_object(Bucket=os.getenv('APP_S3_BUCKET','coala-collected'), Key=key, Body=payload,
                              ContentType=mime, Metadata={'sha256':digest})
            stored=client.head_object(Bucket=os.getenv('APP_S3_BUCKET','coala-collected'),Key=key)
            if stored['ContentLength']!=len(payload) or stored.get('Metadata',{}).get('sha256')!=digest:
                raise ValueError('Object-store receipt does not match uploaded bytes')
            db.execute('INSERT INTO objects VALUES(?,?,?)',(digest,len(payload),json.dumps(asset,ensure_ascii=False)))
            db.commit()
    event('object_stored',objectKey=key,sha256=digest,bytes=len(payload))
    if not is_pdf:
        image_path = STATE / 'ocr-input' / (digest + '.jpg')
        if not image_path.exists():
            image_path.write_bytes(payload)
    return asset


def registered_pdf(db, client, item):
    """Use publisher-deposited DOI metadata only when title, version and open license agree."""
    doi = item.get('doi') or ''
    if doi and not re.fullmatch(r'10\.\d{4,9}/[^\s<>]+',doi):return None
    if doi:
        evidence = 'https://api.crossref.org/works/' + quote(doi,safe='/')
        _,_,raw=fetch(evidence,2_000_000)
        record=json.loads(raw)['message']
    else:
        if len(title_key(item['title']))<25 or not item.get('authors'):return None
        evidence='https://api.crossref.org/works?rows=3&query.title='+quote(item['title'],safe='')
        _,_,raw=fetch(evidence,2_000_000)
        candidates=[]
        for row in json.loads(raw)['message'].get('items',[]):
            if not row.get('title') or title_key(row['title'][0])!=title_key(item['title']):continue
            years={row.get(field,{}).get('date-parts',[[None]])[0][0] for field in ('issued','published','published-print','published-online')}
            if item['year'] not in years:continue
            authors=[title_key(a) for a in item['authors']]
            matched=False
            for author in row.get('author',[]):
                family=title_key(author.get('family',''));given=title_key(author.get('given',''))
                if len(family)<3 or not given:continue
                if any(a.endswith(family) and a.startswith(given[0]) for a in authors):matched=True
            if matched:candidates.append(row)
        if len(candidates)!=1:return None
        record=candidates[0]
        evidence='https://api.crossref.org/works/'+quote(record['DOI'],safe='/')
    if not record.get('title') or title_key(record['title'][0]) != title_key(item['title']):return None
    for link in record.get('link',[]):
        url=link.get('URL','')
        if not (link.get('content-type')=='application/pdf' or '.pdf' in url or url.endswith('/pdf')):continue
        for license in record.get('license',[]):
            allowed=LICENSE.match(license.get('URL',''))
            if not allowed or license.get('content-version')!=link.get('content-version'):continue
            if license.get('start',{}).get('timestamp',0)>time.time()*1000:continue
            url=url.replace('http://','https://',1)
            resolved,_,data=fetch(url)
            asset=save_object(db,client,resolved,data,True,allowed.group())
            asset['licenseEvidenceUrl']=evidence
            return asset
    return None



def repository_pdf(db, client, item):
    """Locate another public PDF mirror; publisher metadata remains the license authority."""
    doi = item.get('doi') or ''
    if not re.fullmatch(r'10\.\d{4,9}/[^\s<>]+', doi):
        return None
    evidence = 'https://api.crossref.org/works/' + quote(doi, safe='/')
    _, _, raw = fetch(evidence, 2_000_000)
    record = json.loads(raw)['message']
    if not record.get('title') or title_key(record['title'][0]) != title_key(item['title']):
        return None
    licenses = [LICENSE.match(row.get('URL', '')) for row in record.get('license', [])
                if row.get('content-version') == 'vor' and row.get('start', {}).get('timestamp', 0) <= time.time()*1000]
    license_url = next((match.group() for match in licenses if match), None)
    if not license_url:
        return None
    location_url = 'https://api.openalex.org/works/https://doi.org/' + quote(doi, safe='/')
    _, _, raw = fetch(location_url, 3_000_000)
    work = json.loads(raw)
    if title_key(work.get('title', '')) != title_key(item['title']) or (work.get('doi') or '').lower() != 'https://doi.org/' + doi.lower():
        return None
    candidates = list(dict.fromkeys(row['pdf_url'] for row in work.get('locations', [])
        if row.get('pdf_url') and row.get('is_oa') and row.get('version') == 'publishedVersion'
        and row.get('license') in ('cc-by', 'cc-by-sa', 'cc0')))
    # The publisher's document CDN remains reachable when its article HTML returns a challenge.
    # Derive only from registered journal/volume/article metadata, then verify the PDF itself.
    journal = (record.get('container-title') or [''])[0].lower()
    volume, number = str(record.get('volume') or ''), str(record.get('article-number') or record.get('page') or '')
    if doi.startswith('10.3390/') and journal in ('sensors', 'electronics', 'applied sciences') and volume.isdigit() and number.isdigit():
        journal = {'applied sciences': 'applsci'}.get(journal, journal)
        stem = journal + '-' + volume.zfill(2) + '-' + number.zfill(5)
        candidates.append('https://mdpi-res.com/d_attachment/' + journal + '/' + stem + '/article_deploy/' + stem + '.pdf')
    for url in candidates[:5]:
        try:
            resolved, _, data = fetch(url.replace('http://', 'https://', 1))
            if urlsplit(url).hostname == 'mdpi-res.com':
                if not data.startswith(b'%PDF-'):
                    continue
                extracted = subprocess.run(['pdftotext', '-f', '1', '-l', '2', '-', '-'], input=data,
                                           capture_output=True, timeout=20)
                text = extracted.stdout.decode('utf-8', errors='replace')
                if extracted.returncode or doi.lower() not in text.lower() or title_key(item['title']) not in title_key(text):
                    continue
            asset = save_object(db, client, resolved, data, True, license_url)
            asset['licenseEvidenceUrl'] = evidence
            asset['discoveryUrl'] = location_url
            return asset
        except Exception:
            continue
    return None


def collect(db, client, key, item):
    assets, gaps = [], []
    result = {'sourceUrl':item['sourceUrl'],'assets':assets,'gaps':gaps}
    if item['kind'] == 'article':
        result.update(articleId=item['articleId'],articleTitle=item['title'])
        image_url = item.get('imageUrl') or ''
        # Once attached locally, never fetch our own download URL again.
        if image_url.startswith('/media/') or image_url.startswith('/api/'):image_url=''
        url, _, data = fetch(item['sourceUrl'],5_000_000)
        soup = BeautifulSoup(data,'html.parser')
        for candidate in image_candidates(soup,url,image_url):
            image_url=candidate['url']
            try:
                resolved,_,raw=fetch(image_url,12_000_000)
                asset=save_object(db,client,resolved,raw)
                asset['discoveredVia']=candidate['origin']
                if asset['sha256'] not in {a['sha256'] for a in assets}:assets.append(asset)
            except Exception as error:
                if transient(error):raise
                gaps.append({'url':image_url,'reason':str(error)[:150]})
    elif item['kind'] == 'notice':
        url, _, data = fetch(item['sourceUrl'], 5_000_000)
        soup = BeautifulSoup(data, 'html.parser')
        body = soup.select_one('.artclView') or soup.select_one('.view-con') or soup.select_one('.artclViewBody')
        if body is None:
            raise ValueError('Official notice body selector not found')
        for element in body.select('script,style'):
            element.decompose()
        evidence = dict(item, rawOfficialPageText=body.get_text('\n',strip=True)[:40000], images=[])
        for candidate in image_candidates(soup,url,notice=True):
            original=candidate['url']
            try:
                resolved, _, raw = fetch(original, 12_000_000)
                asset = save_object(db,client,resolved,raw)
                asset['discoveredVia']=candidate['origin']
                if asset['sha256'] not in {a['sha256'] for a in assets}:
                    assets.append(asset)
                    evidence['images'].append({'sha256':asset['sha256'],'path':str(STATE/'ocr-input'/(asset['sha256']+'.jpg'))})
            except Exception as error:
                if transient(error):raise
                gaps.append({'url':original,'reason':str(error)[:150]})
        temporary = STATE/'evidence'/(key+'.tmp')
        temporary.write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
        temporary.replace(STATE/'evidence'/(key+'.json'))
    else:
        result.update(paperTitle=item['title'], publicationYear=item['year'], labName=item['labName'])
        candidate = item.get('openAccessUrl') or item['sourceUrl']
        try:
            resolved, mime, data = paper_page(candidate)
            if data.startswith(b'%PDF-'):
                raise ValueError('A separate publication page with matching title and license is required; retain PDF source link')
            soup = BeautifulSoup(data,'html.parser')
            citation = soup.find('meta',attrs={'name':re.compile('^citation_title$',re.I)})
            if not citation or title_key(citation.get('content','')) != title_key(item['title']):
                raise ValueError('Dedicated publication title could not be verified; retain source link')
            discovered = LICENSE.search(html.unescape(data.decode('utf-8',errors='replace')))
            license_url = discovered.group() if discovered else None
            meta = soup.find('meta',attrs={'name':'citation_pdf_url'})
            link = soup.select_one('a[href$=".pdf"], a[href*="/pdf/"]')
            pdf_url = meta.get('content') if meta else link.get('href') if link else None
            if not pdf_url or not license_url:
                raise ValueError('Public PDF with verified redistribution license not found; retain source link')
            resolved, mime, data = fetch(urljoin(resolved,pdf_url))
            assets.append(save_object(db,client,resolved,data,True,license_url))
        except Exception as error:
            fallback_error = None
            try:
                registered = registered_pdf(db,client,item)
                if registered:
                    assets.append(registered)
                    return result
            except Exception as failure:
                fallback_error = failure
            try:
                mirrored = repository_pdf(db, client, item)
                if mirrored:
                    assets.append(mirrored)
                    return result
            except Exception:
                pass
            if transient(error):raise
            if fallback_error and transient(fallback_error):raise fallback_error
            gaps.append({'url':candidate,'reason':str(error)[:150]})
    return result


def publish(db):
    rows = [json.loads(row[0]) for row in db.execute('SELECT document FROM results ORDER BY id')]
    temp = STATE / 'manifest.tmp'
    temp.write_text(json.dumps({'generatedAt':time.time(),'items':rows},ensure_ascii=False))
    temp.chmod(0o644)
    temp.replace(STATE/'manifest.json')
    publish_notice_context(db)
    stats = {'jobs':dict(db.execute('SELECT state,COUNT(*) FROM jobs GROUP BY state').fetchall()),
             'objects':db.execute('SELECT COUNT(*),COALESCE(SUM(size),0) FROM objects').fetchone(),'updatedAt':time.time()}
    (STATE/'status.json').write_text(json.dumps(stats))
    print(json.dumps(stats),flush=True)


def publish_notice_context(db):
    """Small file index lets Hermes read visual evidence without shell access or guessing hashes."""
    cutoff=(datetime.now(ZoneInfo('Asia/Seoul')).date()-timedelta(days=14)).isoformat()
    index=[];folder=STATE/'context';folder.mkdir(exist_ok=True)
    for key,payload in db.execute("SELECT id,payload FROM jobs WHERE json_extract(payload,'$.kind')='notice' AND json_extract(payload,'$.sourceDate')>=?",(cutoff,)):
        evidence=STATE/'evidence'/(key+'.json')
        if not evidence.exists():continue
        try:
            source=json.loads(evidence.read_text());texts=[];pending=0
            for image in source.get('images',[]):
                ocr=STATE/'ocr'/(image['sha256']+'.json')
                if ocr.exists():texts.append({'sha256':image['sha256'],**json.loads(ocr.read_text())})
                else:pending+=1
            context={k:source[k] for k in ('title','sourceDate','sourceUrl','tag')}
            context.update(rawOfficialPageText=source.get('rawOfficialPageText',''),posters=texts,pendingOcr=pending)
            path=folder/(key+'.json');serialized=json.dumps(context,ensure_ascii=False,indent=2)
            if not path.exists() or path.read_text()!=serialized:atomic_json(path,context)
            index.append({k:context[k] for k in ('title','sourceDate','sourceUrl','tag')}|{'contextPath':str(path),'pendingOcr':pending})
        except (OSError,ValueError,KeyError):continue
    atomic_json(STATE/'notice-context-index.json',{'notices':sorted(index,key=lambda n:n['sourceDate'],reverse=True)})


def main():
    db, client = initialize(), s3_client()
    def process(row):
        local = sqlite3.connect(STATE/'catalog.sqlite',timeout=30)
        key,payload,attempts = row
        TRACE.events=[]
        event('start',attempt=attempts+1)
        try:
            result = collect(local,client,key,json.loads(payload))
            event('complete',assets=len(result['assets']),gaps=len(result['gaps']))
            local.execute('INSERT OR REPLACE INTO results VALUES(?,?)',(key,json.dumps(result,ensure_ascii=False)))
            local.execute("UPDATE jobs SET state='complete',error=NULL,updated=? WHERE id=?",(time.time(),key))
        except Exception as error:
            event('failure',error=type(error).__name__,message=str(error)[:200])
            # Five transient attempts per day; permanent failures remain visible for review.
            delay=86400 if attempts>=4 else min(3600,30*2**attempts)
            local.execute("UPDATE jobs SET state=?,attempts=?,next_attempt=?,error=?,updated=? WHERE id=?",
                          ('retry' if transient(error) else 'failed',0 if attempts>=4 else attempts+1,
                           time.time()+delay,f'{type(error).__name__}: {error}'[:200],time.time(),key))
        local.commit()
        local.close()
        atomic_json(STATE/'traces'/(key+'.json'),{'sourceKey':key,'events':TRACE.events})
        time.sleep(0.5)
    while True:
        enqueue(db)
        pending = db.execute("SELECT id,payload,attempts FROM jobs WHERE state IN ('pending','retry') AND next_attempt<=? ORDER BY (json_extract(payload,'$.kind')='paper') DESC, json_extract(payload,'$.sourceDate') DESC LIMIT 30",(time.time(),)).fetchall()
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(process,pending))
        publish(db)
        time.sleep(5 if pending else 60)


if __name__ == '__main__':
    main()
