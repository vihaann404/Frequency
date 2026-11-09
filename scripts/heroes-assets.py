"""Refresh the verified original franchise assets used by data/heroes.json."""
import concurrent.futures
import html
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'public/assets/heroes'
ASSETS.mkdir(parents=True, exist_ok=True)

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=40) as response:
        return response.read()

def download(url, name):
    if (ASSETS / name).exists():
        return '/assets/heroes/' + name
    data = fetch(url)
    assert len(data) > 500, (name, len(data))
    assert data[:2] == b'\xff\xd8' or data.startswith(b'\x89PNG') or b'<svg' in data[:400], (name, data[:100])
    (ASSETS / name).write_bytes(data)
    print(name, len(data), flush=True)
    return '/assets/heroes/' + name

def og_image(url):
    text = fetch(url).decode()
    match = re.search(r'<meta property="og:image" content="([^"]+)"', text)
    assert match, url
    return html.unescape(match[1])

marvel = {
 'id':'marvel', 'name':'Marvel', 'category':'Comics & Cinema',
 'tagline':'A universe of extraordinary.',
 'description':'Earth’s mightiest heroes, cosmic adventures, and the people behind the masks.',
 'accent':'#ff405e', 'sourceUrl':'https://www.marvel.com/',
 'logo':'/assets/heroes/marvel-logo.svg', 'cover':'/assets/heroes/marvel-cover.jpg',
 'logoSourceUrl':'https://commons.wikimedia.org/wiki/File:Marvel_Logo.svg',
 'coverSourceUrl':'https://movies.disney.com/avengers-endgame',
 'characters':[]
}
dc = {
 'id':'dc', 'name':'DC', 'category':'Comics & Cinema',
 'tagline':'Icons. Legends. Heroes.',
 'description':'From the rooftops of Gotham to the skies above Metropolis, legends rise.',
 'accent':'#3bafff', 'sourceUrl':'https://www.dc.com/',
 'logo':'/assets/heroes/dc-logo.svg', 'cover':'/assets/heroes/dc-cover.jpg',
 'logoSourceUrl':'https://www.dc.com/characters/batman',
 'coverSourceUrl':'https://www.dc.com/characters/batman',
 'characters':[]
}
sw = {
 'id':'star-wars', 'name':'Star Wars', 'category':'TV & Film',
 'tagline':'A galaxy far, far away.',
 'description':'Jedi, rebels, and the dark side. Find your place in a galaxy of legends.',
 'accent':'#f9c55b', 'sourceUrl':'https://www.starwars.com/',
 'logo':'/assets/heroes/star-wars-logo.png', 'cover':'/assets/heroes/star-wars-cover.jpg',
 'logoSourceUrl':'https://www.starwars.com/',
 'coverSourceUrl':'https://www.starwars.com/films/star-wars-episode-iv-a-new-hope',
 'characters':[]
}

jobs = [
 ('https://upload.wikimedia.org/wikipedia/commons/b/b9/Marvel_Logo.svg','marvel-logo.svg'),
 ('https://static.dc.com/2026-11/DC-Blue-Logo.svg','dc-logo.svg'),
 ('https://lumiere-a.akamaihd.net/v1/images/sw_logo_stacked_2x-52b4f6d33087_7ef430af.png','star-wars-logo.png'),
 ('https://lumiere-a.akamaihd.net/v1/images/h_avengersendgame_19751_b8067b68.jpeg?width=1400','marvel-cover.jpg'),
 ('https://static.dc.com/2024-03/batman_charGal_2024_1.jpg','dc-cover.jpg'),
 ('https://lumiere-a.akamaihd.net/v1/images/sw-anh-fil-page-sw2-hero-desktop_f860b9e4.jpeg?width=1400','star-wars-cover.jpg'),
]

