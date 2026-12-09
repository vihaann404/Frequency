"""Import The Big Bang Theory / Young Sheldon, Suits, and Harry Potter artwork/data."""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "public/assets/new-franchises"
ASSETS.mkdir(parents=True, exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "FrequencyFanArchive/1.0 (catalogue import)"})
    with urllib.request.urlopen(req, timeout=45) as res:
        return res.read()

def json_get(url):
    return json.loads(get(url))

def save_image(url, filename):
    target = ASSETS / filename
    if not target.exists() or target.stat().st_size < 500:
        data = get(url)
        if len(data) < 500 or (not data.startswith((b"\xff\xd8", b"\x89PNG", b"RIFF", b"<svg", b"<?xml")) and b"<svg" not in data[:500]):
            raise ValueError(f"Not image data: {url}")
        target.write_bytes(data)
    return "/assets/new-franchises/" + filename

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

bbt_names = {
    "Sheldon Cooper": "A brilliant theoretical physicist whose intellect is matched by his literal, highly structured view of everyday life.",
    "Leonard Hofstadter": "An experimental physicist and Sheldon’s patient roommate, balancing science, friendship, and his relationship with Penny.",
    "Penny": "An aspiring actor from Nebraska who becomes the group’s sharp, sociable neighbor and an accomplished pharmaceutical sales representative.",
    "Howard Wolowitz": "An aerospace engineer and astronaut whose confidence, engineering skill, and family life keep the group on its toes.",
    "Raj Koothrappali": "An astrophysicist whose close friendships and love of astronomy help him navigate life in Pasadena.",
    "Amy Farrah Fowler": "A neurobiologist who becomes Sheldon’s partner, combining scientific ambition with a growing interest in friendship and romance.",
    "Bernadette Rostenkowski": "A microbiologist whose small stature contrasts with her formidable resolve and successful scientific career.",
    "Stuart Bloom": "The soft-spoken owner of the comic-book shop, a familiar gathering place for the group.",
    "Barry Kripke": "A Caltech physicist and Sheldon’s sharp-tongued academic rival.",
    "Leslie Winkle": "An experimental physicist at Caltech who challenges Sheldon’s ideas and enjoys sparring with him.",
    "Wil Wheaton": "A fictionalized version of the actor who becomes Sheldon’s recurring nemesis and, eventually, an unlikely friend.",
    "Beverly Hofstadter": "Leonard’s exacting neuroscientist mother, who approaches family relationships with clinical detachment.",
}
ys_names = {
    "Sheldon Cooper": "A gifted child from East Texas who enters high school early and tries to make sense of the social world around him.",
    "Missy Cooper": "Sheldon’s perceptive twin sister, whose social instincts and candid humour contrast with his academic focus.",
    "George Cooper Jr.": "Sheldon’s older brother, a practical teenager finding his own path while helping hold the Cooper family together.",
    "Mary Cooper": "Sheldon’s devoted mother, balancing her religious convictions with the needs of her unusually gifted son.",
    "George Cooper Sr.": "The Cooper family’s warm-hearted father and high-school football coach in Medford, Texas.",
    "Connie Tucker": "Sheldon’s witty grandmother, known as Meemaw, who supports her grandchildren with warmth and irreverence.",
    "Dr. John Sturgis": "A kind physics professor who becomes Sheldon’s mentor and an important part of Meemaw’s life.",
    "Paige Swanson": "A fellow gifted student whose brilliance and family struggles make her a complicated mirror for Sheldon.",
    "Billy Sparks": "The Coopers’ neighbour, a good-natured boy who often gets caught up in Sheldon’s schemes.",
    "Pastor Jeff Hodgkins": "The upbeat pastor of the Coopers’ church, navigating Mary’s faith and Sheldon’s questions.",
    "Mandy McAllister": "An independent young woman who builds a family with Georgie while pursuing a fresh start.",
    "Dale Ballard": "A blunt but caring baseball coach who becomes Meemaw’s partner and a steady presence in Medford.",
}

