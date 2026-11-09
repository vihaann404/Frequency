"""Curated catalogue expansion; preserve initial IDs and use verified character artwork."""
import concurrent.futures
import json
import pathlib
import re
import time
import unicodedata
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'public/assets/screen'
CACHE = json.loads((ROOT/'scripts/screen-tvmaze-cache.json').read_text(encoding='utf8'))

BB_ROWS = '''
breaking-bad|Skyler White|Skyler White|Breaking Bad|Walter's wife, a sharp bookkeeper who must navigate the danger and deception surrounding her family.
breaking-bad|Walter White Jr.|Walter White Jr.|Breaking Bad|Walter and Skyler's teenage son, also known as Flynn, who values his family and idolizes his uncle Hank.
breaking-bad|Hank Schrader|Hank Schrader|Breaking Bad|A determined DEA agent and Walter's brother-in-law whose investigation brings him closer to Heisenberg.
breaking-bad|Marie Schrader|Marie Schrader|Breaking Bad|Skyler's outspoken sister and Hank's devoted wife, whose loyalty is tested by the family's secrets.
breaking-bad|Todd Alquist|Todd Alquist|Breaking Bad|A polite but chillingly remorseless criminal who becomes involved in Walter's operation.
breaking-bad|Lydia Rodarte-Quayle|Lydia Rodarte-Quayle|Breaking Bad / Better Call Saul|A logistics executive whose international connections make her valuable to Gus and Walter.
breaking-bad|Steven Gomez|Steven Gomez|Breaking Bad|Hank's trusted DEA partner, balancing dry humour with patient investigative work.
breaking-bad|Skinny Pete|Skinny Pete|Breaking Bad|Jesse's loyal friend, a streetwise dealer who repeatedly shows up when Jesse needs help.
breaking-bad|Brandon "Badger" Mayhew|Badger|Breaking Bad|Jesse's enthusiastic, talkative friend and small-time dealer with a knack for getting into trouble.
breaking-bad|Ted Beneke|Ted Beneke|Breaking Bad|Skyler's former employer, whose struggling business and tax problems entangle him with the Whites.
breaking-bad|Huell Babineaux|Huell Babineaux|Breaking Bad / Better Call Saul|Saul's imposing but easygoing bodyguard, skilled at lifting items without attracting attention.
breaking-bad|Jane Margolis|Jane Margolis|Breaking Bad|An artist and recovering addict who becomes Jesse's landlord and romantic partner.
breaking-bad|Francesca|Francesca Liddy|Breaking Bad / Better Call Saul|Jimmy and Kim's receptionist who later manages the chaotic front desk of Saul Goodman's practice.
breaking-bad|Andrea Cantillo|Andrea Cantillo|Breaking Bad|A recovering addict and mother who forms a close relationship with Jesse.
breaking-bad|Brock|Brock Cantillo|Breaking Bad|Andrea's young son, whose bond with Jesse gives him a glimpse of a life beyond crime.
breaking-bad|Victor|Victor|Breaking Bad / Better Call Saul|A watchful enforcer in Gus Fring's organization who oversees sensitive operations.
breaking-bad|Gale Boetticher|Gale Boetticher|Breaking Bad / Better Call Saul|A cultured chemist recruited to work in Gus's laboratory, fascinated by the science of his craft.
breaking-bad|Jack Welker|Jack Welker|Breaking Bad|Todd's uncle and the violent leader of a criminal gang that becomes involved in Walter's plans.
breaking-bad|Leonel Salamanca|Leonel Salamanca|Breaking Bad / Better Call Saul|One of the silent Salamanca cousins, a relentless cartel enforcer devoted to his family.
breaking-bad|Marco Salamanca|Marco Salamanca|Breaking Bad / Better Call Saul|Leonel's twin brother and partner, recognizable for his quiet intensity and skull-tipped boots.
breaking-bad|Gretchen Schwartz|Gretchen Schwartz|Breaking Bad|Walter's former research partner, whose shared history with him shadows the success of Gray Matter.
breaking-bad|Elliott Schwartz|Elliott Schwartz|Breaking Bad|A co-founder of Gray Matter Technologies and Walter's former friend, now married to Gretchen.
breaking-bad|Patrick Kuby|Patrick Kuby|Breaking Bad|A resourceful associate of Saul Goodman who handles surveillance, intimidation, and other questionable jobs.
breaking-bad|Tuco Salamanca|Tuco Salamanca|Breaking Bad / Better Call Saul|An unpredictable cartel distributor whose explosive temper makes every negotiation dangerous.
breaking-bad|Combo|Combo|Breaking Bad|Christian Ortega, a longtime friend of Jesse's who joins his street-level distribution crew.
breaking-bad|Donald Margolis|Donald Margolis|Breaking Bad|Jane's concerned father and an air traffic controller struggling to support his daughter's recovery.
breaking-bad|Krazy-8|Domingo "Krazy-8" Molina|Breaking Bad / Better Call Saul|A young Albuquerque dealer whose connections span the Salamanca operation and Walter's early criminal career.
breaking-bad|Old Joe|Old Joe|Breaking Bad|A salvage-yard owner whose practical ingenuity and legal knowledge help Walter and Jesse out of trouble.
breaking-bad|Ed|Ed Galbraith|Breaking Bad / Better Call Saul|A vacuum-repair shop owner who secretly specializes in giving fugitives new identities.
breaking-bad|Emilio|Emilio Koyama|Breaking Bad|Jesse's former partner and Krazy-8's cousin, involved in Walter's first encounter with the drug trade.
breaking-bad|Wendy|Wendy|Breaking Bad / Better Call Saul|A local woman familiar with Albuquerque's criminal underworld who becomes part of several risky schemes.
breaking-bad|Kaylee|Kaylee Ehrmantraut|Breaking Bad / Better Call Saul|Mike's granddaughter, whose future drives many of his difficult decisions.
better-call-saul|Howard Hamlin|Howard Hamlin|Better Call Saul|The polished managing partner of Hamlin, Hamlin & McGill, caught in the McGill brothers' conflict.
better-call-saul|Ignacio "Nacho" Varga|Nacho Varga|Better Call Saul|A capable Salamanca lieutenant trying to escape the cartel while protecting his father.
better-call-saul|Chuck McGill|Chuck McGill|Better Call Saul|Jimmy's older brother, a celebrated lawyer whose rigid principles conceal a deeply troubled relationship with him.
better-call-saul|Eduard "Lalo" Salamanca|Lalo Salamanca|Better Call Saul|A charming, perceptive Salamanca operator whose easy smile masks a ruthless and calculating mind.
better-call-saul|Hector Salamanca|Hector Salamanca|Breaking Bad / Better Call Saul|The fearsome Salamanca patriarch, fiercely protective of his family's standing within the cartel.
better-call-saul|Stacey Ehrmantraut|Stacey Ehrmantraut|Better Call Saul|Mike's widowed daughter-in-law, raising Kaylee while trying to build a secure life in Albuquerque.
better-call-saul|Tyrus Kitt|Tyrus Kitt|Breaking Bad / Better Call Saul|A disciplined lieutenant and surveillance expert who carries out Gus Fring's instructions.
better-call-saul|Paige Novick|Paige Novick|Better Call Saul|Mesa Verde's senior counsel, working closely with Kim on the bank's expanding legal needs.
better-call-saul|Rick Schweikart|Rich Schweikart|Better Call Saul|The experienced head of Schweikart & Cokely, a measured opponent and later professional ally of Kim.
better-call-saul|Clifford Main|Clifford Main|Better Call Saul|The principled leader of Davis & Main who gives Jimmy a chance at a prestigious legal career.
better-call-saul|Kevin Wachtell|Kevin Wachtell|Better Call Saul|Mesa Verde's determined chief executive, committed to expanding the family banking business.
better-call-saul|Juan Bolsa|Juan Bolsa|Breaking Bad / Better Call Saul|A cartel leader who mediates between Gus Fring, the Salamancas, and Don Eladio.
better-call-saul|DDA Bill Oakley|Bill Oakley|Better Call Saul|A courthouse regular and deputy district attorney whose career repeatedly intersects with Jimmy's.
better-call-saul|Manuel Varga|Manuel Varga|Better Call Saul|Nacho's hardworking father, an upholstery-shop owner who refuses to accept his son's criminal life.
better-call-saul|Werner Ziegler|Werner Ziegler|Better Call Saul|A German engineer brought to Albuquerque to supervise an unusually secretive underground construction project.
better-call-saul|Craig Kettleman|Craig Kettleman|Better Call Saul|A county treasurer whose missing public funds become an early challenge for Jimmy's practice.
better-call-saul|Betsy Kettleman|Betsy Kettleman|Better Call Saul|Craig's forceful wife, determined to control her family's legal strategy and public image.
better-call-saul|Don Eladio|Don Eladio|Breaking Bad / Better Call Saul|The powerful cartel boss whose favour keeps rival operators competing for influence.
better-call-saul|Lyle|Lyle|Better Call Saul|A conscientious Los Pollos Hermanos employee who takes Gus's exacting restaurant standards seriously.
'''

