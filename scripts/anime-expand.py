import concurrent.futures, json, re, time, urllib.request, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'public/assets/anime'
CACHE=ROOT/'work/anime-sources'
CACHE.mkdir(parents=True,exist_ok=True)
data=json.loads((ROOT/'data/anime.json').read_text(encoding='utf-8'))
old={f['id']:{c['name']:c for c in f['characters']} for f in data}

def slug(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as r:return r.read()
        except Exception:
            if attempt==2: raise
            time.sleep(.5)
def download(url,filename):
    p=OUT/filename
    if not p.exists():p.write_bytes(fetch(url))
    b=p.read_bytes()
    assert len(b)>500 and (b.startswith(b'\x89PNG') or b.startswith(b'\xff\xd8') or b[:4]==b'RIFF'), (filename,len(b))
    return '/assets/anime/'+filename
def parse(text):
    return [r.split('|',3) for r in text.strip().splitlines() if r.strip()]

BLEACH=parse('''
01|Ichigo Kurosaki|Substitute Soul Reapers|A teenager who protects both worlds with Zangetsu, drawing strength from his Soul Reaper, Hollow, and Quincy heritage.
03|Orihime Inoue|Humans & Fullbringers|A compassionate Karakura student whose Shun Shun Rikka can shield her friends and reject harmful events.
04|Yasutora Sado|Humans & Fullbringers|Ichigo's steadfast friend, known as Chad, whose Fullbring transforms his arms into powerful weapons and armor.
05|Kisuke Urahara|Former Captains & Visored|The former Squad 12 captain and brilliant inventor behind Urahara Shop, wielding the versatile Benihime.
76|Yoruichi Shihoin|Former Captains & Visored|The former Squad 2 captain and Stealth Force commander, famed for incredible speed and mastery of Shunko.
58|Isshin Kurosaki|Former Captains & Visored|Ichigo's father and former Squad 10 captain, whose easygoing manner conceals his Soul Reaper past.
49|Ryuken Ishida|Quincy|Uryu's father, a skilled Quincy physician whose stern distance hides concern for his family.
59|Masaki Kurosaki|Quincy|Ichigo's loving mother, born a Quincy, whose encounter with Isshin shapes the Kurosaki family's future.
60|Kanae Katagiri|Quincy|A devoted Quincy who serves the Ishida household and becomes Uryu's mother.
14|Shunsui Kyoraku|Gotei 13 Captains|The deceptively relaxed captain-commander whose paired Zanpakuto turn games into dangerous rules of battle.
37|Nanao Ise|Gotei 13 Lieutenants|Squad 1's meticulous lieutenant and Shunsui's trusted aide, descended from a family entrusted with a sacred sword.
07|Soi Fon|Gotei 13 Captains|The exacting Squad 2 captain and Stealth Force leader, whose Suzumebachi delivers a deadly two-strike attack.
68|Marechiyo Omaeda|Gotei 13 Lieutenants|Squad 2's wealthy, frequently flustered lieutenant who fights with the heavy ball-and-chain Gegetsuburi.
08|Rojuro Otoribashi|Gotei 13 Captains|The musician called Rose, a Visored restored as Squad 3 captain whose Kinshara turns music into combat.
36|Izuru Kira|Gotei 13 Lieutenants|Squad 3's introspective lieutenant, whose Wabisuke doubles the weight of whatever its blade strikes.
74|Isane Kotetsu|Gotei 13 Captains|A gifted healer who serves as Squad 4 lieutenant under Unohana and later succeeds her as captain.
10|Shinji Hirako|Gotei 13 Captains|A Visored and Squad 5 captain whose mischievous attitude masks the disorienting power of Sakanade.
71|Momo Hinamori|Gotei 13 Lieutenants|Squad 5's resilient lieutenant, skilled in Kido and the explosive fire attacks of Tobiume.
11|Byakuya Kuchiki|Gotei 13 Captains|The composed Squad 6 captain and Kuchiki clan head who commands countless petal-like blades with Senbonzakura.
12|Renji Abarai|Gotei 13 Lieutenants|Squad 6's fierce lieutenant and Rukia's childhood friend, whose determination matches the reach of Zabimaru.
13|Sajin Komamura|Gotei 13 Captains|The honorable wolf-like Squad 7 captain whose Bankai manifests a colossal armored warrior.
72|Tetsuzaemon Iba|Gotei 13 Captains|Komamura's loyal Squad 7 lieutenant, a disciplined fighter who later takes up the captain's mantle.
15|Kensei Muguruma|Gotei 13 Captains|A blunt, combat-focused Visored and Squad 9 captain whose Tachikaze channels destructive wind and explosive blows.
38|Shuhei Hisagi|Gotei 13 Lieutenants|Squad 9's lieutenant and a Soul Society journalist, wielding the chained twin blades of Kazeshini.
16|Toshiro Hitsugaya|Gotei 13 Captains|A prodigious Squad 10 captain whose Hyorinmaru commands ice and takes the form of a mighty dragon.
39|Rangiku Matsumoto|Gotei 13 Lieutenants|Squad 10's perceptive, free-spirited lieutenant, whose Haineko scatters into razor-sharp ash.
17|Kenpachi Zaraki|Gotei 13 Captains|The battle-loving Squad 11 captain whose immense strength and thirst for a worthy opponent define his legend.
73|Yachiru Kusajishi|Gotei 13 Lieutenants|Kenpachi's cheerful pink-haired companion and Squad 11 lieutenant, with a mysterious bond to his power.
40|Ikkaku Madarame|Gotei 13 Lieutenants|A proud Squad 11 warrior who hides his Bankai to remain under Kenpachi and later becomes lieutenant.
41|Yumichika Ayasegawa|Gotei 13 Officers|Ikkaku's elegant Squad 11 companion, who conceals his Zanpakuto's true spiritual-draining nature.
18|Mayuri Kurotsuchi|Gotei 13 Captains|Squad 12's ruthless scientific genius, constantly modifying his body and weapons in pursuit of new discoveries.
69|Nemu Kurotsuchi|Gotei 13 Lieutenants|Mayuri's artificially created lieutenant, whose quiet loyalty develops into independent courage and compassion.
42|Akon|Gotei 13 Lieutenants|The horned researcher who keeps Squad 12's laboratories running and later serves as its lieutenant.
19|Jushiro Ukitake|Gotei 13 Captains|Squad 13's gentle captain, burdened by illness yet respected for his judgment, kindness, and extraordinary spiritual power.
20|Rukia Kuchiki|Gotei 13 Captains|The Soul Reaper who awakens Ichigo's powers, rising from Squad 13 lieutenant to captain with the icy Sode no Shirayuki.
21|Ryunosuke Yuki|Gotei 13 Officers|A timid young Soul Reaper assigned to protect Karakura Town alongside Shino Madarame.
22|Shino Madarame|Gotei 13 Officers|A practical young Soul Reaper who patrols Karakura Town and looks after her anxious partner Ryunosuke.
50|Sosuke Aizen|Former Captains & Visored|The former Squad 5 captain whose extraordinary intellect and complete hypnosis drive his rebellion against Soul Society.
81|Ganju Shiba|Shiba Clan & Allies|Kukaku's hotheaded younger brother, a resourceful Shiba clansman who becomes an unexpected ally to Ichigo.
85|Yushiro Shihoin|Shiba Clan & Allies|Yoruichi's devoted younger brother and successor as Shihoin clan head, trained in the explosive art of Shunko.
06|Genryusai Shigekuni Yamamoto|Gotei 13 Captains|Founder and longtime captain-commander of the Gotei 13, wielder of the devastating flame blade Ryujin Jakka.
35|Chojiro Sasakibe|Gotei 13 Lieutenants|Yamamoto's unwavering Squad 1 lieutenant, whose lightning Bankai reflects centuries of dedicated training.
09|Retsu Unohana|Gotei 13 Captains|The serene Squad 4 healer whose past as the first Kenpachi conceals unmatched swordsmanship and bloodlust.
53|Ichibe Hyosube|Royal Guard|The leader of Squad Zero, whose brush and black ink govern the names and powers of things.
54|Oetsu Nimaiya|Royal Guard|Squad Zero's flamboyant swordsmith and creator of the Asauchi from which Soul Reapers forge their Zanpakuto.
55|Tenjiro Kirinji|Royal Guard|Squad Zero's hot-spring master, a lightning-fast healer who trained Unohana in restorative arts.
56|Senjumaru Shutara|Royal Guard|The Great Weave Guard, whose mechanical arms and supernatural textiles turn craftsmanship into deadly warfare.
57|Kirio Hikifune|Royal Guard|A former Squad 12 captain promoted to Squad Zero for her work with artificial souls and spiritual nourishment.
23|Yhwach|Quincy — Wandenreich|The father of the Quincy and ruler of the Wandenreich, seeking to remake the boundaries between worlds.
02|Uryu Ishida|Quincy — Sternritter|Ichigo's precise, proud Quincy friend who joins the Wandenreich and bears the Schrift A, the Antithesis.
24|Jugram Haschwalth|Quincy — Sternritter|Yhwach's composed right-hand man and Sternritter grandmaster, whose Balance redistributes fortune and misfortune.
82|Pernida Parnkgjas|Quincy — Schutzstaffel|A hooded member of Yhwach's elite guard whose Compulsory controls enemies through invasive nerves.
25|Askin Nakk Le Vaar|Quincy — Schutzstaffel|A calculating elite guard member whose Deathdealing manipulates lethal doses to turn ordinary substances into weapons.
26|Bambietta Basterbine|Quincy — Sternritter|The volatile Sternritter E who transforms spiritual particles into bombs with the Explode.
27|As Nodt|Quincy — Sternritter|The haunting Sternritter F, whose thorns inflict supernatural terror through the Fear.
61|Liltotto Lamperd|Quincy — Sternritter|A sharp-tongued Sternritter whose Glutton enlarges her mouth to consume almost anything.
28|Bazz-B|Quincy — Sternritter|The rebellious Sternritter H whose Burner Finger techniques unleash intensely concentrated flames.
51|Cang Du|Quincy — Sternritter|The stoic Sternritter I whose Iron hardens his body into an exceptionally durable defense.
29|Quilge Opie|Quincy — Sternritter|The authoritarian commander of the Hueco Mundo hunting force, using the Jail to imprison enemies.
30|BG9|Quincy — Sternritter|An analytical, machine-like Sternritter who gathers combat data and overwhelms enemies with integrated weaponry.
62|PePe Waccabrada|Quincy — Sternritter|The manipulative Sternritter L who uses the Love to take control of people and spiritual weapons.
83|Gerard Valkyrie|Quincy — Schutzstaffel|The towering elite warrior whose Miracle converts seemingly impossible odds into ever-greater strength.
31|Robert Accutrone|Quincy — Sternritter|A seasoned gun-wielding Sternritter who fights with unnerving speed and a pragmatic view of Yhwach's rule.
32|Driscoll Berci|Quincy — Sternritter|The brutal Sternritter O whose Overkill increases his strength as he takes more lives.
63|Meninas McAllon|Quincy — Sternritter|The soft-spoken Sternritter P whose Power grants overwhelming physical strength.
44|Berenice Gabrielli|Quincy — Sternritter|The Sternritter Q whose Question challenges an opponent's beliefs and can punish uncertainty.
45|Jerome Guizbatt|Quincy — Sternritter|The Sternritter R who transforms into a massive beast and attacks with devastating roars.
33|Mask de Masculine|Quincy — Sternritter|A wrestling-styled Sternritter whose Superstar grows stronger through the cheers of his devoted supporter James.
70|James|Quincy — Wandenreich|Mask de Masculine's tireless admirer, whose encouragement is central to the Superstar's extraordinary power.
64|Candice Catnipp|Quincy — Sternritter|The hot-tempered Sternritter T who unleashes lightning strikes through the Thunderbolt.
34|NaNaNa Najahkoop|Quincy — Sternritter|An observant Sternritter who studies opponents' spiritual energy and immobilizes them with the Underbelly.
65|Gremmy Thoumeaux|Quincy — Sternritter|A frighteningly powerful Sternritter whose Visionary can turn the contents of his imagination into reality.
75|Gwenael Lee|Quincy — Wandenreich|A strange assassin whose Vanishing Point erases his presence and even memories of his existence.
66|Nianzol Weizol|Quincy — Sternritter|The Sternritter W whose Wind bends attacks away from him before they can make contact.
84|Lille Barro|Quincy — Schutzstaffel|The leader of Yhwach's elite guard, whose X-Axis rifle pierces everything along its line of fire.
52|Loyd & Royd Lloyd|Quincy — Sternritter|Twin Sternritter bearing the Yourself, each capable of copying aspects of another person's identity.
67|Giselle Gewelle|Quincy — Sternritter|The unsettling Sternritter Z whose blood enables the Zombie to seize control of other bodies.
46|Asguiaro Ebern|Arrancar|An Arrancar recruited into the Wandenreich who confronts Ichigo with a Quincy medallion.
47|Luders Friegen|Arrancar|An Arrancar in Quincy service who helps announce the Wandenreich's declaration of war against Soul Society.
48|Nelliel Tu Odelschwanck|Espada & Former Espada|The kindhearted former third Espada, often trapped in a childlike form, who becomes one of Ichigo's closest Arrancar allies.
77|Dordoni Alessandro Del Socaccio|Espada & Former Espada|The former 103rd Privaron Espada, a theatrical fighter who tests Ichigo with wind-powered kicks.
78|Cirucci Sanderwicci|Espada & Former Espada|The former 105th Privaron Espada whose Golondrina controls razor-sharp feather blades.
79|Charlotte Chuhlhourne|Arrancar|A flamboyant member of Baraggan's Fraccion whose combat techniques celebrate his own sense of beauty.
80|Luppi Antenor|Espada & Former Espada|A former sixth Espada whose Trepadora produces eight powerful tentacles for overwhelming attacks.
''')

BBS=parse('''
gin|Gin Ichimaru|Former Captains & Visored|The smiling former Squad 3 captain, whose deceptively short blade extends at terrifying speed.
tosen|Kaname Tosen|Former Captains & Visored|The blind former Squad 9 captain who follows Aizen in pursuit of his uncompromising vision of justice.
hiyori|Hiyori Sarugaki|Former Captains & Visored|The fiery former Squad 12 lieutenant and Visored, quick to challenge Shinji and wield her Hollow mask.
love|Love Aikawa|Former Captains & Visored|A laid-back Visored and former Squad 7 captain whose Tengumaru becomes an immense spiked club.
lisa|Lisa Yadomaru|Gotei 13 Captains|A cool-headed Visored and former Squad 8 lieutenant who later returns as that squad's captain.
hachigen|Hachigen Ushoda|Former Captains & Visored|A gentle Visored and former deputy Kido chief, specializing in intricate barriers and spatial spells.
mashiro|Mashiro Kuna|Gotei 13 Lieutenants|Kensei's energetic former lieutenant, a Visored who excels at sustained Hollow-mask combat and powerful kicks.
kaien|Kaien Shiba|Gotei 13 Lieutenants|The beloved former Squad 13 lieutenant whose courage and kindness leave a lasting impression on Rukia.
kotsubaki_kiyone|Kiyone Kotetsu & Sentaro Kotsubaki|Gotei 13 Officers|Ukitake's devoted Squad 13 officers; Kiyone later transfers to Squad 4 and becomes its lieutenant.
hanataro|Hanataro Yamada|Gotei 13 Officers|A timid but compassionate Squad 4 healer who helps Ichigo during the attempt to rescue Rukia.
kurumadani|Zennosuke Kurumadani|Gotei 13 Officers|The afro-haired Soul Reaper assigned to Karakura Town, often frustrated by his more powerful unofficial allies.
kukaku|Kukaku Shiba|Shiba Clan & Allies|The formidable Shiba clan leader and fireworks expert whose cannon carries Ichigo's party into Seireitei.
kon|Kon|Karakura Town & Allies|A modified soul living in a stuffed lion, alternating between comic mischief and unexpected loyalty.
jinta|Jinta Hanakari|Karakura Town & Allies|Urahara Shop's brash young assistant, a powerful fighter who usually carries a large metal club.
ururu|Ururu Tsumugiya|Karakura Town & Allies|The quiet girl working at Urahara Shop whose innocent manner conceals extraordinary combat capabilities.
tessai|Tessai Tsukabishi|Karakura Town & Allies|Urahara's reliable assistant and former Kido Corps commander, capable of exceptionally advanced spells.
kanonji|Don Kanonji|Karakura Town & Allies|A flamboyant television spiritualist whose genuine courage shines through his theatrical ghost-hunting persona.
ikumi|Ikumi Unagiya|Karakura Town & Allies|The tough, caring owner of Unagiya Shop and Ichigo's employer after he loses his Soul Reaper powers.
zangetsu|Zangetsu|Zanpakuto Spirits|The enigmatic spirit within Ichigo's inner world who guides his growth and reflects his complicated heritage.
dondochakka|Dondochakka Birstanne|Arrancar|Nelliel's anxious but devoted companion, a former Fraccion member who protects her in Hueco Mundo.
pesche|Pesche Guatiche|Arrancar|Nelliel's eccentric companion and former Fraccion, hiding loyalty and combat skills beneath his comic behavior.
lilinette|Lilynette Gingerbuck|Arrancar|Starrk's energetic companion and other half, sharing the power that becomes his Resurreccion, Los Lobos.
gantenbainne|Gantenbainne Mosqueda|Espada & Former Espada|The former 107th Privaron Espada, a proud fighter who confronts Chad with his Dragra gauntlets.
tesla|Tesla Lindocruz|Arrancar|Nnoitra's loyal Fraccion, whose Verruga transforms him into a towering boar-like warrior.
wonderweiss|Wonderweiss Margela|Arrancar|An unusual Arrancar engineered by Aizen to neutralize the flames of Yamamoto's Zanpakuto.
loly|Loly Aivirrne|Arrancar|A sharp-tempered Arrancar attendant in Aizen's palace whose Escolopendra releases corrosive poison.
emilou|Emilou Apacci|Arrancar|One of Harribel's Tres Bestias, a deer-like Arrancar known for her temper and fierce loyalty.
franceska|Franceska Mila Rose|Arrancar|The lion-themed member of Harribel's Tres Bestias, combining imposing strength with relentless loyalty.
cyan|Cyan Sung-Sun|Arrancar|The composed snake-themed member of the Tres Bestias, often teasing her more argumentative companions.
stark|Coyote Starrk|Espada & Former Espada|The first Espada, a reluctant, immensely powerful fighter whose Los Lobos releases twin guns and spirit wolves.
barragan|Baraggan Louisenbairn|Espada & Former Espada|The second Espada and former ruler of Hueco Mundo, whose power of decay embodies the inevitability of aging.
halibel|Tier Harribel|Espada & Former Espada|The third Espada, a reserved protector of her Fraccion who commands water through Tiburon.
ulquiorra|Ulquiorra Cifer|Espada & Former Espada|The detached fourth Espada whose confrontations with Ichigo challenge his understanding of the human heart.
nnoitora|Nnoitra Gilga|Espada & Former Espada|The fifth Espada, consumed by the pursuit of strength and armed with the many scythes of Santa Teresa.
grimmjow|Grimmjow Jaegerjaquez|Espada & Former Espada|The fierce sixth Espada and Ichigo's rival, whose Pantera unleashes predatory speed and destructive power.
zommari|Zommari Rureaux|Espada & Former Espada|The seventh Espada, whose Brujeria uses numerous eyes to seize control of an opponent's body.
szayelaporro|Szayelaporro Granz|Espada & Former Espada|The eighth Espada and a cruel scientist who treats opponents as subjects for his elaborate biological experiments.
aaroniero|Aaroniero Arruruerie|Espada & Former Espada|The ninth Espada, whose absorbed souls allow him to imitate others, including the fallen Kaien Shiba.
yammy|Yammy Llargo|Espada & Former Espada|The rage-driven Espada whose rank shifts from ten to zero when his Resurreccion unleashes immense size and strength.
ginjo|Kugo Ginjo|Fullbringers — Xcution|The leader of Xcution and first Substitute Soul Reaper, wielding the Fullbring Cross of Scaffold.
riruka|Riruka Dokugamine|Fullbringers — Xcution|An outspoken Xcution member whose Dollhouse lets her place people and objects inside things she finds adorable.
tsukishima|Shukuro Tsukishima|Fullbringers — Xcution|A calm, dangerous Fullbringer whose Book of the End inserts his presence into the past of whatever he cuts.
shishigawara|Moe Shishigawara|Fullbringers — Xcution|Tsukishima's devoted follower whose Jackpot Knuckle twists probability to make his punches improbably destructive.
jackie|Jackie Tristan|Fullbringers — Xcution|A pragmatic Xcution fighter whose Dirty Boots become stronger as they accumulate grime.
yukio|Yukio Hans Vorarlberna|Fullbringers — Xcution|A young gaming prodigy whose Invaders Must Die creates digital spaces he can control.
giriko|Giriko Kutsuzawa|Fullbringers — Xcution|Xcution's bartender, whose Time Tells No Lies imposes strict contracts and penalties on designated targets.
novel_aura|Aura Michibane|Fullbringers — Novels|A powerful Fullbringer associated with Xcution's religious movement, capable of extraordinary manipulation of matter.
novel_tokinada|Tokinada Tsunayashiro|Soul Society — Novels|A corrupt noble clan leader whose schemes threaten the fragile order of postwar Soul Society.
novel_hikone|Hikone Ubuginu|Soul Society — Novels|An artificially created hybrid serving Tokinada, whose innocent demeanor hides immense spiritual potential.
safwy_kuruyashiki|Kenpachi Kuruyashiki|Former Captains & Visored|The legendary seventh Kenpachi and former Squad 11 captain, feared for the overwhelming power of Gagaku Kairo.
safwy_azashiro|Kenpachi Azashiro|Former Captains & Visored|The eighth Kenpachi, a former Squad 11 captain whose Urozakuro enables extraordinary fusion with his surroundings.
novel_yamada|Seinosuke Yamada|Gotei 13 Lieutenants|Hanataro's older brother and former Squad 4 lieutenant, a highly capable healer with a calculating disposition.
''')

NARUTO=parse('''
chara002|Naruto Uzumaki|Team 7 & Hokage|The spirited Nine-Tails jinchuriki whose dream of becoming Hokage grows into a mission to end cycles of hatred.
chara009|Sasuke Uchiha|Team 7 & Uchiha Clan|Naruto's gifted rival, whose Sharingan and painful family history drive a turbulent search for justice.
chara017|Sakura Haruno|Team 7|A determined medical ninja whose precise chakra control gives her extraordinary healing skills and strength.
chara024|Kakashi Hatake|Team 7 & Hokage|The masked Copy Ninja who mentors Team 7 and later becomes the Hidden Leaf's Sixth Hokage.
chara079|Itachi Uchiha|Akatsuki & Uchiha Clan|A brilliant Uchiha prodigy whose apparent betrayal conceals a tragic devotion to his brother and village.
chara038|Hinata Hyuga|Team 8 & Hyuga Clan|A compassionate Byakugan user who develops the courage to follow her convictions and protect those she loves.
chara026|Rock Lee|Team Guy|A hardworking taijutsu specialist who pursues greatness through discipline despite lacking ninjutsu and genjutsu talent.
chara028|Neji Hyuga|Team Guy & Hyuga Clan|A gifted Gentle Fist fighter whose struggle against the Hyuga branch family's fate changes through his rivalry with Naruto.
chara030|Tenten|Team Guy|A weapons specialist skilled at summoning, controlling, and deploying a vast arsenal of ninja tools.
chara032|Ino Yamanaka|Team 10|A capable mind-transfer and sensory ninja who forms the Ino-Shika-Cho trio with Shikamaru and Choji.
chara034|Shikamaru Nara|Team 10|A reluctant genius whose shadow techniques and exceptional tactical judgment make him a vital village strategist.
chara036|Choji Akimichi|Team 10|A kindhearted Akimichi ninja who converts calories into strength through expansion and butterfly techniques.
chara039|Hanabi Hyuga|Hyuga Clan|Hinata's talented younger sister and a disciplined successor to the Hyuga clan's Gentle Fist tradition.
chara041|Kiba Inuzuka|Team 8|A bold tracker who fights alongside his ninja hound Akamaru with coordinated fang-and-claw techniques.
chara043|Shino Aburame|Team 8|A reserved insect-user who controls chakra-feeding beetles for tracking, defense, and carefully planned attacks.
chara044|Might Guy|Team Guy|Konoha's exuberant taijutsu master and Lee's mentor, willing to risk everything through the Eight Inner Gates.
chara045|Asuma Sarutobi|Team 10|The Third Hokage's son and Team 10's mentor, wielding chakra-infused trench knives and a quiet sense of responsibility.
chara046|Sai|Team 7 & Root|A former Root operative whose ink drawings become living creatures as he learns friendship and emotional expression.
chara047|Yamato|Team 7 & ANBU|An ANBU captain who uses Wood Release to lead Team 7 and help restrain Naruto's volatile tailed-beast power.
chara048|Iruka Umino|Hidden Leaf Village|The academy teacher who first recognizes Naruto as a person, becoming one of his most important emotional anchors.
chara049|Jiraiya|Legendary Sannin|A wandering sage and author who trains Naruto, gathers intelligence, and seeks a path toward lasting peace.
chara050|Tsunade|Legendary Sannin & Hokage|The legendary medical ninja and Fifth Hokage, renowned for powerful healing techniques and devastating strength.
chara051|Hashirama Senju|Hokage|The First Hokage and Hidden Leaf cofounder, whose Wood Release and ideals reshape the shinobi world.
chara052|Danzo Shimura|Root|The secretive leader of Root, willing to sacrifice others in pursuit of his uncompromising vision of village security.
chara053|Konohamaru Sarutobi|Hidden Leaf Village|The Third Hokage's determined grandson, inspired by Naruto to grow from mischievous student into a respected ninja.
chara054|Shisui Uchiha|Uchiha Clan|Itachi's trusted friend, famed for his speed and the extraordinarily subtle mind-control genjutsu Kotoamatsukami.
chara055|Minato Namikaze|Hokage|The Fourth Hokage, known as the Yellow Flash for his teleportation techniques, and Naruto's father.
chara056|Kushina Uzumaki|Uzumaki Clan & Jinchuriki|Naruto's strong-willed mother and the previous Nine-Tails jinchuriki, gifted with powerful sealing chains.
chara059|Rin Nohara|Team Minato|A compassionate medical ninja whose tragic fate profoundly shapes Kakashi and Obito's lives.
chara061|Gaara|Hidden Sand & Jinchuriki|The sand-wielding former One-Tail host who transforms from isolated weapon into the Fifth Kazekage.
chara064|Kankuro|Hidden Sand Village|Gaara's older brother, a skilled puppet master who uses concealed weapons and complex battlefield traps.
chara066|Temari|Hidden Sand Village|Gaara's sharp-witted older sister, whose enormous folding fan channels formidable Wind Release techniques.
chara067|Chiyo|Hidden Sand Village|An elderly puppet and medical expert whose knowledge of Sasori becomes crucial to rescuing Gaara.
chara068|Killer B|Hidden Cloud & Jinchuriki|The Eight-Tails host, a master swordsman and enthusiastic rapper who teaches Naruto how to cooperate with his tailed beast.
chara070|A — Fourth Raikage|Five Kage|The fiercely protective leader of the Hidden Cloud, famous for lightning armor and tremendous speed.
chara071|Darui|Hidden Cloud Village|The Fourth Raikage's reliable lieutenant, wielding Storm Release and black lightning before becoming the Fifth Raikage.
chara072|Onoki|Five Kage|The elderly Third Tsuchikage, whose Dust Release can disintegrate targets and whose experience guides the alliance.
chara073|Zabuza Momochi|Hidden Mist Swordsmen|The Demon of the Hidden Mist, a ruthless missing-nin whose partnership with Haku reveals a buried humanity.
chara074|Haku|Hidden Mist & Allies|Zabuza's devoted companion, a gentle yet deadly fighter who uses Ice Release to create mirrored prisons.
chara075|Mei Terumi|Five Kage|The Fifth Mizukage, whose Lava and Boil Release help her guide the Hidden Mist beyond its bloody past.
chara076|Karin|Taka|A perceptive Uzumaki sensory ninja whose unusual healing ability supports Sasuke's team.
chara077|Suigetsu Hozuki|Taka|A sharp-tongued swordsman who liquefies his body and dreams of reuniting the Seven Ninja Swordsmen's blades.
chara078|Jugo|Taka|A gentle man burdened by uncontrollable transformations, whose body naturally absorbs powerful nature energy.
chara080|Kisame Hoshigaki|Akatsuki|Itachi's formidable partner, a shark-like swordsman whose Samehada consumes chakra and complements his immense reserves.
chara081|Kakuzu|Akatsuki|A mercenary obsessed with money, extending his life and elemental arsenal through stolen hearts.
chara082|Hidan|Akatsuki|An immortal devotee of Jashin whose blood-linked rituals turn his own injuries against an opponent.
chara083|Deidara|Akatsuki|An explosive-clay artist who views fleeting destruction as the ultimate form of artistic expression.
chara084|Sasori|Akatsuki|A master puppeteer who transforms both bodies and himself into weapons in pursuit of everlasting art.
chara085|Pain|Akatsuki|The six bodies controlled by Nagato, presenting a godlike figure whose devastating power enforces his vision of peace.
chara086|Konan|Akatsuki|A founding Akatsuki member and Nagato's loyal companion, whose paper techniques conceal great precision and resolve.
chara090|Obito Uchiha|Akatsuki & Uchiha Clan|Kakashi's former teammate, whose grief leads him to manipulate the shinobi world through masks and the power of Kamui.
chara146|Madara Uchiha|Uchiha Clan|A legendary Uchiha leader whose rivalry with Hashirama and dream of imposed peace ignite a world-spanning conflict.
chara095|Kaguya Otsutsuki|Otsutsuki Clan|An ancient source of chakra on Earth, wielding terrifying dimensional powers and seeking to reclaim what she sees as hers.
chara096|Momoshiki Otsutsuki|Otsutsuki Clan|An Otsutsuki invader who absorbs and amplifies ninjutsu while pursuing the power contained in Earth's chakra.
chara097|Kinshiki Otsutsuki|Otsutsuki Clan|Momoshiki's powerful guardian, able to shape glowing chakra into an array of massive weapons.
chara098|Nagato|Akatsuki|A Rinnegan wielder shaped by war, controlling the Six Paths of Pain in an attempt to force the world to understand suffering.
chara100|Yugito Nii|Jinchuriki|The Hidden Cloud's disciplined Two-Tails host, capable of transforming into the powerful feline Matatabi.
chara101|Yagura Karatachi|Jinchuriki & Kage|The Three-Tails jinchuriki and Fourth Mizukage, whose reign becomes entangled with manipulation and the Bloody Mist.
chara102|Roshi|Jinchuriki|A wandering Hidden Stone ninja and Four-Tails host, using the molten power of Lava Release.
chara103|Han|Jinchuriki|The armored Five-Tails host from the Hidden Stone, whose steam-powered techniques enhance his physical strikes.
chara104|Utakata|Jinchuriki|The Six-Tails host, a wandering shinobi who uses deceptively delicate soap bubbles as versatile weapons.
chara105|Fu|Jinchuriki|The optimistic Seven-Tails host from the Hidden Waterfall, eager to make friends beyond her village.
chara107|Tobirama Senju|Hokage|The Second Hokage, a brilliant strategist and inventor of influential techniques including the Flying Thunder God.
chara108|Hiruzen Sarutobi|Hokage|The Third Hokage, known as the Professor for his command of numerous techniques and long service to Konoha.
chara110|Rasa|Five Kage|Gaara's father and Fourth Kazekage, who controls gold dust while making harsh decisions for the Hidden Sand.
chara111|A — Third Raikage|Five Kage|The legendary former Cloud leader whose extraordinary durability and piercing attacks earned immense respect.
chara112|Mu|Five Kage|The Second Tsuchikage, a stealth specialist who combines invisibility with the destructive power of Dust Release.
chara113|Gengetsu Hozuki|Five Kage|The Second Mizukage, whose mirages and explosive clone techniques make him a surprisingly difficult opponent.
chara114|Hanzo|Hidden Rain Village|The feared Salamander of the Rain, a poison-wielding warrior whose rule shapes the origins of the Akatsuki.
chara115|Mifune|Land of Iron|The leader of the samurai, combining disciplined swordsmanship with a commitment to impartial leadership.
chara116|Orochimaru|Legendary Sannin|A rogue genius obsessed with immortality and forbidden knowledge, conducting experiments to master every technique.
chara117|Kabuto Yakushi|Hidden Sound & Allies|A gifted medical ninja and spy whose search for identity leads him from Orochimaru's service to dangerous independence.
chara120|Kimimaro Kaguya|Hidden Sound Village|Orochimaru's fiercely loyal follower, able to manipulate his bones into an arsenal of lethal weapons.
chara121|Jirobo|Sound Four|The strongest-looking member of the Sound Four, using Earth Release barriers to trap foes and drain their chakra.
chara122|Sakon & Ukon|Sound Four|Twin members of the Sound Four who can merge their bodies and invade an opponent's cells.
chara123|Kidomaru|Sound Four|A calculating six-armed ninja whose chakra-infused webs and arrows turn battles into deadly hunting games.
chara124|Tayuya|Sound Four|A foul-tempered Sound Four member who controls monstrous summons and powerful genjutsu through her flute.
chara018|Boruto Uzumaki|Next Generation|Naruto's talented son, learning to define his own path while confronting the legacy and dangers surrounding his family.
chara021|Sarada Uchiha|Next Generation|Sasuke and Sakura's ambitious daughter, combining Sharingan insight with a dream of becoming Hokage.
chara023|Mitsuki|Next Generation|Orochimaru's synthetic son, a calm young ninja who joins Boruto and Sarada while exploring his own identity.
new13|Kurenai Yuhi|Team 8|The genjutsu specialist who mentors Hinata, Kiba, and Shino, known for her perceptiveness and care for her students.
new11|Hagoromo Otsutsuki|Otsutsuki Clan|The Sage of Six Paths, whose teachings and division of the Ten-Tails' chakra shape the shinobi world's history.
new01|Asura Otsutsuki|Otsutsuki Clan|Hagoromo's younger son, whose belief in cooperation becomes the foundation of a legacy continued by Naruto.
new02|Indra Otsutsuki|Otsutsuki Clan|Hagoromo's gifted elder son, whose faith in individual power begins a rivalry echoed through generations.
new06|Kawaki|Next Generation|A boy raised as a vessel for Kara who finds a new family with Naruto and a complicated bond with Boruto.
new07|Jigen|Kara|The austere leader of Kara, serving as the vessel through which Isshiki Otsutsuki pursues his plans.
new08|Delta|Kara|A confrontational cyborg fighter whose enhanced body combines overwhelming strength with destructive eye beams.
new09|Boro|Kara|A towering Kara operative whose regenerative body and infectious mist hide a dangerous tactical vulnerability.
new10|Koji Kashin|Kara|A mysterious masked shinobi with toad techniques and a hidden connection to one of Konoha's greatest heroes.
new12|Isshiki Otsutsuki|Otsutsuki Clan|An ancient Otsutsuki whose shrinking and storage abilities make him a formidable threat to Naruto's world.
''')

BSD=parse('''
1|Atsushi Nakajima|Armed Detective Agency|A compassionate young detective whose Beast Beneath the Moonlight transforms him into a powerful white tiger.
2|Osamu Dazai|Armed Detective Agency|A former Port Mafia executive and elusive detective whose touch nullifies supernatural abilities.
3|Doppo Kunikida|Armed Detective Agency|An exacting idealist whose notebook manifests written objects through his ability, The Matchless Poet.
4|Ranpo Edogawa|Armed Detective Agency|The Agency's brilliant detective, solving baffling crimes through extraordinary observation and deduction.
5|Junichiro Tanizaki|Armed Detective Agency|A gentle Agency member whose Light Snow creates convincing illusions to hide allies and deceive enemies.
6|Kenji Miyazawa|Armed Detective Agency|An optimistic country boy whose Undefeated by the Rain grants enormous strength when he is hungry.
7|Akiko Yosano|Armed Detective Agency|The Agency's formidable physician, whose Thou Shalt Not Die restores people from otherwise fatal injuries.
8|Kyoka Izumi|Armed Detective Agency|A former Port Mafia assassin seeking a new life, accompanied by the lethal swordswoman spirit Demon Snow.
9|Yukichi Fukuzawa|Armed Detective Agency|The Agency's principled president, whose All Men Are Equal helps his subordinates regulate their abilities.
10|Ryunosuke Akutagawa|Port Mafia|A ruthless Mafia fighter whose Rashomon transforms his coat into a destructive, shadow-like beast.
11|Chuya Nakahara|Port Mafia|A fiery Port Mafia executive who manipulates gravity through Upon the Tainted Sorrow.
12|Motojiro Kajii|Port Mafia|An eccentric scientist whose Lemon Bomb protects him from the explosions of his signature lemon-shaped weapons.
13|Koyo Ozaki|Port Mafia|An elegant Mafia executive whose Golden Demon summons a sword-wielding spirit and whose past shapes her protectiveness toward Kyoka.
14|Ichiyo Higuchi|Port Mafia|Akutagawa's devoted subordinate, an armed operative whose loyalty often exceeds her confidence.
15|Elise|Port Mafia|The childlike manifestation of Mori's Vita Sexualis ability, capable of fighting under his direction.
16|Ogai Mori|Port Mafia|The calculating Mafia boss and former physician, prepared to make brutal choices to preserve his organization's power.
17|Francis Scott Key Fitzgerald|The Guild|The Guild's wealthy leader, whose Great Fitzgerald converts spent money into physical power.
18|Lucy Maud Montgomery|The Guild & Allies|A former Guild operative whose Anne of Abyssal Red creates an alternate room that can shelter allies or trap enemies.
19|Edgar Allan Poe|The Guild & Allies|A mystery writer and Ranpo's rival whose Black Cat in the Rue Morgue draws readers into the worlds of his stories.
20|Fyodor Dostoevsky|Decay of Angels|A secretive mastermind associated with Crime and Punishment, manipulating factions in pursuit of a world without ability users.
21|Nikolai Gogol|Decay of Angels|An unpredictable performer whose Overcoat transports people and objects through spatial portals.
22|Sigma|Decay of Angels|The manager of the Sky Casino, whose touch exchanges information and whose deepest wish is a place to belong.
23|Bram Stoker|Decay of Angels|A vampiric ability user whose power becomes a devastating weapon when others force him into their schemes.
24|Mushitaro Oguri|Unaffiliated & Allies|A troubled ability user whose Perfect Crime can erase evidence and conceal the truth behind criminal acts.
25|Saigiku Jono|Hunting Dogs|A blind military investigator with heightened senses who can disperse his body into particles.
26|Tetcho Suehiro|Hunting Dogs|A disciplined swordsman whose Plum Blossoms in Snow alters his blade's size and trajectory.
27|Michizo Tachihara|Hunting Dogs & Port Mafia|An undercover Hunting Dogs officer whose metal-manipulating ability contrasts with his conflicted loyalty to the Mafia.
28|Teruko Okura|Hunting Dogs|The formidable Hunting Dogs vice-captain, whose Gasp of the Soul manipulates the ages of people she touches.
29|Ochi Fukuchi|Hunting Dogs & Decay of Angels|A celebrated military commander whose immense swordsmanship conceals his role as the mastermind Kamui.
32|Sakunosuke Oda|Port Mafia — Dark Era|A former assassin who refuses to kill, using Flawless to glimpse immediate danger and dreaming of becoming a novelist.
old:tanizaki-naomi|Naomi Tanizaki|Armed Detective Agency|Junichiro's affectionate younger sister, a civilian Agency assistant who supports its investigations and daily work.
old:yumeno-qsaku|Kyusaku Yumeno|Port Mafia|The dangerous young ability user known as Q, whose Dogra Magra inflicts a terrifying mind-control curse.
old:john-s|John Steinbeck|The Guild|A practical Guild fighter whose Grapes of Wrath connects his body to plants and vast networks of roots.
old:lovecraft|H. P. Lovecraft|The Guild|An inscrutable Guild associate whose monstrous transformations are something stranger than an ordinary ability.
old:nathaniel-h|Nathaniel Hawthorne|The Guild|A religious Guild operative whose Scarlet Letter transforms his blood into offensive written symbols.
old:margaret-m|Margaret Mitchell|The Guild|A proud Guild member whose Gone with the Wind uses wind to weather and disintegrate material.
old:mark-t|Mark Twain|The Guild|A cheerful Guild sniper whose tiny companions Huck Finn and Tom Sawyer guide his long-range shots.
old:tayama-katai|Katai Tayama|Armed Detective Agency — Allies|A reclusive former Agency member whose Futon gives him extraordinary control over nearby electronics.
dark:sakaguchi-ango|Ango Sakaguchi|Special Division for Unusual Powers|A government intelligence officer whose Discourse on Decadence reads the memories embedded in objects.
''')

def character(franchise, row, kind):
    key,name,section,desc=row
    existing=old[franchise['id']].get(name)
    prefix='bungo' if franchise['id']=='bungo-stray-dogs' else franchise['id']
    ident=existing['id'] if existing else prefix+'-'+slug(name)
    if existing:
        result=dict(existing)
    else:
        if kind=='bleach':
            source='https://bleach-anime.com/en/character/'
            image='https://bleach-anime.com/assets/img/character/chara_'+key+'.png'
        elif kind=='bbs':
            source='https://www.bleach-bravesouls.com/en/character/'+key+'.html'
            html=fetch(source).decode('utf-8')
            path=re.search(r'src="([^\"]+/appearance/[^\"]+\.png)"',html).group(1)
            image='https://www.bleach-bravesouls.com'+path
        elif kind=='naruto':
            source='https://naruto-game-sc.bn-ent.net/character/detail.php?c='+key
            image='https://naruto-game-sc.bn-ent.net/images/character/detail/'+key+'/ill.png'
            if key=='chara085':image=image.replace('/ill.png','/ill_sp.png')
        else:
            if key.startswith(('old:','dark:')):
                k=key.split(':')[1]
                source='https://bungo-stray-dogs.jp/tv/character/?character='+k
                if k=='tayama-katai':source='https://bungo-stray-dogs.jp/character/?character='+k
                if key.startswith('dark:'):source+='&season=kuro'
                html=fetch(source).decode('utf-8')
                match=re.search(r'src="(https://bungo-stray-dogs.jp/images/character/[^\"]+/body[^\"]+\.png)"',html)
                if not match:raise ValueError('No artwork for '+name+' '+source)
                image=match.group(1)
            else:
                source='https://bungosd.com/character/'+key+'.html'
                image='https://bungosd.com/assets/img/character/chara_detail_'+key+'.png'
        filename=ident+'.png'
        result=dict(id=ident,name=name,image=download(image,filename),franchise=franchise['name'],sourceUrl=source,imageSource=image,imageFit='contain')
    result.update(description=desc,section=section)
    print('OK',name.encode('ascii','replace').decode(),flush=True)
    return result

failures=[]
for franchise, rows,kind in [(data[0],BLEACH,'bleach'),(data[0],BBS,'bbs'),(data[1],NARUTO,'naruto'),(data[2],BSD,'bsd')]:
    def process(row):
        try:return character(franchise,row,kind)
        except Exception as e:
            failures.append((franchise['name'],row[1],str(e)));print('FAILED',row[1],str(e),flush=True);return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(process,rows))
    if kind=='bbs':franchise['characters'].extend(c for c in results if c)
    else:franchise['characters']=[c for c in results if c]
    (CACHE/('expanded-'+kind+'.json')).write_text(json.dumps([c for c in results if c],ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'data/anime.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(CACHE/'expansion-failures.json').write_text(json.dumps(failures,indent=2),encoding='utf-8')
print(json.dumps({'counts':{f['name']:len(f['characters']) for f in data},'failures':failures}),flush=True)
