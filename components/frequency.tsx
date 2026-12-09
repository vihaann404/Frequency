"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type PointerEvent } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, ArrowUpRight, Check, ChevronRight, CircleHelp, Command, Compass, Disc3, FolderHeart, GripVertical, Heart, Layers3, ListOrdered, Menu, Plus, Radio, Search, Settings2, ShieldCheck, Sparkles, Trash2, X } from "lucide-react";
import { addToList, emptyCollection, moveCharacter, readCollection, reconcile, removeFromList, restoreToList, STORAGE_KEY, toggleFavorite, type Character, type Collection, type FavoriteList, type Franchise } from "@/lib/collection";

type View = { type: "universes" | "favorites" | "lists" } | { type: "franchise"; id: string } | { type: "list"; id: string };
type Dialog = { type: "create" } | { type: "edit"; list: FavoriteList } | { type: "delete"; list: FavoriteList } | { type: "restore"; id: string } | { type: "add"; id: string } | { type: "about" } | null;
const number = (n: number) => String(n).padStart(2, "0");

function Brand({small = false}: {small?: boolean}) {
  return <span className={`brand ${small ? "small" : ""}`}><span className="brand-mark"><Radio size={25}/></span><span>FREQUENCY<span className="brand-sub">TUNE INTO YOUR UNIVERSE</span></span></span>;
}

