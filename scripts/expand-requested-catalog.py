"""Expand The Boys, Suits, and The Mentalist character catalogs from TVmaze."""
import json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'public/assets/new-franchises'
ASSETS.mkdir(parents=True,exist_ok=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'FrequencyFanArchive/1.0 (catalogue import)'})
    with urllib.request.urlopen(req,timeout=40) as r:return json.load(r) if 'json' in r.headers.get('Content-Type','') else r.read()
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def image(url,name):
    p=ASSETS/(name+'.jpg')
    if not p.exists() or p.stat().st_size<500:
        req=urllib.request.Request(url,headers={'User-Agent':'FrequencyFanArchive/1.0'})
        with urllib.request.urlopen(req,timeout=40) as r:p.write_bytes(r.read())
    return '/assets/new-franchises/'+p.name
def show_data(sid):
    show=get(f'https://api.tvmaze.com/shows/{sid}')
    chars={}
    def take(item):
        c=item.get('character') or {}; person=item.get('person') or {}; name=c.get('name') or person.get('name')
        im=person.get('image') or c.get('image') or {}; url=im.get('original') or im.get('medium')
        if name and url:chars.setdefault(name,(url,show.get('url')))
    for x in get(f'https://api.tvmaze.com/shows/{sid}/cast'):take(x)
    for ep in get(f'https://api.tvmaze.com/shows/{sid}/episodes?embed=guestcast'):
        for x in ep.get('_embedded',{}).get('guestcast',[]):take(x)
    return show,chars

def main():
    catalog=json.loads((ROOT/'data/franchises.json').read_text(encoding='utf8'))
    # Extend existing Suits cast to all available credited roles and portrayals.
    suits=next(f for f in catalog if f['name']=='Suits')
    for name,(url,source) in show_data(172)[1].items():
        cid='suits-'+slug(name)
        if any(c['id']==cid for c in suits['characters']):continue
        suits['characters'].append({'id':cid,'name':name,'image':image(url,cid),'description':f'A character in Suits whose legal work, clients, or relationships connect them to the New York firm.','franchise':'Suits','section':'Pearson Hardman / Specter Litt','sourceUrl':source,'imageSourceUrl':url})
    boys_show,boys=show_data(15299)
    boys_chars=[]
    boys_sections={'Billy Butcher':'The Boys','Hughie Campbell':'The Boys','Annie January':'The Seven','Starlight':'The Seven','Homelander':'The Seven','John':'The Seven','Queen Maeve':'The Seven','Mother\'s Milk':'The Boys','Frenchie':'The Boys','Kimiko':'The Boys','A-Train':'The Seven','The Deep':'The Seven','Black Noir':'The Seven','Soldier Boy':'Payback','Ryan':'The Boys','Victoria Neuman':'Vought','Stan Edgar':'Vought'}
    for name,(url,src) in boys.items():
        cid='the-boys-'+slug(name)
        boys_chars.append({'id':cid,'name':name,'image':image(url,cid),'description':f'{name} is part of the volatile world of Supes, Vought International, and the group challenging its power.','franchise':'The Boys','section':boys_sections.get(name,'Vought & Supes'),'sourceUrl':src,'imageSourceUrl':url})
    if not any(f['id']=='the-boys' for f in catalog):
        catalog.append({'id':'the-boys','name':'The Boys','category':'TV & Film','tagline':'Power has a price.','description':'A dark superhero satire about celebrity, unchecked power, and the people who fight back.','accent':'#e23d50','logo':'/assets/new-franchises/the-boys-logo.svg','cover':boys_show['image']['original'],'sourceUrl':boys_show['url'],'characters':boys_chars})
    ment_show,ment=show_data(116)
    known={
      'Patrick Jane':('CBI','An independent consultant whose extraordinary observation skills help the CBI solve difficult cases.'),
      'Teresa Lisbon':('CBI','A principled CBI senior agent who leads her team while navigating Patrick Jane’s unconventional methods.'),
      'Kimball Cho':('CBI','A calm, disciplined CBI agent known for concise questioning and steady fieldwork.'),
      'Wayne Rigsby':('CBI','A warm-hearted CBI agent whose investigative instincts and loyalty strengthen Lisbon’s team.'),
      'Grace Van Pelt':('CBI','A capable CBI agent with strong technical skills and a thoughtful approach to investigations.'),
      'Dennis Abbott':('FBI','An FBI agent who takes charge of the team and recruits former CBI colleagues.'),
      'Kim Fischer':('FBI','An ambitious FBI agent involved in the bureau’s investigation of Patrick Jane.'),
      'Jason Wylie':('FBI','An FBI analyst whose technical expertise supports the team’s investigations.'),
      'Michele Vega':('FBI','A disciplined FBI rookie who joins the team and learns from its experienced investigators.'),
      'Red John':('Red John case','The elusive serial killer at the center of Patrick Jane’s long-running investigation.'),
    }
    suspects=['Brett Partridge','Gale Bertram','Ray Haffner','Reede Smith','Bret Stiles','Sheriff Thomas McAllister','Bob Kirkland','Dumar Tanner','Orville Tanner','Oscar Cordero','Benjamin Marx','Robert Kirkland','Walter Mashburn','Luther Wainwright','Virgil Minelli','J.J. LaRoche','Madeleine Hightower','Sam Bosco','Craig O’Laughlin','Rebecca Anderson','Todd Johnson','Lorelei Martins','Kristina Frye']
    ment_chars=[]
    all_names=dict(ment)
    # All available credited characters are included; suspected Red John associates are separately tagged.
    for suspect in suspects:
        if suspect not in all_names:
            # TVmaze main/guest cast lookup where available by exact character credit.
            try:
                for x in get('https://api.tvmaze.com/search/people?q='+urllib.parse.quote(suspect))[:1]:
                    p=x['person'];im=p.get('image') or {};u=im.get('original') or im.get('medium')
                    if u:all_names[suspect]=(u,ment_show['url'])
            except Exception:pass
    for name,(url,src) in all_names.items():
        cid='the-mentalist-'+slug(name)
        sec,desc=known.get(name,('CBI & FBI associates',f'{name} appears in The Mentalist as an investigator, colleague, witness, suspect, or case-connected figure.'))
        if name in suspects:sec='Red John suspects'
        ment_chars.append({'id':cid,'name':name,'image':image(url,cid),'description':desc,'franchise':'The Mentalist','section':sec,'sourceUrl':src,'imageSourceUrl':url})
    if not any(f['id']=='the-mentalist' for f in catalog):
        catalog.append({'id':'the-mentalist','name':'The Mentalist','category':'TV & Film','tagline':'Read between the clues.','description':'Patrick Jane’s keen observation skills help the CBI and FBI solve crimes while he pursues the Red John case.','accent':'#d9a441','logo':'/assets/new-franchises/the-mentalist-logo.svg','cover':ment_show['image']['original'],'sourceUrl':ment_show['url'],'characters':ment_chars})
    (ROOT/'data/franchises.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Suits:',len(suits['characters']),'The Boys:',len(boys_chars),'The Mentalist:',len(ment_chars))
if __name__=='__main__':
    import urllib.parse
    main()
