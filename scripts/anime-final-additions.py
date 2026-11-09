"""Final bounded supporting-cast additions. Run after anime-supplement.py."""
import concurrent.futures
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public/assets/anime'
DATA = ROOT / 'data/anime.json'

# franchise, name, faction, original description, image URL, provenance URL, fit
ROWS = [
('Bleach','Soken Ishida','Quincy — Ishida Family','Uryu’s grandfather and Quincy mentor, who believed Quincies and Soul Reapers could cooperate to protect people.','https://static.wikia.nocookie.net/bleach/images/4/48/Ep406SokenProfile.png/revision/latest?cb=20241230215912&path-prefix=en','https://bleach.fandom.com/wiki/S%C5%8Dken_Ishida','cover'),
('Bleach','Shaz Domino','Quincy — Sternritter','A regenerating Wandenreich combatant who infiltrates the Soul Reapers’ Research and Development Institute.','https://livedoor.blogimg.jp/anigei-mangabox/imgs/b/5/b52871da.png','https://animesoku.com/archives/32183431.html','cover'),
('Bleach','Sojun Kuchiki','Former Gotei 13 Lieutenants','Byakuya’s gentle father, who served as Squad 6 lieutenant under his own father, Captain Ginrei Kuchiki.','https://mudae.net/uploads/8466308/BIudcKE~W24VAs7.png','https://mudae.net/character/8466308/S%C5%8Djun%20Kuchiki','cover'),
('Bleach','Genshiro Okikiba','Gotei 13 Lieutenants','A veteran Squad 1 officer appointed co-lieutenant alongside Nanao when Shunsui becomes Captain-Commander.','https://pbs.twimg.com/media/Fsyce7jXoAEHfL5.jpg','https://twitter.com/BLEACHanimation/status/1647615835836493825','cover'),
('Bleach','Karin Kurosaki','Karakura Town — Kurosaki Family','Ichigo’s tough, soccer-loving younger sister, whose spiritual awareness lets her see ghosts and Hollows.','https://thicc-af.mywaifulist.moe/waifus/25621/a6c759965dd0c3647e36edfb1cf351f3cef5920e4dfbe21a0ac2066b9131539c_thumb.jpeg','https://mywaifulist.moe/waifu/karin-kurosaki','cover'),
('Bleach','Yuzu Kurosaki','Karakura Town — Kurosaki Family','Ichigo’s kindhearted younger sister and Karin’s twin, who helps care for the Kurosaki household.','https://cdn.staticneo.com/w/bleach/Yuzu.jpg','https://bleach.neoseeker.com/wiki/Yuzu_Kurosaki','cover'),
('Bleach','Tatsuki Arisawa','Karakura Town — Friends','Ichigo’s childhood friend and Orihime’s protective best friend, a skilled karate fighter with growing spiritual awareness.','https://cdn.staticneo.com/w/bleach/Tatuski.jpg','https://bleach.neoseeker.com/wiki/Tatsuki_Arisawa','cover'),
('Bleach','Keigo Asano','Karakura Town — Friends','Ichigo’s exuberant school friend, whose comic reactions hide genuine loyalty as he encounters the spirit world.','https://images.castingcall.club/role_images/keigo-asano-67931.jpg','https://www.castingcall.club/submissions/124645','cover'),
('Bleach','Mizuiro Kojima','Karakura Town — Friends','Ichigo’s soft-spoken classmate, who stays unusually resourceful and composed when Karakura Town faces danger.','https://neoapo.com/images/character/10096/df5dc58082c6ed1c9631601255f4597a.webp','https://neoapo.com/characters/10096','cover'),
('Bleach','Shusuke Amagai','Anime-original Gotei 13 Captains','The new Squad 3 captain in the anime-original Amagai arc, whose friendly demeanor conceals a personal mission of revenge.','https://s1.zerochan.net/Amagai.Shuusuke.600.51862.jpg','https://www.zerochan.net/51862','cover'),
('Naruto','Anko Mitarashi','Hidden Leaf — Jonin & Instructors','A fearless Chunin Exams proctor and former pupil of Orochimaru, known for snake techniques and her cursed seal.','https://neoapo.com/images/character/39328/c489d27df775b2e2471fb6eaf690b9f3.webp','https://neoapo.com/characters/39328','contain'),
('Naruto','Shizune','Hidden Leaf — Medical Ninja','Tsunade’s trusted assistant and apprentice, a skilled medical ninja who supports the Hokage and the Allied Shinobi Forces.','https://ami.animecharactersdatabase.com/uploads/chars/5688-1080977744.png','https://www.animecharactersdatabase.com/characters.php?id=11803','cover'),
('Naruto','Akamaru','Hidden Leaf — Team 8','Kiba Inuzuka’s devoted ninja hound, fighting alongside his partner with tracking skills and synchronized Fang Over Fang attacks.','https://themagicrain.com/wp-content/uploads/2018/02/Akamaru_p1-1024x774.png','https://themagicrain.com/2018/02/this-year-of-the-dog-lets-celebrate-some-doggos/','cover'),
('Naruto','Yahiko','Hidden Rain — Original Akatsuki','Jiraiya’s idealistic student who founded the original Akatsuki with Nagato and Konan in pursuit of peace.','https://wikimultia.org/images/2/25/Yahiko.jpg','https://wikimultia.org/wiki/%D0%AF%D1%85%D0%B8%D0%BA%D0%BE','cover'),
('Bungo Stray Dogs','Louisa May Alcott','The Guild','Fitzgerald’s shy, brilliant strategist, whose Little Women slows time while she thinks alone in a private room.','https://media.eiga.com/images/buzz/62048/2dc99a277af2453b/640.jpg','https://eiga.com/news/20161204/11/','contain'),
('Bungo Stray Dogs','Gin Akutagawa','Port Mafia — Black Lizard','Ryunosuke’s younger sister and a quiet Black Lizard assassin, relying on stealth and knife skills rather than an ability.','https://vignette.wikia.nocookie.net/bungo-stray-dogs/images/8/82/Gin_anime.png/revision/latest?cb=20190530212555&path-prefix=fr','https://bungo-stray-dogs.fandom.com/fr/wiki/Gin_Akutagawa','contain'),
('Bungo Stray Dogs','Ryuro Hirotsu','Port Mafia — Black Lizard','The veteran leader of the Black Lizard unit, whose Falling Camellia repels objects and opponents he touches.','https://vignette.wikia.nocookie.net/bungo-stray-dogs/images/2/2a/Ry%C3%BBr%C3%B4_Hirotsu_anime.png/revision/latest?cb=20190806220636&path-prefix=fr','https://bungo-stray-dogs.fandom.com/fr/wiki/Ry%C3%BBr%C3%B4_Hirotsu','contain'),
('Bungo Stray Dogs','Natsume Soseki','Yokohama — Independent Allies','The elusive mentor of Fukuzawa and Mori, whose I Am a Cat ability lets him move through Yokohama in feline form.','https://shikimori.io/system/user_images_h/original/412d9a3b5e415edcdea5ef09/8dba6ca058157d93b5a67cea0b63dc4757f17ff3a91d440aca2b16ab42b6f24f.jpg','https://shikimori.io/characters/172174-natsume-souseki','cover'),
('Bungo Stray Dogs','Tatsuhiko Shibusawa','Dead Apple — Antagonists','The mysterious Collector behind Dead Apple’s deadly fog, separating ability users from their powers through Draconia.','https://bungo-stray-dogs.jp/movie/character/images/detail-shibusawa.png','https://bungo-stray-dogs.jp/movie/character/','contain'),
('Bungo Stray Dogs','Arthur Rimbaud','Port Mafia — Fifteen Arc','Known as Rando in the Mafia, this former French intelligence agent wields the powerful subspace ability Illuminations.','https://bungo-stray-dogs.jp/images/character/rando-15/body-ransigw763qd.png','https://bungo-stray-dogs.jp/character/?character=rando-15&season=fifteen','contain'),
]