export default function Frequency({catalog}: {catalog: Franchise[]}) {
  const [view, setView] = useState<View>({type: "universes"});
  const [collection, setCollection] = useState<Collection>(emptyCollection);
  const [ready, setReady] = useState(false);
  const [storageError, setStorageError] = useState("");
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All universes");
  const [dialog, setDialog] = useState<Dialog>(null);
  const [mobileNav, setMobileNav] = useState(false);
  const [notice, setNotice] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);
  const allCharacters = useMemo(() => catalog.flatMap(f => f.characters.map(c => ({...c, franchiseId: f.id, accent: f.accent}))), [catalog]);
  const charactersById = useMemo(() => new Map(allCharacters.map(c => [c.id, c])), [allCharacters]);
  const currentFranchise = view.type === "franchise" ? catalog.find(f => f.id === view.id) : undefined;
  const currentList = view.type === "list" ? collection.lists.find(l => l.id === view.id) : undefined;
  const categories = ["All universes", ...new Set(catalog.map(f => f.category))];
  const q = query.trim().toLowerCase();
  const matchingCharacters = allCharacters.filter(c => `${c.name} ${c.franchise} ${c.section || ""}`.toLowerCase().includes(q));

  useEffect(() => {
    try { setCollection(readCollection(localStorage.getItem(STORAGE_KEY), catalog)); }
    catch { setStorageError("Your saved collection could not be loaded. Changes will stay in this session."); }
    setReady(true);
    const sync = (event: StorageEvent) => {
      if (event.key === STORAGE_KEY) {
        try { setCollection(readCollection(event.newValue, catalog)); } catch { setStorageError("Your collection could not be synced from another tab."); }
      }
    };
    window.addEventListener("storage", sync);
    return () => window.removeEventListener("storage", sync);
  }, [catalog]);
  useEffect(() => {
    if (!ready || storageError) return;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(collection)); }
    catch { setStorageError("Browser storage is unavailable. Changes will last for this session only."); }
  }, [collection, ready, storageError]);
  useEffect(() => { if (!notice) return; const timeout = setTimeout(() => setNotice(""), 2600); return () => clearTimeout(timeout); }, [notice]);
  useEffect(() => {
    const key = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") { event.preventDefault(); searchRef.current?.focus(); }
      if (event.key === "Escape") setMobileNav(false);
    };
    window.addEventListener("keydown", key);
    const hash = () => {
      const [type, id] = location.hash.slice(1).split("/");
      if (type === "franchise" && catalog.some(f => f.id === id)) setView({type, id});
      else if (type === "list" && id) setView({type, id});
      else if (type === "favorites" || type === "lists") setView({type});
      else setView({type: "universes"});
      setQuery(""); setMobileNav(false);
    };
    hash(); window.addEventListener("hashchange", hash);
    return () => { window.removeEventListener("keydown", key); window.removeEventListener("hashchange", hash); };
  }, [catalog]);

  function navigate(next: View) {
    setView(next); setQuery(""); setMobileNav(false);
    location.hash = `${next.type}${"id" in next ? `/${next.id}` : ""}`;
    window.scrollTo({top: 0, behavior: "smooth"});
  }
  function heart(id: string) {
    if (!ready) return;
    const wasFavorite = collection.favorites.includes(id);
    setCollection(prev => toggleFavorite(prev, id, catalog));
    setNotice(wasFavorite ? "Removed from your favourites" : "Added to your favourites");
  }
  function saveList(name: string, franchiseIds: string[], existingId?: string, customCharacters = false, initialCharacterIds: string[] = []) {
    const id = existingId || crypto.randomUUID();
    setCollection(prev => reconcile({...prev, lists: existingId ? prev.lists.map(l => l.id === id ? {...l, name, franchises: l.customCharacters ? l.franchises : franchiseIds} : l) : [...prev.lists, {id, name, franchises: franchiseIds, order: initialCharacterIds, ...(customCharacters ? {customCharacters: true, included: initialCharacterIds} : {}), createdAt: new Date().toISOString()}]}, catalog));
    setDialog(null); navigate({type: "list", id}); setNotice(existingId ? "List updated" : "Your new universe is ready");
  }
  const reorder = useCallback((listId: string, from: number, to: number) => {
    setCollection(prev => ({...prev, lists: prev.lists.map(l => l.id === listId ? {...l, order: moveCharacter(l.order, from, to)} : l)}));
  }, []);

  function characterGrid(characters: Character[]) {
    return <div className="character-grid">{characters.map(c => <CharacterCard key={c.id} character={c} favorite={collection.favorites.includes(c.id)} onHeart={() => heart(c.id)} disabled={!ready} />)}</div>;
  }

  return <div className="app-shell">
    {mobileNav && <button className="sidebar-backdrop" aria-label="Close navigation" onClick={() => setMobileNav(false)} />}
    <aside className={`sidebar ${mobileNav ? "open" : ""}`}>
      <button className="brand-button" onClick={() => navigate({type: "universes"})} aria-label="Frequency home"><Brand/></button>
      <div className="sidebar-section-label">YOUR COORDINATES <span>01—{number(catalog.length)}</span></div>
      <nav className="main-nav" aria-label="Main navigation">
        <button className={view.type === "universes" || view.type === "franchise" ? "active" : ""} onClick={() => navigate({type: "universes"})}><Compass size={19}/> Explore universes <ChevronRight className="nav-arrow" size={15}/></button>
        <button className={view.type === "favorites" ? "active" : ""} onClick={() => navigate({type: "favorites"})}><Heart size={18}/> Liked characters <span className="nav-count">{collection.favorites.length}</span></button>
        <button className={view.type === "lists" || view.type === "list" ? "active" : ""} onClick={() => navigate({type: "lists"})}><ListOrdered size={19}/> My lists <span className="nav-count">{collection.lists.length}</span></button>
      </nav>
      <div className="sidebar-rule"/>
      <div className="sidebar-section-label">YOUR COLLECTIONS <button aria-label="Create a list" onClick={() => setDialog({type: "create"})}><Plus size={15}/></button></div>
      <div className="sidebar-lists">{collection.lists.length ? collection.lists.slice(0, 6).map(l => <button key={l.id} className={currentList?.id === l.id ? "selected" : ""} onClick={() => navigate({type: "list", id: l.id})}><span className="list-dot"/>{l.name}<span>{l.order.length}</span></button>) : <p>A place for your all-time greats.<br/>Make your first list.</p>}</div>
      <button className="sidebar-create" onClick={() => setDialog({type: "create"})}><Plus size={16}/> Create a new list</button>
      <div className="sidebar-bottom"><div className="transmission-art"><div className="mini-orbit"/><span>DIFFERENT WORLDS.<br/><b>SAME FREQUENCY.</b></span></div><button className="about-button" onClick={() => setDialog({type: "about"})}><CircleHelp size={15}/> About the archive <ArrowUpRight size={13}/></button><div className="profile"><span className="profile-icon"><Sparkles size={18}/></span><div>Your own multiverse<span>COLLECTOR / LOCAL PROFILE</span></div><span className="online-dot"/></div></div>
    </aside>
    <div className="main-shell">
      <header className="topbar"><div className="breadcrumb"><button className="mobile-menu icon-button" aria-label="Open navigation" onClick={() => setMobileNav(true)}><Menu size={21}/></button><span className="breadcrumb-root">THE ARCHIVE</span><span className="slash">/</span><span>{currentFranchise?.name || currentList?.name || (view.type === "favorites" ? "My favourites" : view.type === "lists" ? "My lists" : "Explore universes")}</span></div><div className="topbar-right"><span className="system-status"><i/> SYSTEM ONLINE</span><button className="icon-button" aria-label="About Frequency" onClick={() => setDialog({type: "about"})}><Disc3 size={21}/></button></div></header>
      <main id="main-content">
        <div className="utility-row"><span className="eyebrow"><span className="live-dot"/> YOUR FANDOM. YOUR RULES.</span><div className="search-box"><Search size={16}/><input ref={searchRef} aria-label="Search universes and characters" placeholder="Search universes & characters…" value={query} onChange={e => setQuery(e.target.value)}/>{query ? <button aria-label="Clear search" onClick={() => setQuery("")}><X size={14}/></button> : <kbd><Command size={11}/> K</kbd>}</div></div>
        {storageError && <div className="storage-warning" role="alert">{storageError}</div>}
        <div className="screen" key={view.type + ("id" in view ? view.id : "")}>
          {view.type === "universes" && <>
            {!q && <section className="hero"><div className="hero-grid"/><div className="hero-copy"><div className="hero-kicker"><span/> A MULTIVERSE OF OBSESSIONS</div><h1>Every universe.<br/><span>Your frequency.</span></h1><p>Find your characters. Tap hearts to like characters.<br/>Rank the legends on your own terms.</p><button className="primary-button" onClick={() => setDialog({type: "create"})}><Plus size={16}/> {collection.lists.length ? "Create a list" : "Create your first list"} <ArrowUpRight size={16}/></button></div><div className="orbital-scene" aria-hidden="true"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="orbit orbit-three"/><div className="orbit-core"><Radio size={70}/></div><span className="orbit-star star-one">✦</span><span className="orbit-star star-two">+</span><span className="orbit-caption">SIGNAL FOUND<br/><b>∞ POSSIBILITIES</b></span><span className="orbit-coords">FQ. 008 / 1986</span><span className="orbit-satellite satellite-one"><Sparkles size={20}/></span><span className="orbit-satellite satellite-two"><Heart size={19}/></span></div><span className="hero-corner">EST. IN EVERY TIMELINE ↗</span></section>}
            {!q && <div className="archive-stats"><span><b>{number(catalog.length)}</b> UNIVERSES CONNECTED</span><span><b>{number(allCharacters.length)}</b> CHARACTERS TO DISCOVER</span><span><b>∞</b> POSSIBLE RANKINGS</span><div className="stats-line"/><Radio size={17}/></div>}
            <div className="section-heading"><div><div className="eyebrow pink">{q ? "ARCHIVE SCAN" : "CHOOSE YOUR NEXT OBSESSION"}</div><h2>{q ? "Search results" : "Select your universe"}<span className="heading-dot">.</span></h2></div><span className="section-meta">{number(catalog.length)} WORLDS. ONE YOU.</span></div>
            <div className="filters"><div className="filter-tabs" role="group" aria-label="Filter universes">{categories.map(cat => <button key={cat} className={category === cat ? "active" : ""} onClick={() => setCategory(cat)}>{cat === "All universes" && <Layers3 size={14}/>} {cat}{cat === "All universes" && <span>{catalog.length}</span>}</button>)}</div><span className="filter-info"><span className="tiny-square"/> EXPLORE THE ARCHIVE</span></div>
            <div className="franchise-grid">{catalog.filter(f => (category === "All universes" || category === f.category) && `${f.name} ${f.tagline} ${f.category}`.toLowerCase().includes(q)).map((f, i) => <FranchiseCard key={f.id} franchise={f} index={i} onClick={() => navigate({type: "franchise", id: f.id})}/>)}</div>
            {q && <><div className="results-heading"><h3>Characters</h3><span>{matchingCharacters.length} MATCHES</span></div>{matchingCharacters.length ? characterGrid(matchingCharacters) : <Empty icon={<Search/>} title="No signal found" description="Try a character or franchise name, or clear your search." action="Clear search" onAction={() => setQuery("")}/>}</>}
            {!q && <div className="archive-note"><span><ShieldCheck size={14}/> CURATED WORLDS. ENDLESS POSSIBILITIES.</span><span>Find your favourites. Make the crossover happen. <span className="pink">↗</span></span></div>}
          </>}

          {currentFranchise && <>
            <button className="back-button" onClick={() => navigate({type: "universes"})}><ArrowLeft size={15}/> Back to universes</button>
            <section className="franchise-hero" style={{"--accent":currentFranchise.accent} as CSSProperties}><img className="franchise-hero-bg" src={currentFranchise.cover} alt=""/><div className="franchise-hero-content"><span className="eyebrow">{currentFranchise.category} / UNIVERSE ARCHIVE</span><div className="franchise-hero-logos"><img src={currentFranchise.logo} alt={`${currentFranchise.name} official logo`}/>{currentFranchise.secondaryLogo && <img src={currentFranchise.secondaryLogo} alt={`${currentFranchise.name} secondary official logo`}/>}</div><h1>{currentFranchise.name}</h1><p>{currentFranchise.description}</p></div><span className="franchise-hero-count">{number(currentFranchise.characters.length)}<small>CHARACTERS</small></span></section>
            <div className="section-heading"><div><div className="eyebrow pink">THE ONES WHO MAKE THE STORY</div><h2>Meet the characters<span className="heading-dot">.</span></h2></div><span className="section-meta"><Heart size={13}/> HEART TO COLLECT</span></div>
            {currentFranchise.characters.filter(c => `${c.name} ${c.section || ""}`.toLowerCase().includes(q)).length ? characterGrid(currentFranchise.characters.filter(c => `${c.name} ${c.section || ""}`.toLowerCase().includes(q))) : <Empty icon={<Search/>} title="No characters found" description="Try another name in this universe." action="Clear search" onAction={() => setQuery("")}/>}
          </>}

          {view.type === "favorites" && <><PageHeading kicker="THE CHARACTERS THAT STAY WITH YOU" title="Liked characters" description="Your all-star cast, across every universe." action={<button className="primary-button" onClick={() => setDialog({type:"create"})}><Plus size={16}/> Create a list</button>}/><div className="collection-summary"><Heart size={16}/><b>{collection.favorites.length}</b> characters in your orbit<span>Likes are separate from your rankings.</span></div>{collection.favorites.length ? (matchingCharacters.filter(c => collection.favorites.includes(c.id)).length ? characterGrid(matchingCharacters.filter(c => collection.favorites.includes(c.id))) : <Empty icon={<Search/>} title="No matching favourites" description="Try another search." action="Clear search" onAction={() => setQuery("")}/>) : <Empty icon={<Heart/>} title="Every legend starts somewhere" description="Tap a heart on any character to save them here. Liking a character never changes your ranking lists." action="Find your characters" onAction={() => navigate({type:"universes"})}/>}</>}

          {view.type === "lists" && <><PageHeading kicker="CROSSOVERS WITHOUT LIMITS" title="My lists" description="Different worlds. Your definitive order." action={<button className="primary-button" onClick={() => setDialog({type:"create"})}><Plus size={16}/> Create a list</button>}/>{collection.lists.length ? <div className="list-cards">{collection.lists.filter(l => l.name.toLowerCase().includes(q)).map((l, i) => <button className="collection-card" key={l.id} onClick={() => navigate({type:"list", id:l.id})}><div className="collection-card-top"><FolderHeart size={25}/><span>COLLECTION / {number(i+1)}</span><ArrowUpRight size={19}/></div><div className="list-preview">{l.order.slice(0, 4).map(id => <img key={id} src={charactersById.get(id)?.image} alt={charactersById.get(id)?.name}/>)}{!l.order.length && <span>YOUR LEGENDS GO HERE</span>}</div><h3>{l.name}</h3><p>{l.franchises.map(id => catalog.find(f => f.id === id)?.name).join(" · ")}</p><div className="collection-card-bottom">{l.order.length} CHARACTERS <span>{l.franchises.length} UNIVERSES <ArrowRight size={15}/></span></div></button>)}<button className="collection-card new-collection" onClick={() => setDialog({type:"create"})}><Plus size={30}/><h3>A new kind of crossover</h3><p>Pick any combination of universes.<br/>Make something entirely yours.</p><span>Create a list <ArrowUpRight size={14}/></span></button></div> : <Empty icon={<ListOrdered/>} title="Your rankings. Your rules." description="Create a list, choose its universes, and drag characters into the perfect order. Every list has an independent ranking." action="Create your first list" onAction={() => setDialog({type:"create"})}/>}</>}

          {view.type === "list" && currentList && <><button className="back-button" onClick={() => navigate({type:"lists"})}><ArrowLeft size={15}/> Back to my lists</button><PageHeading kicker="YOUR PERSONAL HALL OF FAME" title={currentList.name} description="Every legend in exactly the right place." action={<div className="button-group"><button className="secondary-button" onClick={() => setDialog({type:"add",id:currentList.id})}><Plus size={15}/> Add characters</button><button className="secondary-button" onClick={() => setDialog({type:"edit",list:currentList})}><Settings2 size={15}/> Edit list</button><button className="icon-button danger" aria-label={`Delete ${currentList.name}`} onClick={() => setDialog({type:"delete",list:currentList})}><Trash2 size={17}/></button></div>}/><div className="scope-chips">{currentList.franchises.map(id => <button key={id} onClick={() => navigate({type:"franchise",id})}><span style={{background:catalog.find(f => f.id === id)?.accent}}/>{catalog.find(f => f.id === id)?.name}<ArrowUpRight size={12}/></button>)}</div><div className="ranking-toolbar"><span><GripVertical size={16}/> DRAG TO RANK YOUR CHARACTERS</span><span><Check size={14}/> {storageError ? "SESSION ONLY" : "SAVED ON THIS DEVICE"}</span></div>{q && <div className="search-ranking-note">Clear search to reorder the full list.<button onClick={() => setQuery("")}>Clear search <X size={13}/></button></div>}{currentList.order.length ? <RankedList list={currentList} characters={charactersById} query={q} onReorder={(from,to) => reorder(currentList.id,from,to)} favorites={collection.favorites} onHeart={heart} onRemove={id => { setCollection(prev => removeFromList(prev,currentList.id,id,catalog)); setNotice("Removed from this list only"); }}/> : <Empty icon={<FolderHeart/>} title="A clean slate" description="Add people from any universe, or restore characters you removed." action="Add characters" onAction={() => setDialog({type:"add",id:currentList.id})}/>}<div className="list-footnote-row"><p className="list-footnote">Hearts are independent likes. Add or remove characters here without changing your likes.</p>{!!currentList.excluded?.length && <button className="restore-button" onClick={() => setDialog({type:"restore",id:currentList.id})}><Plus size={13}/> Restore removed ({currentList.excluded.length})</button>}</div></>}
          {view.type === "list" && !currentList && ready && <Empty icon={<FolderHeart/>} title="This list is no longer here" description="Your other collections are waiting in My lists." action="View my lists" onAction={() => navigate({type:"lists"})}/>}
        </div>
        <footer className="footer"><span><Radio size={13}/> FREQUENCY <b>© {new Date().getFullYear()}</b></span><span>BUILT FOR THE BEAUTIFULLY OBSESSED <span className="pink">✦</span></span><button onClick={() => setDialog({type:"about"})}>ARCHIVE INFO <ArrowUpRight size={12}/></button></footer>
      </main>
    </div>
    {notice && <div role="status" className="toast"><Check size={16}/>{notice}</div>}
    {dialog && <DialogShell onClose={() => setDialog(null)}>{dialog.type === "create" || dialog.type === "edit" ? <ListForm catalog={catalog} favorites={collection.favorites} defaultName={`My list ${collection.lists.length+1}`} existing={dialog.type === "edit" ? dialog.list : undefined} onSave={saveList} onClose={() => setDialog(null)}/> : dialog.type === "add" ? <AddCharacters characters={allCharacters} list={collection.lists.find(l=>l.id===dialog.id)} onAdd={id=>{setCollection(prev=>addToList(prev,dialog.id,id,catalog));setNotice("Added to this list only");}}/> : dialog.type === "restore" ? <RestoreCharacters list={collection.lists.find(l=>l.id===dialog.id)} characters={charactersById} onRestore={id=>{setCollection(prev=>restoreToList(prev,dialog.id,id,catalog));setNotice(id ? "Character restored to the end of this list" : "All characters restored");}}/> : dialog.type === "delete" ? <><div className="modal-icon"><Trash2/></div><span className="eyebrow pink">COLLECTION MANAGEMENT</span><h2>Delete “{dialog.list.name}”?</h2><p>This deletes the list and its ranking. Your favourite characters and other lists stay saved.</p><div className="modal-actions"><button className="secondary-button" onClick={() => setDialog(null)}>Keep list</button><button className="primary-button" onClick={() => { const id=dialog.list.id; setCollection(prev=>({...prev,lists:prev.lists.filter(l=>l.id!==id)}));setDialog(null);navigate({type:"lists"});setNotice("List deleted");}}>Delete list</button></div></> : <><Brand/><div className="about-content"><span className="eyebrow pink">A PLACE FOR YOUR MANY OBSESSIONS</span><h2>Welcome to your frequency.</h2><p>Explore the archive, heart your favourite characters, and create lists that cross any number of universes. Lists start with every character from their selected universes. Drag to rank them, or use the arrow controls. Hearts are independent likes; × removes a character from just that list.</p><div className="about-callout"><ShieldCheck size={22}/><div><b>Your collection lives on this device.</b><p>Favourites and rankings are saved in this browser. Clearing browser data will remove them; they don’t sync to other devices.</p></div></div><p className="attribution">An independent fan project. Franchise logos and character artwork belong to their respective rights holders. No affiliation or endorsement is implied. The catalogue is curated by the developer.</p><div className="source-links">{catalog.map(f => <a key={f.id} href={f.sourceUrl || "#"} target="_blank" rel="noreferrer">{f.name}<ArrowUpRight size={11}/></a>)}</div></div></>}</DialogShell>}
  </div>;
}