marvel_entries = [
 ('spider-man','Spider-Man',620,'Peter Parker balances everyday life with protecting New York, armed with spider-like abilities and a quick wit.','Spider-Verse'),
 ('iron-man','Iron Man',346,'Inventor Tony Stark turns his engineering genius into an advanced suit of armour and a mission to protect the world.','Avengers'),
 ('captain-america','Captain America',149,'Steve Rogers is a principled super-soldier whose courage and iconic shield make him a leader of the Avengers.','Avengers'),
 ('thor','Thor',659,'The Asgardian god of thunder wields enchanted weapons and immense strength in defence of the Nine Realms.','Asgard'),
 ('black-widow','Black Widow',107,'Natasha Romanoff is an elite spy and Avenger who relies on exceptional skill, resolve, and tactical intelligence.','Avengers'),
 ('loki','Loki',414,'Asgard’s god of mischief is a gifted sorcerer whose schemes blur the line between adversary and ally.','Asgard'),
]
catalogue = {item['id']:item for item in json.loads(fetch('https://akabab.github.io/superhero-api/api/all.json'))}
for slug,name,number,description,section in marvel_entries:
    image_url=catalogue[number]['images']['lg']
    filename='marvel-'+slug+'.jpg'
    jobs.append((image_url,filename))
    marvel['characters'].append({'id':'marvel-'+slug,'name':name,'image':'/assets/heroes/'+filename,'description':description,'franchise':'Marvel','section':section,'sourceUrl':'https://akabab.github.io/superhero-api/api/id/'+str(number)+'.json','imageSourceUrl':image_url})

dc_entries = [
 ('batman','Batman','Bruce Wayne protects Gotham City through detective work, relentless training, and a formidable arsenal of technology.','Gotham City'),
 ('superman','Superman','Raised as Clark Kent, the last son of Krypton uses his extraordinary powers to stand for hope and protect Earth.','Metropolis'),
 ('wonder-woman','Wonder Woman','Diana of Themyscira is an Amazon warrior and champion of peace, truth, and compassion.','Themyscira'),
 ('the-flash','The Flash','Barry Allen draws on the Speed Force to become the fastest man alive and defend Central City.','Central City'),
 ('the-joker','The Joker','Gotham’s unpredictable criminal mastermind challenges Batman with theatrical schemes and a taste for chaos.','Gotham City'),
 ('harley-quinn','Harley Quinn','Harleen Quinzel is a former psychiatrist turned unpredictable antihero, known for her acrobatics and rebellious streak.','Gotham City'),
]
sw_entries = [
 ('luke-skywalker','Luke Skywalker','A farmboy from Tatooine becomes a Jedi Knight and a central figure in the struggle against the Galactic Empire.','Rebel Alliance'),
 ('darth-vader','Darth Vader','Once the Jedi Anakin Skywalker, this formidable Sith Lord serves as the Empire’s feared enforcer.','Galactic Empire'),
 ('leia-organa','Leia Organa','A courageous leader and skilled diplomat, Leia dedicates her life to resisting tyranny across the galaxy.','Rebel Alliance'),
 ('han-solo','Han Solo','The Millennium Falcon’s daring captain is a resourceful smuggler whose loyalty helps turn the tide for the Rebellion.','Rebel Alliance'),
 ('obi-wan-kenobi','Obi-Wan Kenobi','A disciplined Jedi Master, Obi-Wan mentors Anakin and Luke Skywalker while upholding the ideals of the Jedi.','Jedi Order'),
 ('yoda','Yoda','A wise and powerful Jedi Master who trains generations of Jedi in the ways of the Force.','Jedi Order'),
]

def add_character(franchise,entry,base):
    slug,name,description,section=entry
    url=base+slug
    try:
        image_url=og_image(url)
    except Exception:
        backup={'batman':69,'superman':644,'wonder-woman':720,'the-flash':263,'the-joker':370,'harley-quinn':309}
        if franchise['id']!='dc': raise
        image_url=catalogue[backup[slug]]['images']['lg']
    if slug=='darth-vader':
        image_url='https://lumiere-a.akamaihd.net/v1/images/darth-vader-take-her-away_f83d039f.jpeg'
    if 'lumiere' in image_url:
        image_url=image_url.split('?')[0]+'?width=900'
    filename=franchise['id']+'-'+slug+'.jpg'
    image=download(image_url,filename)
    return {'id':franchise['id']+'-'+slug,'name':name,'image':image,'description':description,'franchise':franchise['name'],'section':section,'sourceUrl':url,'imageSourceUrl':image_url}

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for result in pool.map(lambda x:download(*x),jobs): pass
    dc['characters']=list(pool.map(lambda e:add_character(dc,e,'https://www.dc.com/characters/'),dc_entries))
    sw['characters']=list(pool.map(lambda e:add_character(sw,e,'https://www.starwars.com/databank/'),sw_entries))

(ROOT/'data').mkdir(exist_ok=True)
(ROOT/'data/heroes.json').write_text(json.dumps([marvel,dc,sw],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Created heroes.json: 3 franchises, 18 characters.')
