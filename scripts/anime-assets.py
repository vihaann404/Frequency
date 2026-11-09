import concurrent.futures, json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'public/assets/anime'
ASSETS.mkdir(parents=True, exist_ok=True)

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()

def save(url, name):
    path = ASSETS / name
    if not path.exists():
        data = fetch(url)
        if len(data) < 100: raise ValueError('Empty image: '+url)
        path.write_bytes(data)
    print(name, path.stat().st_size, flush=True)
    return '/assets/anime/' + name

bleach_chars = [
 ('01','ichigo-kurosaki','Ichigo Kurosaki','A teenager with Soul Reaper powers who wields Zangetsu to protect his friends and the living world.','Substitute Soul Reaper'),
 ('20','rukia-kuchiki','Rukia Kuchiki','The Soul Reaper who brings Ichigo into her world. Her icy Zanpakuto is Sode no Shirayuki.','Soul Society'),
 ('11','byakuya-kuchiki','Byakuya Kuchiki','The disciplined captain of Squad 6 and head of the Kuchiki clan, wielder of the petal-like blades of Senbonzakura.','Soul Society'),
 ('12','renji-abarai','Renji Abarai','Squad 6 lieutenant and Rukia’s childhood friend, known for his fierce resolve and the transforming blade Zabimaru.','Soul Society'),
 ('03','orihime-inoue','Orihime Inoue','Ichigo’s compassionate friend whose extraordinary spiritual abilities shield allies and reject injuries.','Karakura Town'),
 ('16','toshiro-hitsugaya','Toshiro Hitsugaya','A prodigious Squad 10 captain who commands ice and water through his dragon-like Zanpakuto, Hyorinmaru.','Soul Society')]
naruto_chars = [
 ('002','naruto-uzumaki','Naruto Uzumaki','An energetic Hidden Leaf ninja with the Nine-Tails sealed inside him, determined to earn recognition and become Hokage.','Hidden Leaf Village'),
 ('009','sasuke-uchiha','Sasuke Uchiha','A gifted Uchiha survivor and Naruto’s rival, driven by the secrets of his family and the power of the Sharingan.','Uchiha Clan'),
 ('017','sakura-haruno','Sakura Haruno','Team 7’s determined medical ninja, combining precise chakra control with formidable strength learned from Tsunade.','Team 7'),
 ('024','kakashi-hatake','Kakashi Hatake','The masked leader of Team 7, a brilliant strategist famous as the Copy Ninja for his Sharingan and vast arsenal of jutsu.','Team 7'),
 ('079','itachi-uchiha','Itachi Uchiha','Sasuke’s enigmatic older brother and an Akatsuki member whose quiet composure conceals a complicated past.','Akatsuki'),
 ('038','hinata-hyuga','Hinata Hyuga','A kind, tenacious Hyuga kunoichi who uses the Byakugan and Gentle Fist while finding the courage to follow her own path.','Hyuga Clan')]
bungo_chars = [
 ('nakajima-atsushi','atsushi-nakajima','Atsushi Nakajima','A compassionate newcomer to the Armed Detective Agency whose Beast Beneath the Moonlight ability transforms him into a white tiger.','Armed Detective Agency'),
 ('dazai-osamu','osamu-dazai','Osamu Dazai','An elusive Agency detective and former Port Mafia executive whose No Longer Human ability nullifies other supernatural powers.','Armed Detective Agency'),
 ('nakahara-chuya','chuya-nakahara','Chuya Nakahara','A formidable Port Mafia executive who manipulates gravity through Upon the Tainted Sorrow and shares a turbulent history with Dazai.','Port Mafia'),
 ('akutagawa-ryunosuke','ryunosuke-akutagawa','Ryunosuke Akutagawa','A ruthless Port Mafia fighter who shapes his coat into the destructive, shadow-like beast Rashomon.','Port Mafia'),
 ('edogawa-rampo','ranpo-edogawa','Ranpo Edogawa','The Agency’s brilliant detective, whose extraordinary powers of observation solve mysteries that leave everyone else baffled.','Armed Detective Agency'),
 ('kunikida-doppo','doppo-kunikida','Doppo Kunikida','An exacting Agency detective guided by his notebook of ideals; his ability brings written objects into existence.','Armed Detective Agency')]

def bleach_character(row):
    n, slug, name, description, section = row
    url = 'https://bleach-anime.com/assets/img/character/chara_'+n+'.png'
    return dict(id='bleach-'+slug,name=name,image=save(url,'bleach-'+slug+'.png'),description=description,franchise='Bleach',section=section,sourceUrl='https://bleach-anime.com/en/character/',imageSource=url,imageFit='contain')

def naruto_character(row):
    n,slug,name,description,section = row
    url='https://naruto-game-sc.bn-ent.net/images/character/detail/chara'+n+'/ill.png'
    return dict(id='naruto-'+slug,name=name,image=save(url,'naruto-'+slug+'.png'),description=description,franchise='Naruto',section=section,sourceUrl='https://naruto-game-sc.bn-ent.net/character/detail.php?c=chara'+n,imageSource=url,imageFit='contain')

def bungo_character(row):
    n,slug,name,description,section=row
    page='https://bungo-stray-dogs.jp/character/?character='+n
    html=fetch(page).decode('utf-8')
    url=re.search(r'src="(https://bungo-stray-dogs.jp/images/character/[^\"]+/body[^\"]+\.png)"',html).group(1)
    return dict(id='bungo-'+slug,name=name,image=save(url,'bungo-'+slug+'.png'),description=description,franchise='Bungo Stray Dogs',section=section,sourceUrl=page,imageSource=url,imageFit='contain')

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    bleach=list(pool.map(bleach_character,bleach_chars))
    naruto=list(pool.map(naruto_character,naruto_chars))
    bungo=list(pool.map(bungo_character,bungo_chars))

franchises=[
 dict(id='bleach',name='Bleach',category='Anime',tagline='Cross into the Soul Society.',description='Soul Reapers, stolen powers, and the bonds that bridge two worlds.',accent='#ff883d',logo=save('https://bleach-anime.com/en/assets/img/common/logo.png','bleach-logo.png'),cover=save('https://bleach-anime.com/assets/img/top/main_10.jpg','bleach-cover.jpg'),sourceUrl='https://bleach-anime.com/en/',characters=bleach),
 dict(id='naruto',name='Naruto',category='Anime',tagline='Find your ninja way.',description='Rivals, legends, and the unbreakable will of the Hidden Leaf.',accent='#ffa84a',logo=save('https://naruto-official.com/anime/series/naruto1_logo.webp','naruto-logo.webp'),cover=save('https://naruto-official.com/anime/series/naruto1_visual.webp','naruto-cover.webp'),sourceUrl='https://naruto-official.com/en/anime/naruto1',characters=naruto),
 dict(id='bungo-stray-dogs',name='Bungo Stray Dogs',category='Anime',tagline='Every ability tells a story.',description='Literary legends become extraordinary detectives and dangerous rivals.',accent='#dcb57c',logo=save('https://bungo-stray-dogs.jp/images/logo_w.svg','bungo-logo.svg'),cover=save('https://bungo-stray-dogs.jp/images/top/3rdseason/main4.jpg','bungo-cover.jpg'),sourceUrl='https://bungo-stray-dogs.jp/',characters=bungo)
]
(ROOT/'data/anime.json').write_text(json.dumps(franchises,ensure_ascii=False,indent=2),encoding='utf-8')
print('SAVED data/anime.json: 3 franchises, 18 characters',flush=True)