function FranchiseCard({franchise:f,index,onClick}: {franchise:Franchise;index:number;onClick:()=>void}) {
  const useAbstractArt = ["bleach", "naruto", "bungo-stray-dogs"].includes(f.id);
  const art = useAbstractArt ? [] : [f.cover, ...f.characters.slice(0, 5).map(c => c.image)];
  const [artIndex,setArtIndex]=useState(0);
  useEffect(()=>{if(art.length<2)return;const timer=window.setInterval(()=>setArtIndex(i=>(i+1)%art.length),4200+(index%3)*650);return()=>window.clearInterval(timer);},[art.length,index]);
  return <button className={`franchise-card franchise-${f.id}`} style={{"--accent":f.accent,"--index":index} as CSSProperties} onClick={onClick} aria-label={`Explore ${f.name}`}>{art.length ? <img key={art[artIndex]} className="card-cover" src={art[artIndex]} alt="" loading={index > 2 ? "lazy" : "eager"}/> : <div className="card-cover card-cover-abstract" aria-hidden="true"/>}<div className="card-shade"/><span className="card-category"><span/>{f.category}</span><span className="card-coordinate">FQ / {number(index+1)}</span><div className="card-logo"><img src={f.logo} alt={`${f.name} official logo`}/>{f.secondaryLogo && <img className="secondary-logo" src={f.secondaryLogo} alt={`${f.name} secondary official logo`}/>}</div><div className="franchise-card-bottom"><div><h3>{f.name}</h3><span>{number(f.characters.length)} CHARACTERS <i/> {f.tagline}</span></div><span className="card-arrow"><ArrowUpRight size={18}/></span></div></button>;
}

