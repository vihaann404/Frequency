"""Add Stranger Things and the Beyblade Metal trilogy with credited portraits."""
import concurrent.futures, json, re, urllib.parse, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; ASSETS=ROOT/'public/assets/new-franchises'; ASSETS.mkdir(exist_ok=True,parents=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 Frequency fan catalog'});return json.load(urllib.request.urlopen(req,timeout=30))
def save(url,name):
    path=ASSETS/name
    if not path.exists() or path.stat().st_size<1000:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 Frequency fan catalog'})
        with urllib.request.urlopen(req,timeout=40) as r:path.write_bytes(r.read())
    return '/assets/new-franchises/'+name
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def tvmaze(show_id):
    show=get(f'https://api.tvmaze.com/shows/{show_id}'); people={}
    for x in get(f'https://api.tvmaze.com/shows/{show_id}/cast'):
        c=x.get('character') or {};p=x.get('person') or {};im=p.get('image') or {}
        if c.get('name') and (im.get('original') or im.get('medium')):people[c['name']]=(p,show['url'])
    eps=get(f'https://api.tvmaze.com/shows/{show_id}/episodes')
    def guest(ep):
        try:return get(f'https://api.tvmaze.com/episodes/{ep["id"]}/guestcast')
        except Exception:return []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for group in pool.map(guest,eps):
            for x in group:
                c=x.get('character') or {};p=x.get('person') or {};im=p.get('image') or {}
                if c.get('name') and (im.get('original') or im.get('medium')):people.setdefault(c['name'],(p,show['url']))
    return show,people

catalog_path=ROOT/'data/franchises.json';catalog=json.loads(catalog_path.read_text(encoding='utf8'))
show,cast=tvmaze(2993)
st_chars=[]
for name,(actor,source) in cast.items():
    im=actor.get('image') or {};url=im.get('original') or im.get('medium')
    if not url:continue
    cid='stranger-things-'+slug(name);img=save(url,cid+'.jpg')
    st_chars.append({'id':cid,'name':name,'image':img,'description':f'{name} is a character in Stranger Things, portrayed by {actor.get("name", "")}.','franchise':'Stranger Things','section':'Hawkins','sourceUrl':source,'imageSourceUrl':url})
logo=save('https://commons.wikimedia.org/wiki/Special:FilePath/Stranger_Things_logo.svg','stranger-things-logo.svg')
cover_url=(show.get('image') or {}).get('original') or (show.get('image') or {}).get('medium')
cover=save(cover_url,'stranger-things-cover.jpg')
st={'id':'stranger-things','name':'Stranger Things','category':'TV & Film','tagline':'Friends don’t lie.','description':'A group of friends in Hawkins confronts secret experiments and a dangerous world beyond their own.','accent':'#d3323b','logo':logo,'cover':cover,'sourceUrl':show['url'],'logoSourceUrl':'https://commons.wikimedia.org/wiki/File:Stranger_Things_logo.svg','coverSourceUrl':show['url'],'characters':st_chars}

# AniList supplies character names, images and descriptions for each exact Japanese Metal season.
query='query($search:String!,$page:Int!){Media(search:$search,type:ANIME){id title{english romaji} characters(page:$page,perPage:50,sort:[ROLE,RELEVANCE]){pageInfo{hasNextPage} nodes{name{full} image{large} description(asHtml:false)}}}}'
seasons=[('Beyblade: Metal Fusion','Metal Fusion'),('Beyblade: Metal Masters','Metal Masters'),('Beyblade: Metal Fury','Metal Fury')]
bc={}
for title,section in seasons:
    page=1
    while True:
        payload=json.dumps({'query':query,'variables':{'search':title,'page':page}}).encode()
        req=urllib.request.Request('https://graphql.anilist.co',data=payload,headers={'Content-Type':'application/json','User-Agent':'FrequencyFanCatalog/1.0'})
        data=json.load(urllib.request.urlopen(req,timeout=30))['data']['Media']
        for ch in data['characters']['nodes']:
            name=(ch.get('name') or {}).get('full');url=(ch.get('image') or {}).get('large')
            if name and url:
                if name not in bc:bc[name]={'imageUrl':url,'description':ch.get('description'),'sections':[]}
                if section not in bc[name]['sections']:bc[name]['sections'].append(section)
        if not data['characters']['pageInfo']['hasNextPage']:break
        page+=1
bchars=[]
for name,item in bc.items():
    cid='beyblade-metal-'+slug(name);img=save(item['imageUrl'],cid+'.jpg')
    desc=re.sub(r'<[^>]+>',' ',item.get('description') or '').replace('\n',' ').strip()
    desc=re.sub(r'\s+',' ',desc)
    if len(desc)>260:desc=desc[:257].rsplit(' ',1)[0]+'...'
    if not desc:desc=f'{name} is a Blader featured in Beyblade: Metal {", ".join(item["sections"])}.'
    bchars.append({'id':cid,'name':name,'image':img,'description':desc,'franchise':'Beyblade: Metal Series','section':', '.join(item['sections']),'sourceUrl':'https://anilist.co/search/anime?search='+urllib.parse.quote(title),'imageSourceUrl':item['imageUrl']})
blogo=save('https://www.d-rights.com/work/en/img/logo_BEYBLADE_METAL_FURY_e.jpg','beyblade-metal-official-logo.jpg')
# Crop not performed: use the official English logo artwork as supplied by d-rights.
bcover=save('https://images.plex.tv/photo?scale=1&size=large-1920&url=https%3A%2F%2Fimage.tmdb.org%2Ft%2Fp%2Foriginal%2FuUhnZEljH6Gduj5nGpiuEkbr3z7.jpg','beyblade-metal-cover.jpg')
bey={'id':'beyblade-metal-series','name':'Beyblade: Metal Series','category':'Anime','tagline':'Let it rip.','description':'Gingka and rival Bladers compete across Metal Fusion, Metal Masters, and Metal Fury.','accent':'#58b8ff','logo':blogo,'cover':bcover,'sourceUrl':'https://www.d-rights.com/work/en/beyblade-metal-fury.html','logoSourceUrl':'https://www.d-rights.com/work/en/beyblade-metal-fury.html','coverSourceUrl':'https://watch.plex.tv/show/beyblade-metal-fusion','characters':bchars}
for addition in (st,bey):
    if any(f['id']==addition['id'] for f in catalog):catalog=[addition if f['id']==addition['id'] else f for f in catalog]
    else:catalog.append(addition)
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('Stranger Things:',len(st_chars),'Beyblade Metal:',len(bchars))