GOT_ROWS = '''
Ser Jaime Lannister|Jaime Lannister|House Lannister|A gifted knight of the Kingsguard whose infamous past clashes with his search for honour.
Ser Jorah Mormont|Jorah Mormont|House Targaryen|An exiled Northern knight who becomes a devoted adviser and protector to Daenerys.
Theon Greyjoy|Theon Greyjoy|House Greyjoy|Raised among the Starks, Theon struggles to reconcile loyalty to his foster family with his Ironborn heritage.
Samwell Tarly|Samwell Tarly|The Night's Watch|A thoughtful recruit whose curiosity, friendship, and courage make him one of Jon's closest allies.
Lord Varys|Varys|The Small Council|A master of information whose network of informants reaches across the Seven Kingdoms.
Petyr "Littlefinger" Baelish|Petyr Baelish|House Baelish|A calculating political climber who turns secrets, debts, and rivalries into opportunities.
Brienne of Tarth|Brienne of Tarth|House Tarth|A formidable warrior whose personal code of honour matters more to her than noble approval.
Davos Seaworth|Davos Seaworth|House Baratheon|A former smuggler turned trusted adviser, offering practical wisdom and an unusually steady conscience.
Bran Stark|Bran Stark|House Stark|The young son of Winterfell discovers a mysterious connection to visions and the ancient magic of the North.
Missandei|Missandei|House Targaryen|A gifted interpreter who becomes Daenerys's confidante and helps bridge languages and cultures.
Sandor Clegane|Sandor Clegane|House Clegane|Known as the Hound, this scarred warrior hides a complicated conscience behind his harsh exterior.
Bronn|Bronn|Westeros|A quick-witted sellsword whose fighting skill and appetite for advancement take him into noble company.
Grey Worm|Grey Worm|House Targaryen|The chosen commander of the Unsullied, a disciplined soldier learning what freedom means.
Tormund Giantsbane|Tormund Giantsbane|The Free Folk|A fearless and outspoken Free Folk leader who becomes an important ally beyond the Wall.
Melisandre|Melisandre|The Faith of R'hllor|A red priestess whose visions and faith in the Lord of Light shape her powerful ambitions.
Lord Tywin Lannister|Tywin Lannister|House Lannister|The formidable Lannister patriarch, obsessed with preserving his family's influence and legacy.
Margaery Tyrell|Margaery Tyrell|House Tyrell|A politically astute noblewoman whose warmth and public generosity help her navigate the royal court.
Prince Joffrey Baratheon|Joffrey Baratheon|House Baratheon|A volatile young prince whose cruelty and entitlement make royal power especially dangerous.
Gilly|Gilly|The Free Folk|A young woman from beyond the Wall who escapes a cruel household with Sam's help.
Lady Catelyn Stark|Catelyn Stark|House Stark|The lady of Winterfell, fiercely devoted to her children and the alliances that might keep them safe.
Tommen Baratheon|Tommen Baratheon|House Baratheon|Cersei's gentler younger son, caught between powerful people seeking to guide the crown.
Gendry|Gendry|Westeros|An apprentice blacksmith whose hidden parentage draws him into the struggles of noble houses.
Stannis Baratheon|Stannis Baratheon|House Baratheon|Robert's stern brother, convinced that duty and lawful succession give him the strongest claim to rule.
Robb Stark|Robb Stark|House Stark|Ned's eldest son, thrust into leadership as the North rallies around its young wolf.
Lord Roose Bolton|Roose Bolton|House Bolton|A cold and calculating Northern lord whose quiet manner conceals ruthless political instincts.
Daario Naharis|Daario Naharis|House Targaryen|A confident mercenary captain who offers his blades and allegiance to Daenerys.
Shae|Shae|King's Landing|Tyrion's resourceful companion, drawn into the secrets and dangers of life at the royal court.
Ramsay Snow|Ramsay Bolton|House Bolton|Roose Bolton's sadistic son, eager to secure status through manipulation and violence.
Jaqen H'ghar|Jaqen H'ghar|The Faceless Men|An enigmatic man associated with Braavos's secretive order of assassins and Arya's training.
Ygritte|Ygritte|The Free Folk|A bold Free Folk archer whose fierce independence challenges Jon's loyalties and assumptions.
Ellaria Sand|Ellaria Sand|Dorne|Oberyn Martell's passionate partner, deeply protective of their family and Dornish identity.
High Sparrow|High Sparrow|The Faith of the Seven|An austere religious leader whose growing following threatens the established powers of King's Landing.
Lord Eddard Stark|Ned Stark|House Stark|The honourable lord of Winterfell, called south to serve as Hand of the King.
Lord Commander Jeor Mormont|Jeor Mormont|The Night's Watch|The seasoned Lord Commander of the Night's Watch, preparing his brothers for dangers beyond the Wall.
King Robert Baratheon|Robert Baratheon|House Baratheon|A once-great warrior whose victory won the throne but left him ill-suited to governing a divided realm.
Viserys Targaryen|Viserys Targaryen|House Targaryen|Daenerys's embittered older brother, determined to reclaim the throne he believes belongs to him.
Podrick Payne|Podrick Payne|Westeros|A loyal young squire whose modesty and perseverance win the trust of unlikely mentors.
Eddison Tollett|Eddison Tollett|The Night's Watch|A dependable brother of the Watch, known as Dolorous Edd for his bleak and dry sense of humour.
Grand Maester Pycelle|Pycelle|The Small Council|The court's long-serving Grand Maester, balancing learned authority with loyalties of his own.
Hodor|Hodor|House Stark|A gentle stablehand at Winterfell whose strength and devotion make him essential to Bran's journey.
Ser Barristan Selmy|Barristan Selmy|House Targaryen|A legendary knight of the Kingsguard whose long service is guided by a commitment to honour.
Ser Gregor Clegane|Gregor Clegane|House Clegane|The Mountain is a towering and brutal knight, feared as one of House Lannister's most dangerous weapons.
Ser Loras Tyrell|Loras Tyrell|House Tyrell|The celebrated Knight of Flowers, admired for his tournament skill and close ties to Renly Baratheon.
Qyburn|Qyburn|King's Landing|A former maester whose unsettling experiments earn him the patronage of powerful figures at court.
Alliser Thorne|Alliser Thorne|The Night's Watch|The harsh master-at-arms at Castle Black, a veteran who distrusts Jon's unconventional leadership.
Lady Olenna Tyrell|Olenna Tyrell|House Tyrell|The sharp-tongued Queen of Thorns, a shrewd matriarch devoted to protecting her family's future.
Yara Greyjoy|Yara Greyjoy|House Greyjoy|A bold Ironborn captain who commands loyal raiders and seeks to lead her people.
Meera Reed|Meera Reed|House Reed|A skilled hunter and devoted sister who protects Bran on his journey beyond familiar lands.
Rickon Stark|Rickon Stark|House Stark|The youngest Stark child, forced to flee Winterfell as war overwhelms his family.
Maester Luwin|Maester Luwin|House Stark|Winterfell's wise maester and teacher, caring for the Stark children through a time of upheaval.
Osha|Osha|The Free Folk|A captured Free Folk woman who becomes an unexpected protector of Bran and Rickon.
Princess Myrcella Baratheon|Myrcella Baratheon|House Baratheon|Cersei's daughter, sent to Dorne as part of an alliance between the crown and House Martell.
Lord Beric Dondarrion|Beric Dondarrion|Brotherhood Without Banners|A knight who leads an outlaw brotherhood protecting common people amid the devastation of war.
Maester Aemon|Maester Aemon|The Night's Watch|The elderly maester of Castle Black, offering hard-earned wisdom to Jon and Sam.
Thoros of Myr|Thoros of Myr|Brotherhood Without Banners|A red priest and companion of Beric Dondarrion, whose faith finds unexpected power.
Jojen Reed|Jojen Reed|House Reed|A young greenseer whose prophetic dreams draw him into Bran's mysterious destiny.
Shireen Baratheon|Shireen Baratheon|House Baratheon|Stannis's kind and curious daughter, who loves books and befriends Davos.
Euron Greyjoy|Euron Greyjoy|House Greyjoy|A ruthless seafarer whose return to the Iron Islands brings a dangerous new bid for power.
Khal Drogo|Khal Drogo|The Dothraki|A powerful Dothraki warlord whose marriage to Daenerys changes the direction of her life.
Lyanna Mormont|Lyanna Mormont|House Mormont|The young lady of Bear Island, whose direct speech and resolve command the respect of older lords.
Prince Oberyn Martell|Oberyn Martell|House Martell|The charismatic Red Viper of Dorne, a skilled fighter seeking justice for his family.
The Night King|The Night King|The White Walkers|The mysterious leader of the White Walkers, commanding an army of the dead from the frozen North.
Lord Walder Frey|Walder Frey|House Frey|The calculating lord of the Twins, whose strategically placed crossing gives him leverage over greater houses.
Mance Rayder|Mance Rayder|The Free Folk|A former brother of the Watch who unites the Free Folk as the King-Beyond-the-Wall.
Lord Renly Baratheon|Renly Baratheon|House Baratheon|Robert's charming youngest brother, using popularity and powerful alliances to pursue his own claim to the throne.
Lysa Arryn Tully|Lysa Arryn|House Arryn|The protective lady of the Eyrie, whose isolation and suspicions shape the Vale's role in the war.
Benjen Stark|Benjen Stark|The Night's Watch|Ned's younger brother and First Ranger of the Watch, familiar with the dangerous lands beyond the Wall.
Lord Edmure Tully|Edmure Tully|House Tully|Catelyn's younger brother, trying to defend the Riverlands while navigating the demands of greater commanders.
Ser Brynden "Blackfish" Tully|Brynden Tully|House Tully|The Blackfish is an experienced knight and stubborn defender of Riverrun.
Robin Arryn|Robin Arryn|House Arryn|The young lord of the Vale, raised under his mother's close and often overprotective care.
Prince Doran Martell|Doran Martell|House Martell|Dorne's cautious ruling prince, seeking to preserve peace despite the anger within his own family.
Trystane Martell|Trystane Martell|House Martell|Doran's son and Myrcella's betrothed, hoping that affection can outlast the politics around them.
Hot Pie|Hot Pie|Westeros|Arya's former travelling companion, a friendly young baker whose talents offer a life away from war.
Yoren|Yoren|The Night's Watch|A recruiter for the Watch who helps Arya escape King's Landing under a hidden identity.
Olly|Olly|The Night's Watch|A Northern boy who takes refuge at Castle Black after violence destroys his home.
Obara Sand|Obara Sand|Dorne|Oberyn's eldest daughter, a formidable spear fighter among the Sand Snakes.
Nymeria Sand|Nymeria Sand|Dorne|One of Oberyn's daughters, a poised and dangerous member of the Sand Snakes who fights with a whip.
Tyene Sand|Tyene Sand|Dorne|Ellaria and Oberyn's daughter, known for her skill with poisons and loyalty to her family.
Septa Unella|Septa Unella|The Faith of the Seven|A stern septa who enforces the High Sparrow's discipline without sympathy for noble privilege.
Ser Rodrik Cassel|Rodrik Cassel|House Stark|Winterfell's loyal master-at-arms, who trained the Stark children and serves their family in wartime.
Grenn|Grenn|The Night's Watch|A strong and dependable member of Jon's circle at Castle Black, growing from recruit into a trusted brother.
Pypar|Pypar|The Night's Watch|Known as Pyp, a quick-witted recruit and friend of Jon and Sam at the Wall.
Lancel Lannister|Lancel Lannister|House Lannister / The Faith|A young Lannister courtier whose search for redemption draws him toward the Faith Militant.
Ser Kevan Lannister|Kevan Lannister|House Lannister|Tywin's steady younger brother, a seasoned administrator and loyal servant of his house.
Lord Mace Tyrell|Mace Tyrell|House Tyrell|The lord of Highgarden and Margaery's father, eager to secure a prominent place for his family at court.
Randyll Tarly|Randyll Tarly|House Tarly|A severe and respected military commander whose rigid expectations shape his relationship with Sam.
Dickon Tarly|Dickon Tarly|House Tarly|Sam's younger brother and Randyll's favoured heir, trained to carry on the family's martial tradition.
Craster|Craster|Beyond the Wall|An isolated and cruel homesteader whose uneasy arrangement with the Watch hides darker allegiances.
Talisa Maegyr|Talisa Maegyr|The North|A healer from Volantis who meets Robb Stark while treating wounded soldiers.
Selyse Baratheon|Selyse Baratheon|House Baratheon|Stannis's wife, whose fierce devotion to the Lord of Light gives Melisandre a powerful supporter.
The Waif|The Waif|The Faceless Men|A severe trainee in the House of Black and White who challenges Arya's commitment and abilities.
'''