function CharacterCard({character:c,favorite,onHeart,disabled}: {character:Character;favorite:boolean;onHeart:()=>void;disabled:boolean}) {
  return <article className="character-card"><div className="character-image"><img src={c.image} alt={c.name} loading="lazy" style={{objectFit:c.imageFit || "cover"}} onError={e=>{if(c.imageSourceUrl&&e.currentTarget.src!==c.imageSourceUrl)e.currentTarget.src=c.imageSourceUrl;}}/><span className="character-universe">{c.franchise}</span><button disabled={disabled} className={`heart-button ${favorite ? "favorited" : ""}`} onClick={onHeart} aria-label={`${favorite ? "Unfavourite" : "Favourite"} ${c.name}`} aria-pressed={favorite}><Heart size={19} fill={favorite ? "currentColor" : "none"}/></button></div><div className="character-copy"><span className="eyebrow">{c.section || c.franchise}</span><h3>{c.name}</h3><p>{c.description}</p></div></article>;
}

function PageHeading({kicker,title,description,action}: {kicker:string;title:string;description:string;action?:React.ReactNode}) { return <div className="page-heading"><div><div className="eyebrow pink">{kicker}</div><h1>{title}<span className="heading-dot">.</span></h1><p>{description}</p></div>{action}</div>; }
function Empty({icon,title,description,action,onAction}: {icon:React.ReactNode;title:string;description:string;action:string;onAction:()=>void}) {return <div className="empty-state"><span className="empty-icon">{icon}</span><span className="eyebrow">OPEN CHANNEL / NEW POSSIBILITIES</span><h3>{title}</h3><p>{description}</p><button className="primary-button" onClick={onAction}>{action}<ArrowUpRight size={16}/></button></div>;}

