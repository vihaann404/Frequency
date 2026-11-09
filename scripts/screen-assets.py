"""Download the unchanged published artwork used by data/screen.json."""
import concurrent.futures
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'public/assets/screen'
OUT.mkdir(parents=True, exist_ok=True)
(ROOT / 'data').mkdir(exist_ok=True)

def fetch(url, name):
    target = OUT / name
    if target.exists() and target.stat().st_size > 500:
        return '/assets/screen/' + name
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=35) as response:
        data = response.read()
    if len(data) < 500 or data[:100].lower().find(b'<!doctype html') >= 0:
        raise ValueError('Invalid image: ' + url)
    target.write_bytes(data)
    print(name, len(data))
    return '/assets/screen/' + name

def character(franchise, name, slug, desc, section, url, source=None):
    ext = '.png' if url.lower().split('?')[0].endswith('.png') else '.jpg'
    return {'id':slug,'name':name,'image':fetch(url,slug+('-portrait' if slug.startswith('lotr-') else '')+ext),'description':desc,'franchise':franchise,'section':section,'sourceUrl':source or url}

tv = lambda path: 'https://static.tvmaze.com/uploads/images/original_untouched/' + path + '.jpg'
wiki = lambda path: 'https://upload.wikimedia.org/wikipedia/en/' + path

bb_name = 'Breaking Bad / Better Call Saul'
bb_characters = [
    (bb_name,'Walter White','bb-walter-white','A chemistry teacher whose brilliance and pride propel his transformation into the criminal Heisenberg.','Breaking Bad',tv('0/2404')),
    (bb_name,'Jesse Pinkman','bb-jesse-pinkman','Walter\'s former student and reluctant partner, struggling to hold on to his conscience in a brutal world.','Breaking Bad',tv('0/2408')),
    (bb_name,'Saul Goodman','bb-saul-goodman','Jimmy McGill reinvents himself as Albuquerque\'s flamboyant criminal lawyer, Saul Goodman.','Better Call Saul',tv('45/113922')),
    (bb_name,'Kim Wexler','bb-kim-wexler','A fiercely capable attorney whose loyalty to Jimmy pulls her between professional ambition and risky schemes.','Better Call Saul',tv('45/113923')),
    (bb_name,'Gus Fring','bb-gus-fring','The composed owner of Los Pollos Hermanos conceals a meticulous and ruthless criminal operation.','Breaking Bad / Better Call Saul',tv('107/269599')),
    (bb_name,'Mike Ehrmantraut','bb-mike-ehrmantraut','A former police officer turned fixer, known for his quiet precision and unwavering devotion to his granddaughter.','Breaking Bad / Better Call Saul',tv('45/113921')),
]
got_name='Game of Thrones'
got_characters=[
    (got_name,'Jon Snow','got-jon-snow','Raised at Winterfell, Jon finds his purpose on the Wall, where duty and identity collide.','House Stark',tv('63/158800')),
    (got_name,'Daenerys Targaryen','got-daenerys-targaryen','An exiled Targaryen princess who grows into the Mother of Dragons and a contender for the Iron Throne.','House Targaryen',tv('567/1418483')),
    (got_name,'Tyrion Lannister','got-tyrion-lannister','A sharp-witted strategist who survives the politics of Westeros with intelligence, humour, and unlikely alliances.','House Lannister',tv('607/1519071')),
    (got_name,'Arya Stark','got-arya-stark','An independent Stark daughter whose journey transforms her into a resourceful and formidable survivor.','House Stark',tv('607/1519122')),
    (got_name,'Sansa Stark','got-sansa-stark','A daughter of Winterfell who learns to navigate ruthless courts and protect the people of the North.','House Stark',tv('607/1519103')),
    (got_name,'Cersei Lannister','got-cersei-lannister','A calculating queen determined to protect her children and preserve her family\'s power at any cost.','House Lannister',tv('607/1519051')),
]
lotr_name='Lord of the Rings'
lotr_characters=[
    (lotr_name,'Frodo Baggins','lotr-frodo-baggins','A hobbit of the Shire entrusted with carrying the One Ring on a seemingly impossible journey to Mordor.','The Fellowship','https://m.media-amazon.com/images/M/MV5BYmNkNmEyNWItYjM4ZS00MWEyLThiNjQtMjA1OGRjNWIwY2QwXkEyXkFqcGc%40._V1_.jpg','https://en.wikipedia.org/wiki/Frodo_Baggins'),
    (lotr_name,'Gandalf','lotr-gandalf','A wandering wizard who guides the Fellowship and rallies Middle-earth against the growing shadow.','The Fellowship','https://bossip.com/wp-content/uploads/sites/28/2013/01/the-hobbit-gandalf-ian-mckellen.jpeg','https://en.wikipedia.org/wiki/Gandalf'),
    (lotr_name,'Aragorn','lotr-aragorn','A ranger called Strider, carrying both a warrior\'s resolve and the legacy of the kings of Gondor.','The Fellowship','https://static.independent.co.uk/s3fs-public/thumbnails/image/2020/11/10/15/lord-of-the-rings-aragorn-viggo-mortensen-1.v1.jpg?width=1200','https://en.wikipedia.org/wiki/Aragorn'),
    (lotr_name,'Legolas','lotr-legolas','An elven archer from the Woodland Realm whose keen senses and skill serve the Fellowship.','The Fellowship','https://m.media-amazon.com/images/M/MV5BZmU1MTA3YWQtZGQ5Ny00OTE2LTg1OTMtNDRhZjM3YWE4MjYzXkEyXkFqcGc%40._V1_FMjpg_UX1000_.jpg','https://en.wikipedia.org/wiki/Legolas'),
    (lotr_name,'Samwise Gamgee','lotr-samwise-gamgee','Frodo\'s steadfast friend and gardener, whose courage and kindness make him the heart of the journey.','The Fellowship','https://m.media-amazon.com/images/M/MV5BMTgyMTQ4MTI3OV5BMl5BanBnXkFtZTcwMzgwMjk2Mw%40%40._V1_.jpg','https://en.wikipedia.org/wiki/Samwise_Gamgee'),
    (lotr_name,'Gollum','lotr-gollum','Once known as Sméagol, this tormented creature remains bound to the Ring he calls his precious.','Middle-earth','https://img.br.de/b98e1d00-411e-4b0b-9763-236e6f5ad0a6.jpeg?h=900&q=80&rect=137%2C1%2C1911%2C1076&w=1600','https://en.wikipedia.org/wiki/Gollum'),
]