def tvmaze_franchise():
    shows = [("big-bang-theory", "The Big Bang Theory", 66, 12, bbt_names), ("young-sheldon", "Young Sheldon", 26020, 12, ys_names)]
    all_chars, show_data = [], {}
    for show_id, title, tvmaze_id, cap, descriptions in shows:
        show = json_get(f"https://api.tvmaze.com/shows/{tvmaze_id}")
        cast = json_get(f"https://api.tvmaze.com/shows/{tvmaze_id}/cast")
        show_data[show_id] = show
        found = 0
        for item in cast:
            character = item.get("character") or {}
            person = item.get("person") or {}
            name = character.get("name") or person.get("name")
            image = person.get("image") or character.get("image") or {}
            image_url = image.get("original") or image.get("medium")
            if not name or not image_url:
                continue
            cid = show_id + "-" + slug(name)
            path = save_image(image_url, cid + ".jpg")
            detail=descriptions.get(name) or f"A memorable {title} character whose story is part of the Cooper family’s world and its circle of friends."
            all_chars.append({"id": cid, "name": name, "image": path, "description": detail, "franchise": "The Big Bang Theory / Young Sheldon", "section": title, "sourceUrl": show.get("url"), "imageSourceUrl": image_url})
            found += 1
            if found >= cap:
                break
        if found < 6:
            raise RuntimeError(f"Too few cast portraits fetched for {title}: {found}")
    # Disambiguate the two Sheldons while preserving their canonical character identity.
    for char in all_chars:
        if char["name"] == "Sheldon Cooper":
            char["name"] = "Sheldon Cooper (Young)" if char["section"] == "Young Sheldon" else "Sheldon Cooper"
    logo1 = save_image("https://commons.wikimedia.org/wiki/Special:FilePath/The_Big_Bang_Theory_(Chuck_Lorre_Productions)_official_logo.svg", "big-bang-theory-logo.svg")
    logo2 = save_image("https://commons.wikimedia.org/wiki/Special:FilePath/Young_Sheldon_logo.svg", "young-sheldon-logo.svg")
    cover = save_image(show_data["big-bang-theory"]["image"]["original"], "big-bang-theory-cover.jpg")
    return {"id":"big-bang-young-sheldon","name":"The Big Bang Theory / Young Sheldon","category":"TV & Film","tagline":"Big ideas. Texas roots.","description":"From the Cooper family’s East Texas beginnings to a Pasadena circle of scientists, friends, and unforgettable experiments.","accent":"#f3b548","logo":logo1,"secondaryLogo":logo2,"cover":cover,"sourceUrl":"https://www.tvmaze.com/shows/66/the-big-bang-theory","logoSourceUrl":"https://commons.wikimedia.org/wiki/File:The_Big_Bang_Theory_(Chuck_Lorre_Productions)_official_logo.svg","coverSourceUrl":show_data["big-bang-theory"]["url"],"characters":all_chars}