function DialogShell({children,onClose}: {children:React.ReactNode;onClose:()=>void}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const previous=document.activeElement as HTMLElement;
    const old=document.body.style.overflow; document.body.style.overflow="hidden";
    const timer=setTimeout(()=>{(ref.current?.querySelector("input,button") as HTMLElement)?.focus();},30);
    const key=(e:KeyboardEvent)=>{
      if(e.key==="Escape")onClose();
      if(e.key==="Tab"){
        const items=ref.current?.querySelectorAll<HTMLElement>('button:not(:disabled),input,a[href]');
        if(!items?.length)return;
        const first=items[0],last=items[items.length-1];
        if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
        else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
      }
    };document.addEventListener("keydown",key);
    return()=>{clearTimeout(timer);document.body.style.overflow=old;document.removeEventListener("keydown",key);previous?.focus();};
  },[]);
  return <div className="modal-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)onClose();}}><div className="modal" role="dialog" aria-modal="true" aria-label="Collection settings" ref={ref}><button className="modal-close icon-button" aria-label="Close dialog" onClick={onClose}><X size={20}/></button>{children}</div></div>;
}

function ListForm({catalog,favorites,defaultName,existing,onSave,onClose}: {catalog:Franchise[];favorites:string[];defaultName:string;existing?:FavoriteList;onSave:(name:string,ids:string[],existingId?:string,customCharacters?:boolean,initialCharacterIds?:string[])=>void;onClose:()=>void}) {
  const [name,setName]=useState(existing?.name||defaultName);
  const [selected,setSelected]=useState<string[]>(existing?.franchises||[]);
  const [customMode,setCustomMode]=useState(!!existing?.customCharacters);
  const [likedMode,setLikedMode]=useState(false);
  const isLiked=!existing&&likedMode;
  const isCustom=existing ? !!existing.customCharacters : customMode||likedMode;
  const eligible=isLiked?favorites.length:isCustom ? (existing?.order.length || 0) : catalog.filter(f=>selected.includes(f.id)).flatMap(f=>f.characters).filter(c=>!existing?.excluded?.includes(c.id)).length;
  const franchisesToSave=isLiked?catalog.filter(f=>f.characters.some(c=>favorites.includes(c.id))).map(f=>f.id):isCustom ? (existing?.franchises || []) : selected;
  const summaryTitle=isLiked?"LIKED CHARACTERS":isCustom ? "CUSTOM CHARACTER LINEUP" : `${selected.length} universe${selected.length!==1?"s" : ""} selected`;
  const summaryDetail=isLiked?`${eligible} liked character${eligible!==1?"s":""} ready to rank`:isCustom ? (existing ? `${eligible} character${eligible!==1?"s":""} currently included` : "Starts empty · add people from any franchise") : `${eligible} character${eligible!==1?"s":""} ready to rank`;

  return <form onSubmit={e=>{e.preventDefault();if(name.trim()&&(isCustom||selected.length))onSave(name.trim(),franchisesToSave,existing?.id,isCustom,isLiked?favorites:[]);}}>
    <div className="modal-icon"><FolderHeart size={25}/></div>
    <span className="eyebrow pink">MAKE YOUR OWN MULTIVERSE</span>
    <h2>{existing?"Fine-tune your list":"A new frequency starts here"}<span className="heading-dot">.</span></h2>
    <p>Likes stay separate. Choose full universe rosters or start with an empty list and add individual characters.</p>
    {!existing && <div className="list-mode-switch" role="group" aria-label="Choose how to start your list">
      <button type="button" className={!customMode&&!likedMode?"active":""} aria-pressed={!customMode&&!likedMode} onClick={()=>{setCustomMode(false);setLikedMode(false);}}><b>Full universes</b><span>Every character from the universes you select.</span></button>
      <button type="button" className={customMode?"active":""} aria-pressed={customMode} onClick={()=>{setCustomMode(true);setLikedMode(false);}}><b>Build my own</b><span>Start empty. Add any person from any franchise.</span></button>
      {!!favorites.length&&<button type="button" className={likedMode?"active":""} aria-pressed={likedMode} onClick={()=>{setCustomMode(false);setLikedMode(true);}}><b>All liked characters</b><span>Start with all {favorites.length} characters you’ve hearted.</span></button>}
    </div>}
    <label className="input-label" htmlFor="list-name">LIST NAME <span>{name.length}/60</span></label>
    <input className="name-input" id="list-name" autoFocus required maxLength={60} value={name} onChange={e=>setName(e.target.value)} placeholder="e.g. The ultimate crossover"/>
    {isCustom ? <div className="custom-list-hint"><Sparkles size={17}/><span>{existing ? "This is a custom lineup. Add or remove people on the list screen; its universe scope stays based on the characters you include." : isLiked ? `Your list will start with all ${favorites.length} liked characters. You can reorder or remove them independently of your likes.` : "Your list will start empty. After creating it, choose Add characters to search the complete catalog across every franchise."}</span></div> : <>
      <div className="input-label">CHOOSE YOUR UNIVERSES <button type="button" onClick={()=>setSelected(selected.length===catalog.length?[]:catalog.map(f=>f.id))}>{selected.length===catalog.length?"Clear all":"Select all"}</button></div>
      <div className="universe-options">{catalog.map(f=><label key={f.id} className={selected.includes(f.id)?"checked":""}><input type="checkbox" checked={selected.includes(f.id)} onChange={()=>setSelected(prev=>prev.includes(f.id)?prev.filter(id=>id!==f.id):[...prev,f.id])}/><span className="custom-checkbox">{selected.includes(f.id)&&<Check size={12}/>}</span><span className="option-dot" style={{background:f.accent}}/>{f.name}</label>)}</div>
    </>}
    <div className="form-summary"><span>{summaryTitle}</span><span>{summaryDetail}</span></div>
    <div className="modal-actions"><button type="button" className="secondary-button" onClick={onClose}>Cancel</button><button className="primary-button" disabled={!name.trim()||(!isCustom&&!selected.length)} type="submit">{existing?"Save changes":"Create list"}<ArrowUpRight size={16}/></button></div>
  </form>;
}

