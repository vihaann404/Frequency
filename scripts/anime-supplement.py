import concurrent.futures,json,urllib.request,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'public/assets/anime'
p=ROOT/'data/anime.json'
data=json.loads(p.read_text(encoding='utf-8'))

def add(franchise,name,section,description,image,source,fit='cover',suffix='jpg'):
    f=next(x for x in data if x['name']==franchise)
    prefix='bungo' if f['id']=='bungo-stray-dogs' else f['id']
    ident=prefix+'-'+re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    dest=OUT/(ident+'.'+suffix)
    if not dest.exists():
        with urllib.request.urlopen(urllib.request.Request(image,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:dest.write_bytes(r.read())
    b=dest.read_bytes()
    assert len(b)>500 and (b[:3]==b'\xff\xd8\xff' or b.startswith(b'\x89PNG') or b[:4]==b'RIFF'),name
    c=dict(id=ident,name=name,image='/assets/anime/'+dest.name,description=description,franchise=franchise,section=section,sourceUrl=source,imageSource=image,imageFit=fit)
    f['characters']=[x for x in f['characters'] if x['id']!=ident]+[c]
    print('ADDED',name,flush=True)

add('Naruto','Pain','Akatsuki','The six bodies controlled by Nagato, presenting a godlike figure whose devastating power enforces his vision of peace.','https://naruto-game-sc.bn-ent.net/images/character/detail/chara085/ill_sp.png','https://naruto-game-sc.bn-ent.net/character/detail.php?c=chara085','contain','png')
add('Bungo Stray Dogs','Katai Tayama','Armed Detective Agency — Allies','A reclusive former Agency member whose Futon gives him extraordinary control over nearby electronics.','https://bungo-stray-dogs.jp/images/character/tayama-katai/body-er2nbdi5cc2f.png','https://bungo-stray-dogs.jp/character/?character=tayama-katai','contain','png')
add('Bleach','Yasochika Iemura','Gotei 13 Officers & Lieutenants','A meticulous Squad 4 relief-team leader who also serves as Squad 7 lieutenant during the postwar period.','https://vignette.wikia.nocookie.net/bleach/images/9/9b/Iemura.jpg/revision/latest?cb=20090803152929&path-prefix=es','https://bleach.fandom.com/wiki/Yasochika_Iemura')
add('Bleach','Atau Rindo','Gotei 13 Lieutenants','The postwar Squad 7 lieutenant under Tetsuzaemon Iba, a deaf Soul Reaper who communicates through sign language.','https://pbs.twimg.com/media/F5Ke4l9WUAAVP6x.jpg','https://x.com/iBLEACH13/status/1698594711001337865')
add('Bleach','Yuyu Yayahara','Gotei 13 Lieutenants','Lisa Yadomaru’s postwar Squad 8 lieutenant, whose exuberant gyaru style accompanies fierce close-range fighting.','https://livedoor.blogimg.jp/youngjumpkatan/imgs/8/6/8666994a.jpg','https://youngjumpkatan.doorblog.jp/archives/10978173.html')
add('Bleach','Kiyone Kotetsu','Gotei 13 Lieutenants','Ukitake’s devoted former Squad 13 officer, later serving as Squad 4 lieutenant under her older sister Isane.','https://renote.net/files/blobs/proxy/eyJfcmFpbHMiOnsiZGF0YSI6Njk3MjQwMSwicHVyIjoiYmxvYl9pZCJ9fQ%3D%3D--83ac60fcba0a3254829507d2379a832f2bfcff06/EiZg-2NU4AAdVqj.jpg','https://renote.net/articles/239694')
add('Bleach','Sentaro Kotsubaki','Gotei 13 Officers','A loud, fiercely loyal Squad 13 officer whose friendly rivalry with Kiyone centers on supporting Captain Ukitake.','https://renote.net/files/blobs/proxy/eyJfcmFpbHMiOnsiZGF0YSI6Njk2NDIxNCwicHVyIjoiYmxvYl9pZCJ9fQ%3D%3D--43b52e68a8d51a3c83fc2009264c0d1c0def2115/010.jpg','https://renote.net/articles/239316')
data[0]['characters']=[x for x in data[0]['characters'] if x['name']!='Kiyone Kotetsu & Sentaro Kotsubaki']
add('Bleach','Ginrei Kuchiki','Former Captains & Visored','Byakuya’s grandfather and the former Squad 6 captain, a dignified elder of the noble Kuchiki clan.','https://shikimori.io/uploads/poster/characters/22845/main_2x-44ad0bce36953a4423a34482db9fc122.webp','https://shikimori.io/characters/22845-ginrei-kuchiki','cover','webp')
add('Bleach','Kenpachi Kiganjo','Former Captains & Visored','The tenth Kenpachi and former Squad 11 captain, whose defeat allows Zaraki to inherit the title.','https://static.wikia.nocookie.net/bleach/images/c/c1/Ep376KiganjoProfile.png/revision/latest?cb=20221218062409&path-prefix=en','https://bleach.fandom.com/wiki/Kenpachi_Kiganj%C5%8D','cover','png')
add('Naruto','Kurama','Tailed Beasts','The powerful Nine-Tailed Fox sealed inside Naruto, who grows from a bitter adversary into his indispensable partner.','https://static.nexilia.it/mangaforever/2022/10/054.jpg','https://www.mangaforever.net/naruto-la-leggenda-dietro-la-volpe-a-nove-code/')
add('Naruto','Zetsu','Akatsuki','The Akatsuki’s two-toned spy, combining White Zetsu’s infiltration skills with Black Zetsu’s secretive long-term schemes.','https://static.deltiasgaming.com/2025/02/Zetsu.jpg','https://deltiasgaming.com/article/10-strongest-akatsuki-members-in-naruto-ranked/')

founder_source='https://gallusrostromegalus.tumblr.com/post/723406597145149440/the-original-gotei-13-members-illustrated-by-tite'
founders=[
('Chika Shihoin',2,'cfbf7d0088f26d86a6b7130506c8c433/68fc726d2c167dca-85/s540x810/a7f4b4fdc031029dd3a36cde646a3867b2955809.jpg'),
('Kinroku Izuhara',3,'690a324ed616859a523989536a4144ee/68fc726d2c167dca-96/s500x750/e4eea36ce2177f5d5ac16119dd2fd9d6d6b704ae.jpg'),
('Chigiri Shijima',4,'9f3d7e3ea0adef60c375c29cf6bb0aa8/68fc726d2c167dca-5b/s500x750/880cddcd37f20f52d336f1c968164fda8502c2ba.jpg'),
('Danjiro Obana',5,'18a37247ba9fd94740cafb59ae2dc878/68fc726d2c167dca-5d/s500x750/1c46863d033a6583728202710f15561c8a4e364a.jpg'),
('Furofushi Saito',6,'24b20b374b859653055aef75b77296c0/68fc726d2c167dca-50/s500x750/3fa114616bd6b8a7614b786ac33d52788f63355a.jpg'),
('Nobutsuna Shigyo',7,'c2d2745f49d9427e091cadeb003e569a/68fc726d2c167dca-9d/s500x750/ad24559e03e58afd408854154524aaea6c8185fb.jpg'),
("Batsu'unsai Katori",8,'26823a766b90b57a15cf66e72995079e/68fc726d2c167dca-3c/s500x750/f842dec4ffe5d3f17b33b6bb1a15119b768e1950.jpg'),
('Entetsu Kumoi',9,'7ceb58a33c799c59c4bf9bc31e17cda7/68fc726d2c167dca-91/s500x750/b2749c3ed8eb0793b374359213dfd6c86d045b41.jpg'),
('Furuoki Otogawa',10,'45049eda76c2f1d8187f2d87e4c5ffe2/68fc726d2c167dca-cb/s500x750/4c6dfc5613e86df3e16573ea4fb80bd63fb64f23.jpg'),
('Uhin Zenjoji',12,'bfec314716a3ac3e6e278cd03544d017/68fc726d2c167dca-96/s500x750/22c104dae66a559b710e439b5b73e1d2be405b6c.jpg'),
('Saizo Sakahone',13,'18b9c3fc09510ace064598474822412c/68fc726d2c167dca-a7/s500x750/e4161abb251d9965da03465eb62870bc8f350eec.jpg')]
for name,division,path in founders:
    add('Bleach',name,'Founding Gotei 13 Captains',f'Founding captain of Squad {division}, part of Yamamoto’s original Gotei 13.','https://64.media.tumblr.com/'+path,founder_source,'contain')
for c in data[0]['characters']:
    if c['name']=='Genryusai Shigekuni Yamamoto':c['section']='Gotei 13 Captains — Founding Captain'
    if c['name']=='Retsu Unohana':c['section']='Gotei 13 Captains — Founding Captain';c['aliases']=['Yachiru Unohana','First Kenpachi']
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('COUNTS', {f['name']:len(f['characters']) for f in data},flush=True)