GOT_EXTRA = '''
Balon Greyjoy|House Greyjoy|The proud lord of the Iron Islands, determined to restore his people's independence through conquest.
Syrio Forel|Braavos / King's Landing|A former First Sword of Braavos who teaches Arya the swift and precise art of water dancing.
Drogon|House Targaryen / Dragons|Daenerys's black-and-red dragon, the largest of her three companions and a powerful symbol of her return.
Rhaegal|House Targaryen / Dragons|The green dragon named for Daenerys's brother Rhaegar, raised alongside Drogon and Viserion.
Viserion|House Targaryen / Dragons|Daenerys's pale-gold dragon, named in memory of her brother Viserys.
Ghost|House Stark / Direwolves|Jon Snow's white direwolf, a silent and fiercely loyal companion at and beyond the Wall.
Nymeria (direwolf)|House Stark / Direwolves|Arya's grey direwolf, named after a warrior queen and known for her independent spirit.
Summer|House Stark / Direwolves|Bran's protective direwolf, sharing a bond that becomes increasingly important to his strange abilities.
Grey Wind|House Stark / Direwolves|Robb Stark's swift direwolf, fighting beside him as the Northern army goes to war.
Lady|House Stark / Direwolves|Sansa's gentle direwolf, brought south with the Stark household at the start of their journey.
Shaggydog|House Stark / Direwolves|Rickon's black-furred direwolf, fiercely protective of the youngest Stark child.
'''

