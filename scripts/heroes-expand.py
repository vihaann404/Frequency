"""Curated roster importer. Run heroes-optimize.mjs after all downloads succeed."""
import concurrent.futures, hashlib, html, json, re, time, unicodedata, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT/'public/assets/heroes'
DATA=ROOT/'data/heroes.json'
FRANCHISES=json.loads(DATA.read_text(encoding='utf-8'))
CATALOG={x['id']:x for x in json.loads((ROOT/'scripts/heroes-superheroes-cache.json').read_text(encoding='utf-8'))}
SW={x['id']:x for x in json.loads((ROOT/'scripts/heroes-starwars-cache.json').read_text(encoding='utf-8'))}
DRAFT=ROOT/'scripts/heroes-expanded-draft.json'
CACHED={c['id']:c for f in json.loads(DRAFT.read_text(encoding='utf-8')) for c in f['characters']} if DRAFT.exists() else {}
OVERRIDE_PATH=ROOT/'scripts/heroes-image-overrides.json'
OVERRIDES=json.loads(OVERRIDE_PATH.read_text(encoding='utf-8')) if OVERRIDE_PATH.exists() else {}
LEGACY={
 'marvel':{620:'marvel-spider-man',346:'marvel-iron-man',149:'marvel-captain-america',659:'marvel-thor',107:'marvel-black-widow',414:'marvel-loki'},
 'dc':{70:'dc-batman',644:'dc-superman',720:'dc-wonder-woman',265:'dc-the-flash',370:'dc-the-joker',309:'dc-harley-quinn'},
}

def slug(value):
    value=unicodedata.normalize('NFKD',value).encode('ascii','ignore').decode().lower()
    return re.sub('[^a-z0-9]+','-',value).strip('-')

def fetch(url):
    for attempt in range(3):
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(request,timeout=35) as r: return r.read()
        except Exception:
            if attempt==2: raise
            time.sleep(.5)

def download(url,identifier):
    for ext in ['.jpg','.png','.webp']:
        path=ASSETS/(identifier+'-expanded'+ext)
        if path.exists():return '/assets/heroes/'+path.name
    data=fetch(url)
    if data[:2]==b'\xff\xd8':ext='.jpg'
    elif data.startswith(b'\x89PNG'):ext='.png'
    elif data[:4]==b'RIFF' and data[8:12]==b'WEBP':ext='.webp'
    else:raise ValueError('Not a supported image: '+url)
    assert len(data)>1000,(identifier,len(data))
    path=ASSETS/(identifier+'-expanded'+ext);path.write_bytes(data)
    return '/assets/heroes/'+path.name

def og(url):
    page=fetch(url).decode()
    m=re.search(r'<meta[^>]*property="og:image"[^>]*content="([^"]+)"',page)
    if not m:raise ValueError('No image '+url)
    image=html.unescape(m[1])
    if 'lumiere-a.akamaihd.net' in image:image=image.split('?')[0]+'?width=800'
    return image

def rows(name):
    path=ROOT/('scripts/heroes-roster-'+name+'.txt')
    return [line.split('|',3) for line in path.read_text(encoding='utf-8').splitlines() if line and not line.startswith('#')]

def comic_character(group,row):
    number,name,section,description=row;number=int(number)
    item=CATALOG[number]
    identifier=LEGACY[group].get(number,group+'-'+slug(name))
    old=next((c for f in FRANCHISES if f['id']==group for c in f['characters'] if c['id']==identifier),None)
    override=OVERRIDES.get(identifier,{})
    image_url=override.get('url',item['images']['lg'])
    source_url=override.get('sourceUrl','https://akabab.github.io/superhero-api/api/id/'+str(number)+'.json')
    keep_old=old and (identifier!='dc-the-flash' or old.get('imageSourceUrl')==image_url)
    image=old['image'] if keep_old else download(image_url,identifier)
    return {'id':identifier,'name':name,'image':image,'description':description,'franchise':'Marvel' if group=='marvel' else 'DC','section':section,'sourceUrl':source_url,'imageSourceUrl':old.get('imageSourceUrl',image_url) if keep_old else image_url,'catalogueIdentity':item['biography']['fullName']}

def sw_character(row):
    key,name,section,description=row
    identifier='star-wars-'+slug(name)
    old=next((c for f in FRANCHISES if f['id']=='star-wars' for c in f['characters'] if c['name']==name),None)
    if old:return {**old,'section':section,'description':description}
    if identifier in CACHED:
        return {**CACHED[identifier],'section':section,'description':description}
    if key.isdigit():
        item=SW[int(key)];source=item['wiki'].replace('http:','https:').replace('starwars.wikia.com','starwars.fandom.com');image_url=item['image']
        try:image=download(image_url,identifier)
        except Exception:
            source='https://www.starwars.com/databank/'+slug(name);image_url=og(source);image=download(image_url,identifier)
    else:
        source='https://www.starwars.com/databank/'+key;image_url=og(source);image=download(image_url,identifier)
    return {'id':identifier,'name':name,'image':image,'description':description,'franchise':'Star Wars','section':section,'sourceUrl':source,'imageSourceUrl':image_url}

def custom_character(item):
    item=dict(item);image_url=item.pop('directImage',None)
    if not image_url:image_url=og(item['sourceUrl'])
    item['image']=download(image_url,item['id']);item['imageSourceUrl']=image_url
    return item

failures=[]
def safe(fn,args):
    try:return fn(*args)
    except Exception as e:
        failures.append({'item':str(args)[:180],'error':str(e)})
        print('FAILED',str(args)[:100],str(e),flush=True);return None

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for group in ['marvel','dc']:
        result=list(pool.map(lambda row:safe(comic_character,(group,row)),rows(group)))
        next(f for f in FRANCHISES if f['id']==group)['characters']=[x for x in result if x]
        print(group,'complete',len([x for x in result if x]),flush=True)
    swpath=ROOT/'scripts/heroes-roster-star-wars.txt'
    if swpath.exists():
        result=list(pool.map(lambda row:safe(sw_character,(row,)),rows('star-wars')))
        next(f for f in FRANCHISES if f['id']=='star-wars')['characters']=[x for x in result if x]
        print('star-wars complete',len([x for x in result if x]),flush=True)
    extra=ROOT/'scripts/heroes-roster-extra.json'
    if extra.exists():
        result=list(pool.map(lambda item:safe(custom_character,(item,)),json.loads(extra.read_text(encoding='utf-8'))))
        for item in result:
            if item:next(f for f in FRANCHISES if f['name']==item['franchise'])['characters'].append(item)

for f in FRANCHISES:
    ids=[c['id'] for c in f['characters']]
    assert len(ids)==len(set(ids)),f['id']
    print(f['id'],len(ids),flush=True)
(ROOT/'scripts/heroes-expanded-draft.json').write_text(json.dumps(FRANCHISES,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'scripts/heroes-download-failures.json').write_text(json.dumps(failures,indent=2)+'\n',encoding='utf-8')
print('Failures',len(failures),'Draft saved; validate/optimise before updating data/heroes.json.',flush=True)