function AddCharacters({characters,list,onAdd}: {characters:Character[];list?:FavoriteList;onAdd:(id:string)=>void}) {
  const [search,setSearch]=useState("");
  const present=new Set(list?.order||[]);
  const matches=characters.filter(c=>!present.has(c.id)&&`${c.name} ${c.franchise} ${c.section||""}`.toLowerCase().includes(search.trim().toLowerCase())).slice(0,100);
  return <><div className="modal-icon"><Plus size={25}/></div><span className="eyebrow pink">YOUR LIST, YOUR LINEUP</span><h2>Add any character<span className="heading-dot">.</span></h2><p>Search all franchises. Adding someone here doesn’t like them or change any other list.</p><input className="name-input" aria-label="Search all characters" placeholder="Search characters or franchises…" value={search} onChange={e=>setSearch(e.target.value)}/><div className="restore-list">{matches.map(c=><div key={c.id} className="restore-item"><img src={c.image} alt={c.name} loading="lazy"/><div><b>{c.name}</b><span>{c.franchise}</span></div><button className="secondary-button" onClick={()=>onAdd(c.id)}><Plus size={14}/> Add</button></div>)}</div>{!matches.length&&<p>{search?"No available characters match that search.":"All characters are already on this list."}</p>}</>;
}

function RestoreCharacters({list,characters,onRestore}: {list?:FavoriteList;characters:Map<string,Character>;onRestore:(id:string|null)=>void}) {
  const [search,setSearch]=useState("");
  const removed=(list?.excluded || []).map(id=>characters.get(id)).filter((c):c is Character=>!!c);
  const matches=removed.filter(c=>`${c.name} ${c.franchise} ${c.section || ""}`.toLowerCase().includes(search.trim().toLowerCase()));
  return <><div className="modal-icon"><Plus size={25}/></div><span className="eyebrow pink">BACK IN YOUR ORBIT</span><h2>Restore characters<span className="heading-dot">.</span></h2><p>Bring removed characters back to the end of this list. Your other lists and likes stay exactly as they are.</p>{removed.length ? <><input className="name-input" aria-label="Search removed characters" placeholder="Search removed characters…" value={search} onChange={e=>setSearch(e.target.value)}/><div className="restore-list">{matches.map(c=><div key={c.id} className="restore-item"><img src={c.image} alt={c.name} loading="lazy"/><div><b>{c.name}</b><span>{c.franchise}</span></div><button className="secondary-button" onClick={()=>onRestore(c.id)} aria-label={`Restore ${c.name}`}><Plus size={14}/> Restore</button></div>)}</div>{!matches.length&&<p>No removed characters match your search.</p>}<div className="modal-actions"><button className="primary-button" onClick={()=>onRestore(null)}>Restore all {removed.length} characters<Plus size={15}/></button></div></> : <div className="restore-empty"><Check size={24}/><p>Every character is back in your lineup.</p></div>}</>;
}