if __name__ == '__main__':
    logos={
        'bb-logo.svg':'https://upload.wikimedia.org/wikipedia/commons/7/77/Breaking_Bad_logo.svg',
        'bcs-logo.svg':'https://upload.wikimedia.org/wikipedia/en/8/8a/Better_Call_Saul_logo.svg',
        'got-logo-clean.png':'https://upload.wikimedia.org/wikipedia/commons/e/e2/Game_of_thrones_HBO_logo.png?utm_source=commons.wikimedia.org',
        'lotr-logo.svg':'https://upload.wikimedia.org/wikipedia/en/8/8a/The_Lord_of_the_Rings_film_trilogy_logo.svg',
        'bb-cover.jpg':tv('219/547904'),
        'got-cover-alt.jpg':tv('213/533549'),
        'lotr-cover.jpg':'https://www.denofgeek.com/wp-content/uploads/2022/10/lord-of-the-rings-peter-jackson-movies.jpg',
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        files=dict(zip(logos, pool.map(lambda item:fetch(item[1],item[0]),logos.items())))
    franchises=[]
    specs=[
        ('breaking-bad',bb_name,'Chemistry. Consequences.','Enter Albuquerque, where brilliant minds make dangerous choices.','#a4d35a','bb-logo.svg','bb-cover.jpg','https://www.sonypicturesmuseum.com/collection/795/breaking-bad',bb_characters),
        ('game-of-thrones',got_name,'Every throne has a price.','Noble houses, ancient magic, and the struggle for the Seven Kingdoms.','#8bb8d7','got-logo-clean.png','got-cover-alt.jpg','https://www.hbo.com/game-of-thrones',got_characters),
        ('lord-of-the-rings',lotr_name,'One journey. A fellowship forever.','Journey across Middle-earth with its unlikely heroes and enduring legends.','#d6ba77','lotr-logo.svg','lotr-cover.jpg','https://www.lordoftherings.net/',lotr_characters),
    ]
    for id,name,tagline,description,accent,logo,cover,source,chars in specs:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            characters=list(pool.map(lambda args:character(*args),chars))
        f={'id':id,'name':name,'category':'TV & Film','tagline':tagline,'description':description,'accent':accent,'logo':files[logo],'cover':files[cover],'sourceUrl':source,'characters':characters}
        if id=='breaking-bad': f['secondaryLogo']=files['bcs-logo.svg']
        franchises.append(f)
    (ROOT/'data/screen.json').write_text(json.dumps(franchises,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (OUT/'sources.json').write_text(json.dumps({'logosAndCovers':logos,'characterImages':{c[2]:c[5] for c in bb_characters+got_characters+lotr_characters},'note':'Published franchise artwork and character imagery remain owned by their respective rights holders. Files downloaded without redrawing. TVmaze supplies original promotional character images. Character source links are also recorded in data/screen.json.'},indent=2)+'\n',encoding='utf-8')
    print('Completed:',len(franchises),'franchises,',sum(len(f['characters']) for f in franchises),'characters')
