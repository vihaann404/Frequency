"""Add credited Suits guest roles and the La Casa de Papel / Money Heist roster."""
import concurrent.futures, json, re, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'public/assets/new-franchises'
ASSETS.mkdir(exist_ok=True,parents=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'FrequencyFanArchive/1.0 (catalogue; image-source credits kept in data)'})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r) if 'json' in r.headers.get('Content-Type','') else r.read()
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def fetch_cast(show_id):
    show=get(f'https://api.tvmaze.com/shows/{show_id}')
    chars={}
    for x in get(f'https://api.tvmaze.com/shows/{show_id}/cast'):
        c=x.get('character') or {};a=x.get('person') or {};n=c.get('name');im=a.get('image') or {}
        if n and (im.get('original') or im.get('medium')):chars.setdefault(n,(a,show['url']))
    eps=get(f'https://api.tvmaze.com/shows/{show_id}/episodes')
    def guests(ep):
        try:return get(f'https://api.tvmaze.com/episodes/{ep["id"]}/guestcast')
        except Exception:return []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for batch in pool.map(guests,eps):
            for x in batch:
                c=x.get('character') or {};a=x.get('person') or {};n=c.get('name');im=a.get('image') or {}
                if n and (im.get('original') or im.get('medium')):chars.setdefault(n,(a,show['url']))
    return show,chars
def make_characters(roster, franchise, prefix, section_fn, limit=None):
    result=[]
    for name,(actor,source) in roster:
        if limit is not None and len(result)>=limit:break
        img=actor.get('image') or {};url=img.get('original') or img.get('medium')
        if not url:continue
        cid=f'{prefix}-{slug(name)}';path=ASSETS/(cid+'.jpg')
        if not path.exists() or path.stat().st_size<1000:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 Frequency catalog'})
            with urllib.request.urlopen(req,timeout=35) as r:path.write_bytes(r.read())
        if path.stat().st_size<1000:continue
        result.append({'id':cid,'name':name,'image':'/assets/new-franchises/'+path.name,
          'description':f'{name} is a character in {franchise}, portrayed by {actor.get("name", "")}.',
          'franchise':franchise,'section':section_fn(name),'sourceUrl':source,
          'imageSourceUrl':url})
    return result

suits_show,suits_cast=fetch_cast(172)
catalog_path=ROOT/'data/franchises.json';catalog=json.loads(catalog_path.read_text(encoding='utf8'))
suits=next(f for f in catalog if f['id']=='suits')
present={c['name'] for c in suits['characters']}
extras=[(n,a) for n,a in suits_cast.items() if n not in present]
new_suits=make_characters(extras,'Suits','suits',lambda n:'Pearson Hardman / Specter Litt',20)
suits['characters'].extend(new_suits)
print('Added Suits characters:',len(new_suits),[c['name'] for c in new_suits])

money_show,money_cast=fetch_cast(27436)
money_chars=make_characters(list(money_cast.items()),'Money Heist','money-heist',lambda n: 'The Heist Crew' if n in {'The Professor','Tokyo','Berlin','Rio','Nairobi','Denver','Moscow','Helsinki','Oslo','Bogotá','Palermo','Lisbon','Stockholm','Manila'} else 'Police, Hostages & Allies')
# Include a verified local official La Casa de Papel wordmark and show cover.
logo_path=ASSETS/'money-heist-logo.svg'
if not logo_path.exists():
    req=urllib.request.Request('https://commons.wikimedia.org/wiki/Special:FilePath/Casadepapelwordmark.svg',headers={'User-Agent':'Mozilla/5.0 Frequency catalog'})
    with urllib.request.urlopen(req,timeout=35) as r:logo_path.write_bytes(r.read())
cover_url=(money_show.get('image') or {}).get('original') or (money_show.get('image') or {}).get('medium')
cover_path=ASSETS/'money-heist-cover.jpg'
if cover_url and (not cover_path.exists() or cover_path.stat().st_size<1000):
    req=urllib.request.Request(cover_url,headers={'User-Agent':'Mozilla/5.0 Frequency catalog'})
    with urllib.request.urlopen(req,timeout=35) as r:cover_path.write_bytes(r.read())
franchise={'id':'money-heist','name':'Money Heist','category':'TV & Film','tagline':'Bella ciao. The plan is in motion.',
 'description':'A meticulous crew takes on impossible heists while negotiators, hostages, and the police reshape the plan.',
 'accent':'#dc3036','logo':'/assets/new-franchises/money-heist-logo.svg','cover':'/assets/new-franchises/money-heist-cover.jpg',
 'sourceUrl':money_show['url'],'logoSourceUrl':'https://commons.wikimedia.org/wiki/File:Casadepapelwordmark.svg',
 'coverSourceUrl':money_show['url'],'characters':money_chars}
if not any(f['id']=='money-heist' for f in catalog):catalog.append(franchise)
else:
    old=next(f for f in catalog if f['id']=='money-heist');old.update(franchise)
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('Added Money Heist characters:',len(money_chars))