LOTR_ROWS = '''
Bilbo Baggins|Bilbo Baggins from The Hobbit Wallpaper.jpg|The Hobbit|An unassuming hobbit who joins Thorin's quest as a burglar and discovers a ring with a far greater history.
Gimli|Gimli.png|The Fellowship|A proud dwarf of the Lonely Mountain whose axe, endurance, and friendship help hold the Fellowship together.
Meriadoc Brandybuck|Merry1.jpg|The Fellowship|Frodo's perceptive friend, known as Merry, who finds unexpected courage far from the Shire.
Peregrin Took|Pippin Took profile.jpg|The Fellowship|The youngest hobbit in the Fellowship, whose curiosity matures into loyalty and bravery.
Boromir|Seanbean boromir.jpg|The Fellowship|Gondor's valiant captain, torn between defending his people and resisting the Ring's temptation.
Arwen|Arwen - The Fellowship Of The Ring.jpg|Rivendell|Elrond's daughter, whose love for Aragorn asks her to choose between an immortal future and a mortal life.
Elrond|Elrond of Rivendell.jpg|Rivendell|The wise lord of Rivendell, guardian of ancient knowledge and host of the council that forms the Fellowship.
Galadriel|LadyGaladriel.jpg|Lothlorien|The powerful Lady of Lothlorien, whose insight and gifts guide the travellers through darkness.
Celeborn|Celeborn - FOTR.png|Lothlorien|The lord of Lothlorien and Galadriel's husband, offering counsel and shelter to the Fellowship.
Saruman|Christopher Lee as Saruman.jpg|Isengard|The head of the White Council, a wizard whose hunger for power turns him against his former allies.
Sauron|Sauron-2.jpg|Mordor|The Dark Lord who forged the One Ring and seeks to bring all Middle-earth under his dominion.
Faramir|Faramir-movie.jpg|Gondor|Boromir's younger brother, a thoughtful captain of Gondor's Rangers who encounters Frodo and Sam.
Denethor II|Lord Denethor.jpg|Gondor|Gondor's proud Steward, burdened by war, family expectations, and the looming threat of Mordor.
Theoden|King Theoden 1.jpg|Rohan|The king of Rohan, called to recover his strength and lead his riders against overwhelming forces.
Eowyn|Éowyn of Rohan - Screencap (1).jpg|Rohan|A shieldmaiden of Rohan who longs to defend her people rather than wait behind castle walls.
Eomer|Eomer - Close up.PNG|Rohan|Theoden's nephew and a skilled marshal of the Rohirrim, fiercely loyal to his kingdom and sister.
Grima Wormtongue|Grima.jpeg|Rohan / Isengard|Theoden's whispering adviser, using his influence at court to serve Saruman's designs.
Treebeard|Treebeard2.jpg|Fangorn Forest|An ancient Ent and guardian of Fangorn who is drawn into the war by Merry and Pippin.
Witch-king of Angmar|Witchking.jpg|Mordor|The chief of the Nazgul, a terrifying servant of Sauron who commands his armies.
Shelob|Shelob fighting.jpg|Mordor|An ancient monstrous spider lurking in the tunnels of Cirith Ungol near the borders of Mordor.
Thorin Oakenshield|Hobbit-poster-thorin-richard-armitage.jpg|The Hobbit / Thorin's Company|The displaced heir of Erebor, leading a company of dwarves to reclaim their homeland from Smaug.
Balin|Balin.jpg|The Hobbit / Thorin's Company|A wise elder of Thorin's company whose experience and kindness help guide Bilbo.
Dwalin|DwalinPoster.jpeg|The Hobbit / Thorin's Company|A battle-hardened dwarf and Thorin's loyal companion, recognized by his imposing axes and tattooed head.
Fili|FiliPoster.jpeg|The Hobbit / Thorin's Company|Thorin's adventurous nephew and heir, always looking out for his younger brother Kili.
Kili|KiliPoster.jpeg|The Hobbit / Thorin's Company|A young dwarf archer whose courage and curiosity carry him through the quest for Erebor.
Bofur|Bofur Nesbitt.jpg|The Hobbit / Thorin's Company|An affable dwarf whose humour and compassion help Bilbo feel at home among the company.
Bombur|BomburPoster.jpeg|The Hobbit / Thorin's Company|Bofur's brother, a member of Thorin's company whose hearty appetite accompanies surprising resilience.
Dori|Mark Hadlow as Dori.jpg|The Hobbit / Thorin's Company|The protective elder brother of Nori and Ori, often helping his companions out of danger.
Nori|Nori in the films.png|The Hobbit / Thorin's Company|A crafty member of Thorin's company, distinguished by his star-shaped hairstyle and quick instincts.
Ori|Orithehobbitfilms.png|The Hobbit / Thorin's Company|The youngest of three dwarf brothers, a gentle scribe who carries a slingshot on the quest.
Oin|Oin-johncallen-p.jpg|The Hobbit / Thorin's Company|The company's healer, an experienced dwarf who listens through an ear trumpet.
Gloin|Gloin 2.jpg|The Hobbit / Thorin's Company|A proud member of Thorin's company and the father of Gimli, later a familiar face at Rivendell.
Bifur|The-Hobbit-An-Unexpected-Journey-Bifur.jpg|The Hobbit / Thorin's Company|A tough dwarf warrior who communicates mainly in Khuzdul after a long-ago head injury.
Thranduil|BOTFA - Promotional for Thranduil.jpg|The Hobbit / Woodland Realm|The elegant but guarded Elvenking of the Woodland Realm and father of Legolas.
Tauriel|Tauriel The Hobbit.jpg|The Hobbit / Woodland Realm|A skilled captain of the Woodland Realm's guard whose compassion extends beyond her people's borders.
Bard the Bowman|Luke Evans as Bard.jpg|The Hobbit / Lake-town|A resourceful bargeman and gifted archer determined to protect his family and the people of Lake-town.
Radagast|Radagast 2.jpg|The Hobbit / The Wizards|A woodland wizard devoted to animals and the natural world, alert to the darkness spreading through Mirkwood.
Beorn|Beorn in The Hobbit films.jpg|The Hobbit / Wilderland|A solitary skin-changer who can take the form of a mighty bear and offers shelter to Thorin's company.
Smaug|Desolation-of-Smaug-Movie-Dragon.jpg|The Hobbit / Erebor|The cunning dragon who seized the Lonely Mountain and guards its treasure with fire and suspicion.
Azog|Azog tracks Thorin's company.jpg|The Hobbit / Orcs|A fearsome Orc commander known as the Pale Orc, relentless in his pursuit of Thorin.
Bolg|Bolg in Ravenhill.jpg|The Hobbit / Orcs|Azog's brutal son and lieutenant, hunting the dwarves and leading Orc forces into battle.
Isildur|LOTR Isildur.jpg|The Last Alliance|The son of Elendil who cuts the One Ring from Sauron's hand, linking his legacy to its fate.
Elendil|Elendil during the Last Alliance.jpg|The Last Alliance|The High King of the Dunedain who stands with the Elves against Sauron in the Last Alliance.
Haldir|Haldir of Lorien - FOTR.png|Lothlorien|An Elven warden who guides the Fellowship through Lothlorien and later stands beside Rohan in the films.
Lurtz|Lord of the rings Lurtz.jpg|Isengard|Saruman's first Uruk-hai captain, sent to hunt the Fellowship and capture the hobbits.
Gothmog|RotK - Gothmog at Pelennor.jpg|Mordor|The ruthless Orc lieutenant directing Mordor's assault on Minas Tirith.
Durin's Bane|Balrog - FOTR.png|Moria|The ancient Balrog awakened beneath Moria, a creature of shadow and flame that confronts Gandalf.
Mouth of Sauron|Mouth of sauron3.jpg|Mordor|Sauron's sinister emissary, who confronts Aragorn's army at the Black Gate in the extended film.
Rosie Cotton|Rosie Cotton celebrates - FOTR.png|The Shire|A cheerful hobbit of the Shire whose friendship with Sam becomes an enduring part of his homecoming.
King of the Dead|Kingofthedead.jpg|Paths of the Dead|The ruler of the oathbreakers beneath the White Mountains, bound by a promise Aragorn calls upon him to fulfil.
'''