def suits_franchise():
    descriptions = {
        "Harvey Specter":"A formidable New York corporate lawyer whose confidence and instincts make him one of the firm’s top closers.",
        "Louis Litt":"A brilliant, exacting partner whose ambition and fierce loyalty sit beneath a guarded exterior.",
        "Donna Paulsen":"Harvey’s perceptive executive assistant, known for her exceptional memory, judgment, and ability to read people.",
        "Mike Ross":"A gifted legal mind with a photographic memory who joins a top law firm despite never attending law school.",
        "Rachel Zane":"A determined paralegal and future attorney who works toward her own place in the legal profession.",
        "Jessica Pearson":"The commanding managing partner who built her reputation through strategy, poise, and decisive leadership.",
        "Katrina Bennett":"A sharp, ambitious attorney who rises through the firm with discipline and a keen eye for opportunity.",
        "Alex Williams":"A seasoned lawyer and trusted colleague whose arrival reshapes the firm’s partnerships.",
        "Samantha Wheeler":"A formidable attorney with a guarded past and a talent for fighting hard for her clients.",
        "Robert Zane":"A powerful attorney and Rachel’s father, whose own firm becomes an important ally and rival.",
        "Gretchen Bodinski":"A seasoned legal secretary whose warmth, wit, and experience make her indispensable to the office.",
        "Sheila Sazs":"A highly capable law-school administrator whose relationship with Louis develops over the years.",
        "Benjamin":"The firm’s loyal IT specialist, always ready with technical know-how and an occasional gadget.",
        "Harold Gunderson":"A kind-hearted lawyer whose early missteps lead him to find confidence and a place of his own.",
        "Sean Cahill":"A determined federal prosecutor who repeatedly crosses paths with the firm during major investigations.",
        "Daniel Hardman":"A calculating former managing partner who returns to challenge Jessica’s leadership.",
    }
    show=json_get("https://api.tvmaze.com/shows/172")
    cast=json_get("https://api.tvmaze.com/shows/172/cast")
    chars=[]
    for item in cast:
        ch=item.get("character") or {}; person=item.get("person") or {}
        name=ch.get("name") or person.get("name"); im=person.get("image") or ch.get("image") or {}
        url=im.get("original") or im.get("medium")
        if not name or not url: continue
        cid="suits-"+slug(name); path=save_image(url,cid+".jpg")
        detail=descriptions.get(name) or f"A lawyer, client, or colleague whose choices shape the high-stakes world of the New York firm."
        chars.append({"id":cid,"name":name,"image":path,"description":detail,"franchise":"Suits","section":"Pearson Hardman / Specter Litt","sourceUrl":show.get("url"),"imageSourceUrl":url})
        if len(chars)>=len(descriptions): break
    if len(chars)<8: raise RuntimeError(f"Too few Suits portraits fetched: {len(chars)}")
    logo=save_image("https://commons.wikimedia.org/wiki/Special:FilePath/Logo_Suits.svg","suits-logo.svg")
    cover=save_image(show["image"]["original"],"suits-cover.jpg")
    return {"id":"suits","name":"Suits","category":"TV & Film","tagline":"Win the room. Then the case.","description":"A high-stakes New York law firm where talent, loyalty, and carefully played strategy decide every case.","accent":"#d74e55","logo":logo,"cover":cover,"sourceUrl":show["url"],"logoSourceUrl":"https://commons.wikimedia.org/wiki/File:Logo_Suits.svg","coverSourceUrl":show["url"],"characters":chars}