function RankedList({list,characters,query,favorites,onReorder,onHeart,onRemove}: {list:FavoriteList;characters:Map<string,Character>;query:string;favorites:string[];onReorder:(from:number,to:number)=>void;onHeart:(id:string)=>void;onRemove:(id:string)=>void}) {
  const root=useRef<HTMLDivElement>(null);
  const dragRef=useRef<{index:number;target:number;startY:number;startScroll:number;dy:number;height:number;pointerY:number;centers:number[];startCenter:number}|null>(null);
  const [drag,setDrag]=useState<typeof dragRef.current>(null);
  const [announcement,setAnnouncement]=useState("");
  const [settling,setSettling]=useState(false);
  const frame=useRef<number>(0);
  useEffect(()=>()=>cancelAnimationFrame(frame.current),[]);
  function updateDrag(clientY:number) {
    const d=dragRef.current;if(!d||!root.current)return;
    d.pointerY=clientY;d.dy=clientY-d.startY+window.scrollY-d.startScroll;
    const center=d.startCenter+d.dy;
    d.target=d.centers.reduce((best,value,index)=>Math.abs(value-center)<Math.abs(d.centers[best]-center)?index:best,0);
    setDrag({...d});
  }
  function begin(e:PointerEvent<HTMLButtonElement>,index:number) {
    if(query||e.button!==0)return;
    e.preventDefault();e.currentTarget.setPointerCapture(e.pointerId);
    const row=e.currentTarget.closest(".rank-row")!;
    const height=row.getBoundingClientRect().height+12;
    const centers=Array.from(root.current!.querySelectorAll(".rank-row")).map(el=>{const rect=el.getBoundingClientRect();return rect.top+window.scrollY+rect.height/2;});
    dragRef.current={index,target:index,startY:e.clientY,startScroll:window.scrollY,dy:0,height,pointerY:e.clientY,centers,startCenter:centers[index]};
    setDrag({...dragRef.current});
    const scroll=()=>{const d=dragRef.current;if(!d)return;const before=window.scrollY;if(d.pointerY>window.innerHeight-90)window.scrollBy({top:12,behavior:"instant"});else if(d.pointerY<100)window.scrollBy({top:-12,behavior:"instant"});if(window.scrollY!==before)updateDrag(d.pointerY);frame.current=requestAnimationFrame(scroll);};
    frame.current=requestAnimationFrame(scroll);
  }
  function finish(cancel=false) {
    cancelAnimationFrame(frame.current);const d=dragRef.current;
    setSettling(true); requestAnimationFrame(()=>requestAnimationFrame(()=>setSettling(false)));
    if(d&&!cancel){onReorder(d.index,d.target);setAnnouncement(`${characters.get(list.order[d.index])?.name} moved to position ${d.target+1}`);}
    dragRef.current=null;setDrag(null);
  }
  const visible=list.order.filter(id=>{const c=characters.get(id);return c&&`${c.name} ${c.franchise} ${c.section || ""}`.toLowerCase().includes(query);});
  return <><div className={`ranked-list ${drag?"is-dragging":""} ${settling?"settling":""}`} ref={root}>{visible.map(id=>{
    const c=characters.get(id)!;const index=list.order.indexOf(id);let offset=0;
    if(drag){if(index===drag.index)offset=drag.dy;else if(drag.index<drag.target&&index>drag.index&&index<=drag.target)offset=-drag.height;else if(drag.index>drag.target&&index<drag.index&&index>=drag.target)offset=drag.height;}
    return <article key={id} className={`rank-row ${drag?.index===index?"dragging":""}`} style={{transform:`translateY(${offset}px)`}}><button className="drag-handle" aria-label={`Drag ${c.name} to reorder, or use up and down arrow keys`} title="Drag to reorder · Arrow keys also work" disabled={!!query} onPointerDown={e=>begin(e,index)} onPointerMove={e=>{if(dragRef.current)updateDrag(e.clientY);}} onPointerUp={()=>finish()} onPointerCancel={()=>finish(true)} onKeyDown={e=>{if(e.key==="Escape")finish(true);if(e.key==="ArrowUp"||e.key==="ArrowDown"){e.preventDefault();const to=index+(e.key==="ArrowUp"?-1:1);onReorder(index,to);if(to>=0&&to<list.order.length)setAnnouncement(`${c.name} moved to position ${to+1}`);}}}><GripVertical size={21}/></button><span className={`rank-number rank-${index+1}`}>{number(index+1)}</span><img src={c.image} alt={c.name} loading="lazy" onError={e=>{if(c.imageSourceUrl&&e.currentTarget.src!==c.imageSourceUrl)e.currentTarget.src=c.imageSourceUrl;}}/><div className="rank-copy"><span>{c.franchise}</span><h3>{c.name}</h3><p>{c.description}</p></div><div className="rank-actions"><div className="rank-arrows"><button aria-label={`Move ${c.name} up`} disabled={index===0||!!query} onClick={()=>onReorder(index,index-1)}><ArrowUp size={14}/></button><button aria-label={`Move ${c.name} down`} disabled={index===list.order.length-1||!!query} onClick={()=>onReorder(index,index+1)}><ArrowDown size={14}/></button></div><button className={`heart-button ${favorites.includes(c.id)?"favorited":""}`} aria-label={`${favorites.includes(c.id)?"Unfavourite":"Favourite"} ${c.name}`} aria-pressed={favorites.includes(c.id)} onClick={()=>onHeart(c.id)}><Heart size={18} fill={favorites.includes(c.id)?"currentColor":"none"}/></button><button className="remove-character icon-button" aria-label={`Remove ${c.name} from this list`} title="Remove from this list" onClick={()=>onRemove(c.id)}><X size={17}/></button></div></article>;
  })}</div>{!visible.length&&<p className="no-results">No characters match this search.</p>}<span className="sr-only" aria-live="polite">{announcement}</span></>;
}