def slug(name):
    ascii_name=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]+','-',ascii_name.lower()).strip('-')

def request(url):
    for attempt in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35).read()
        except Exception:
            if attempt == 3:raise
            time.sleep(1+attempt)

def download(url,ident):
    ext=pathlib.Path(urllib.parse.urlparse(url).path.split('/revision')[0]).suffix.lower()
    if ext not in ['.jpg','.jpeg','.png','.webp','.gif']:ext='.jpg'
    target=ASSETS/(ident+ext)
    if target.exists():
        b=target.read_bytes()
    elif (ASSETS/(ident+'.webp')).exists():
        target=ASSETS/(ident+'.webp')
        b=target.read_bytes()
    else:
        b=request(url)
        if len(b)<600 or b[:100].lower().find(b'<!doctype html')>=0:raise ValueError('Invalid image '+url)
    if b[:4]==b'RIFF' and b[8:12]==b'WEBP':
        correct=ASSETS/(ident+'.webp')
        if target.exists() and target!=correct:
            assert target.resolve().parent==ASSETS.resolve() and correct.resolve().parent==ASSETS.resolve()
            target.rename(correct)
        target=correct
    if not target.exists():
        target.write_bytes(b)
    return '/assets/screen/'+target.name

def tv_character(args):
    franchise,prefix,show,key,name,section,description=args
    item=CACHE[show][key]
    ident=prefix+'-'+slug(name)
    return {'id':ident,'name':name,'image':download(item['image'],ident),'description':description,'franchise':franchise,'section':section,'sourceUrl':item['page'],'imageSourceUrl':item['image']}