HP = [
 ("harry-potter","Harry Potter","Gryffindor","The boy who survived grows into a brave wizard determined to stop Voldemort and protect the people he loves."),
 ("hermione-granger","Hermione Granger","Gryffindor","A brilliant, resourceful witch whose preparation and courage repeatedly help save her closest friends."),
 ("ron-weasley","Ron Weasley","Gryffindor","Harry’s loyal friend from a large wizarding family, bringing courage, humour, and strategic instincts to the trio."),
 ("albus-dumbledore","Albus Dumbledore","Hogwarts","Hogwarts’ wise headmaster guides Harry while confronting the consequences of his own past."),
 ("minerva-mcgonagall","Minerva McGonagall","Hogwarts","A stern but deeply caring professor of Transfiguration and deputy headmistress of Hogwarts."),
 ("severus-snape","Severus Snape","Hogwarts","The formidable Potions master whose guarded loyalties conceal a complicated history and a lasting act of courage."),
 ("rubeus-hagrid","Rubeus Hagrid","Hogwarts","The gentle Hogwarts gamekeeper introduces Harry to the wizarding world and cares deeply for its magical creatures."),
 ("draco-malfoy","Draco Malfoy","Slytherin","A proud Slytherin raised in a powerful wizarding family, increasingly caught between expectation and conscience."),
 ("luna-lovegood","Luna Lovegood","Ravenclaw","An imaginative Ravenclaw whose open-mindedness and calm courage make her a loyal ally."),
 ("neville-longbottom","Neville Longbottom","Gryffindor","A shy student who grows into a courageous leader and a key fighter in the Battle of Hogwarts."),
 ("ginny-weasley","Ginny Weasley","Gryffindor","A talented witch and Quidditch player who becomes one of the resistance’s most determined members."),
 ("fred-weasley","Fred Weasley","Gryffindor","One of the mischievous Weasley twins, turning inventive pranks into a thriving joke shop and defiance."),
 ("george-weasley","George Weasley","Gryffindor","Fred’s equally inventive twin, whose wit and resilience shine through every challenge."),
 ("molly-weasley","Molly Weasley","Order of the Phoenix","The fierce-hearted matriarch of the Weasley family and a steadfast defender of those she loves."),
 ("arthur-weasley","Arthur Weasley","Ministry of Magic","A warm-hearted Ministry official fascinated by Muggle inventions and committed to protecting his family."),
 ("sirius-black","Sirius Black","Order of the Phoenix","Harry’s godfather and a courageous member of the Order, whose loyalty endures years of injustice."),
 ("remus-lupin","Remus Lupin","Order of the Phoenix","A compassionate Defence Against the Dark Arts teacher and a trusted friend of Harry’s parents."),
 ("james-potter","James Potter","The Marauders","Harry’s father, remembered as a talented wizard who fought Voldemort alongside his friends."),
 ("lily-potter","Lily Potter","The Marauders","Harry’s mother, whose love and sacrifice protect him and shape the story’s central struggle."),
 ("lord-voldemort","Lord Voldemort","Death Eaters","The dark wizard obsessed with immortality and power, whose attempt to destroy Harry binds their destinies."),
 ("bellatrix-lestrange","Bellatrix Lestrange","Death Eaters","A fanatically loyal Death Eater and exceptionally dangerous witch devoted to Voldemort."),
 ("dobby","Dobby","Hogwarts allies","A brave house-elf who risks everything for freedom and the safety of Harry’s friends."),
 ("cedric-diggory","Cedric Diggory","Hufflepuff","A fair-minded Hufflepuff and accomplished Triwizard champion whose integrity inspires those around him."),
 ("cho-chang","Cho Chang","Ravenclaw","A Ravenclaw Quidditch player who joins Dumbledore’s Army and faces the grief of war."),
 ("dolores-umbridge","Dolores Umbridge","Ministry of Magic","A cruel Ministry official who imposes authoritarian rules at Hogwarts beneath a sugary public manner."),
 ("lucius-malfoy","Lucius Malfoy","Death Eaters","A wealthy, influential wizard whose loyalties and status become entangled with Voldemort’s return."),
 ("narcissa-malfoy","Narcissa Malfoy","Malfoy family","Draco’s mother, whose fierce devotion to her family shapes a decisive choice during the war."),
 ("nymphadora-tonks","Nymphadora Tonks","Order of the Phoenix","A gifted Auror and member of the Order, known for her humour and Metamorphmagus abilities."),
 ("alastor-moody","Alastor Moody","Order of the Phoenix","A legendary Auror whose vigilance and hard-won experience prepare others to resist dark wizards."),
 ("kingsley-shacklebolt","Kingsley Shacklebolt","Order of the Phoenix","A powerful Auror and Order member who helps protect the wizarding community during the war."),
 ("percy-weasley","Percy Weasley","Ministry of Magic","An ambitious Ministry official whose pursuit of status is tested by family loyalty and conscience."),
 ("dudley-dursley","Dudley Dursley","Dursley family","Harry’s cousin, raised in the Muggle world and slowly forced to reconsider what he believes about Harry."),
 ("petunia-dursley","Petunia Dursley","Dursley family","Harry’s aunt, whose resentment toward magic is entangled with old family hurt and fear."),
 ("vernon-dursley","Vernon Dursley","Dursley family","Harry’s strict Muggle uncle, determined to keep the wizarding world far from his home."),
 ("ollivander","Garrick Ollivander","Diagon Alley","The renowned wandmaker who matches young witches and wizards with the wands that choose them."),
 ("fawkes","Fawkes","Hogwarts","Dumbledore’s loyal phoenix, whose healing tears and rebirth aid Harry at a crucial moment."),
 ("kreacher","Kreacher","Black family","The Black family’s house-elf whose history and loyalty are shaped by generations of wizarding conflict."),
 ("horace-slughorn","Horace Slughorn","Hogwarts","A Potions professor and collector of promising students whose memories hold a vital clue about Voldemort."),
 ("filius-flitwick","Filius Flitwick","Hogwarts","The cheerful Charms professor and head of Ravenclaw, respected for his formidable magical skill."),
 ("gilderoy-lockhart","Gilderoy Lockhart","Hogwarts","A celebrity author and Defence Against the Dark Arts teacher whose self-promotion hides an inconvenient truth."),
]