def download(row):
    franchise, name, section, description, url, source, fit = row
    prefix = {'Bleach':'bleach','Naruto':'naruto','Bungo Stray Dogs':'bungo'}[franchise]
    ident = prefix + '-' + re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        content = response.read()
    if content.startswith(b'\x89PNG'): ext = 'png'
    elif content.startswith(b'\xff\xd8\xff'): ext = 'jpg'
    elif content.startswith(b'RIFF') and content[8:12] == b'WEBP': ext = 'webp'
    else: raise ValueError(f'Invalid image: {name}')
    assert len(content)>1000, name
    dest = OUT / (ident+'.'+ext)
    dest.write_bytes(content)
    print('VERIFIED',name,len(content),flush=True)
    return dict(id=ident,name=name,image='/assets/anime/'+dest.name,description=description,franchise=franchise,section=section,sourceUrl=source,imageSource=url,imageFit=fit)

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        additions = list(pool.map(download,ROWS))
    data = json.loads(DATA.read_text(encoding='utf-8'))
    for c in additions:
        f = next(f for f in data if f['name']==c['franchise'])
        f['characters'] = [old for old in f['characters'] if old['id']!=c['id']] + [c]
    DATA.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('COUNTS',{f['name']:len(f['characters']) for f in data},flush=True)