def lotr_character(args):
    name,filename,section,description,image_info=args
    ident='lotr-'+slug(name)
    image_url=image_info.get('thumburl') or image_info['url']
    return {'id':ident,'name':name,'image':download(image_url,ident),'description':description,'franchise':'Lord of the Rings','section':section,'sourceUrl':'https://lotr.fandom.com/wiki/File:'+urllib.parse.quote(filename.replace(' ','_')),'imageSourceUrl':image_url}

if __name__ == '__main__':
    data=json.loads((ROOT/'data/screen.json').read_text(encoding='utf8'))
    by_id={f['id']:f for f in data}
    jobs=[]
    for line in BB_ROWS.strip().splitlines():
        show,key,name,section,description=line.split('|')
        jobs.append((by_id['breaking-bad']['name'],'bb',show,key,name,section,description))
    for line in GOT_ROWS.strip().splitlines():
        key,name,section,description=line.split('|')
        jobs.append((by_id['game-of-thrones']['name'],'got','game-of-thrones',key,name,section,description))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(tv_character,jobs))
    for c in results:
        f=by_id['breaking-bad' if c['id'].startswith('bb-') else 'game-of-thrones']
        matching=next((x for x in f['characters'] if x['id']==c['id']),None)
        if matching:matching.update(c)
        else:f['characters'].append(c)
    extra_rows=[line.split('|') for line in GOT_EXTRA.strip().splitlines()]
    url='https://gameofthrones.fandom.com/api.php?'+urllib.parse.urlencode({'action':'query','titles':'|'.join(row[0] for row in extra_rows),'prop':'pageimages','piprop':'original','format':'json','redirects':1})
    extras=json.loads(request(url))
    extra_images={p['title']:p['original']['source'] for p in extras['query']['pages'].values() if 'original' in p}
    for name,section,description in extra_rows:
        if name not in extra_images:raise ValueError('Missing GOT image '+name)
        image_url=extra_images[name]
        display_name='Nymeria' if name=='Nymeria (direwolf)' else name
        ident='got-'+slug(name)
        c={'id':ident,'name':display_name,'image':download(image_url,ident),'description':description,'franchise':'Game of Thrones','section':section,'sourceUrl':'https://gameofthrones.fandom.com/wiki/'+urllib.parse.quote(name.replace(' ','_')),'imageSourceUrl':image_url}
        f=by_id['game-of-thrones']
        matching=next((x for x in f['characters'] if x['id']==ident),None)
        if matching:matching.update(c)
        else:f['characters'].append(c)
    (ROOT/'data/screen.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('TV complete:',[(f['name'],len(f['characters'])) for f in data[:2]])
    rows=[line.split('|') for line in LOTR_ROWS.strip().splitlines()]
    infos={}
    for i in range(0,len(rows),10):
        titles='|'.join('File:'+r[1] for r in rows[i:i+10])
        url='https://lotr.fandom.com/api.php?'+urllib.parse.urlencode({'action':'query','titles':titles,'prop':'imageinfo','iiprop':'url|size','iiurlwidth':'1000','format':'json'})
        response=json.loads(request(url))
        for info in response['query']['pages'].values():
            if 'imageinfo' in info:infos[info['title'].removeprefix('File:')]=info['imageinfo'][0]
    (ROOT/'scripts/screen-lotr-selected-images.json').write_text(json.dumps(infos,indent=2),encoding='utf8')
    lotr_jobs=[]
    for row in rows:
        if row[1] not in infos:raise ValueError('Missing source: '+row[1])
        lotr_jobs.append((*row,infos[row[1]]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(lotr_character,lotr_jobs))
    f=by_id['lord-of-the-rings']
    for c in results:
        matching=next((x for x in f['characters'] if x['id']==c['id']),None)
        if matching:matching.update(c)
        else:f['characters'].append(c)
    portrait_overrides={
        'bb-ted-beneke':('https://static.wikia.nocookie.net/breakingbad/images/b/bd/Cast_bb_700x1000_todd-beneke-lg.jpg/revision/latest?cb=20220527125740','https://breakingbad.fandom.com/wiki/Ted_Beneke'),
        'lotr-grima-wormtongue':('https://conteudo.imguol.com.br/c/entretenimento/2d/2020/07/23/brad-dourif-como-grima-lingua-de-cobra-em-o-senhor-dos-aneis-1595522422666_v2_750x421.jpg','https://entretenimento.uol.com.br/noticias/redacao/2020/07/23/chucky-dublador-classico-do-brinquedo-assassino-retornara-para-serie.htm'),
        'lotr-smaug':('https://m.media-amazon.com/images/M/MV5BNDZmYTY1MGItOTM3Mi00OTI4LTg5MWItODMwYzFlODNmMzNjXkEyXkFqcGc%40._V1_.jpg','https://www.imdb.com/title/tt1170358/characters/nm1212722/'),
        'got-pycelle':('https://static.wikia.nocookie.net/gameofthrones/images/0/0b/Pycelle_Infobo_Image.PNG/revision/latest?cb=20170421111211','https://gameofthrones.fandom.com/wiki/Pycelle'),
        'lotr-azog':('https://s.hdnux.com/photos/33/60/11/7275094/8/1920x0.jpg','https://www.sfgate.com/movies/article/The-Hobbit-The-Battle-of-the-Five-Armies-5960455.php'),
    }
    for f in data:
        for c in f['characters']:
            if c['id'] in portrait_overrides:
                image_url,source=portrait_overrides[c['id']]
                c.update(image=download(image_url,c['id']+('-film' if c['id']=='lotr-azog' else '-portrait')),imageSourceUrl=image_url,sourceUrl=source)
    (ROOT/'data/screen.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('COMPLETE:',[(f['name'],len(f['characters'])) for f in data])