def hp_franchise():
    # App IDs stay short and stable; PotterDB uses a few canonical alternate slugs.
    api_slugs = {
        "ron-weasley": "ronald-weasley",
        "ginny-weasley": "ginevra-weasley",
        "james-potter": "james-potter-i",
        "lily-potter": "lily-potter-i",
        "lord-voldemort": "tom-riddle",
        "ollivander": "garrick-ollivander",
    }
    def load_character(character):
        cid,name,section,desc = character
        api_slug = api_slugs.get(cid, cid)
        try:
            attrs=json_get(f"https://api.potterdb.com/v1/characters/{api_slug}").get("data",{}).get("attributes",{})
        except Exception as error:
            raise RuntimeError(f"Could not load PotterDB character {name} ({api_slug}): {error}") from error
        if not attrs.get("image"):
            raise RuntimeError(f"PotterDB has no image for requested character: {name}")
        return cid, name, section, desc, api_slug, attrs

    with ThreadPoolExecutor(max_workers=8) as workers:
        records=list(workers.map(load_character, HP))
    chars=[]
    for cid,name,section,desc,api_slug,attrs in records:
        image_url=attrs["image"]
        path=save_image(image_url,cid+".jpg")
        chars.append({"id":"harry-potter-"+cid,"name":name,"image":path,"description":desc,"franchise":"Harry Potter","section":section,"sourceUrl":attrs.get("wiki") or "https://potterdb.com/characters/"+api_slug,"imageSourceUrl":image_url})
    if len(chars) < len(HP): raise RuntimeError(f"Expected {len(HP)} Potter portraits but got {len(chars)}")
    logo=save_image("https://commons.wikimedia.org/wiki/Special:FilePath/Harry_Potter_logo.svg","harry-potter-logo.svg")
    # Use Harry's published character portrait as the changing card backdrop fallback.
    cover=next(c["image"] for c in chars if c["id"]=="harry-potter-harry-potter")
    return {"id":"harry-potter","name":"Harry Potter","category":"TV & Film","tagline":"The magic lives on.","description":"A wizarding world of friendship, courage, ancient magic, and the fight against the darkest forces.","accent":"#c49a50","logo":logo,"cover":cover,"sourceUrl":"https://www.harrypotter.com/","logoSourceUrl":"https://commons.wikimedia.org/wiki/File:Harry_Potter_logo.svg","coverSourceUrl":"https://potterdb.com/characters/harry-potter","characters":chars}

def main():
    path=ROOT/"data/franchises.json"
    catalog=json.loads(path.read_text(encoding="utf-8"))
    ids={f["id"] for f in catalog}
    additions=[tvmaze_franchise(),suits_franchise(),hp_franchise()]
    for item in additions:
        if item["id"] not in ids: catalog.append(item)
    path.write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    sources={"logos":{"bigBang":"https://commons.wikimedia.org/wiki/File:The_Big_Bang_Theory_(Chuck_Lorre_Productions)_official_logo.svg","youngSheldon":"https://commons.wikimedia.org/wiki/File:Young_Sheldon_logo.svg","suits":"https://commons.wikimedia.org/wiki/File:Logo_Suits.svg","harryPotter":"https://commons.wikimedia.org/wiki/File:Harry_Potter_logo.svg"},"showCastData":"TVmaze show and cast APIs; imageSourceUrl recorded on each character","harryPotterData":"Potter DB REST API; source and image URLs recorded on each character"}
    (ASSETS/"sources.json").write_text(json.dumps(sources,indent=2)+"\n",encoding="utf-8")
    print("Added:",[(f["name"],len(f["characters"])) for f in additions],flush=True)

if __name__=="__main__": main()
