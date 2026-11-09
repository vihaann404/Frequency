import assert from "node:assert/strict";
import test from "node:test";
import { emptyCollection, moveCharacter, readCollection, reconcile, removeFromList, restoreToList, toggleFavorite, type Collection, type FavoriteList, type Franchise } from "../lib/collection.ts";

const catalog: Franchise[] = [
  {id:"bleach",name:"Bleach",names:["Ichigo","Rukia"]},
  {id:"naruto",name:"Naruto",names:["Naruto","Sasuke"]},
  {id:"marvel",name:"Marvel",names:["Spider-Man","Iron Man"]},
].map(({id,name,names})=>({id,name,category:"Test",tagline:"Test",description:"Test",accent:"#00ffff",logo:"/assets/"+id+".svg",cover:"/assets/"+id+".jpg",characters:names.map((n,i)=>({id:id+"-"+i,name:n,image:"/assets/"+id+"-"+i+".jpg",description:"From "+name+".",franchise:name}))}));
const ids=catalog.flatMap(f=>f.characters.map(c=>c.id));
const list=(id:string,franchises:string[],order:string[]=[],excluded:string[]=[]):FavoriteList=>({id,name:id,franchises,order,excluded,createdAt:"2026-11-09T10:00:00.000Z"});
const state=(favorites:string[],lists:FavoriteList[]):Collection=>({version:1,favorites,lists});

test("every selected universe supplies its full roster without any likes",()=>{
  const lists=Array.from({length:7},(_,i)=>list("combination-"+(i+1),catalog.filter((_,bit)=>(i+1)&(1<<bit)).map(f=>f.id)));
  const result=reconcile(state([],lists),catalog);
  for(const l of result.lists)assert.deepEqual(l.order,catalog.filter(f=>l.franchises.includes(f.id)).flatMap(f=>f.characters.map(c=>c.id)));
  assert.deepEqual(result.favorites,[]);
});
test("moving fourth to first shifts intermediate ranks in only that list",()=>{
  const initial=reconcile(state([],[list("a",["bleach","naruto"]),list("b",["bleach","naruto"])]),catalog);
  const result={...initial,lists:initial.lists.map(l=>l.id==="a"?{...l,order:moveCharacter(l.order,3,0)}:l)};
  assert.deepEqual(result.lists[0].order,["naruto-1","bleach-0","bleach-1","naruto-0"]);
  assert.deepEqual(result.lists[1].order,initial.lists[1].order);
  assert.deepEqual(initial.lists[0].order,["bleach-0","bleach-1","naruto-0","naruto-1"]);
});
test("liking and unliking never alter list membership or rank",()=>{
  const initial=reconcile(state([],[list("a",["bleach","marvel"],["marvel-1","bleach-1","marvel-0","bleach-0"])]),catalog);
  const liked=toggleFavorite(initial,"bleach-0",catalog);
  assert.deepEqual(liked.favorites,["bleach-0"]);
  assert.strictEqual(liked.lists,initial.lists);
  assert.deepEqual(toggleFavorite(liked,"bleach-0",catalog),initial);
});
test("removing affects only that list and never its heart",()=>{
  const initial=reconcile(state(["bleach-0"],[list("a",["bleach"]),list("b",["bleach","marvel"])]),catalog);
  const result=removeFromList(initial,"a","bleach-0",catalog);
  assert.deepEqual(result.lists[0].order,["bleach-1"]);
  assert.deepEqual(result.lists[0].excluded,["bleach-0"]);
  assert.deepEqual(result.lists[1],initial.lists[1]);
  assert.deepEqual(result.favorites,["bleach-0"]);
});
test("removals persist on reload, reconciliation, and heart toggles",()=>{
  let result=reconcile(state([],[list("a",["bleach","marvel"],["marvel-1","bleach-1","bleach-0","marvel-0"])]),catalog);
  result=removeFromList(result,"a","bleach-0",catalog);
  result=toggleFavorite(result,"bleach-0",catalog);
  result=readCollection(JSON.stringify(result),catalog);
  assert.deepEqual(result.lists[0].order,["marvel-1","bleach-1","marvel-0"]);
  assert.deepEqual(result.lists[0].excluded,["bleach-0"]);
  assert.deepEqual(result.favorites,["bleach-0"]);
});
test("restoring appends characters without changing retained ranks or likes",()=>{
  const initial=reconcile(state([],[list("a",["bleach","marvel"],["marvel-1","bleach-1"],["bleach-0","marvel-0"])]),catalog);
  const restored=restoreToList(initial,"a","bleach-0",catalog);
  assert.deepEqual(restored.lists[0].order,["marvel-1","bleach-1","bleach-0"]);
  assert.deepEqual(restored.lists[0].excluded,["marvel-0"]);
  assert.deepEqual(restored.favorites,[]);
  assert.deepEqual(restoreToList(restored,"a",null,catalog).lists[0].order,["marvel-1","bleach-1","bleach-0","marvel-0"]);
});
test("scope edits retain common ranks and exclusions and add the new full roster",()=>{
  const initial=reconcile(state(["naruto-1"],[list("a",["bleach","naruto"],["naruto-1","bleach-1","naruto-0"],["bleach-0"])]),catalog);
  const edited=reconcile({...initial,lists:[{...initial.lists[0],franchises:["bleach","marvel"]}]},catalog);
  assert.deepEqual(edited.lists[0].order,["bleach-1","marvel-0","marvel-1"]);
  assert.deepEqual(edited.lists[0].excluded,["bleach-0"]);
  assert.deepEqual(edited.favorites,["naruto-1"]);
});
test("new catalogue characters append while excluded ones stay removed",()=>{
  const initial=reconcile(state([],[list("a",["bleach"],["bleach-1"],["bleach-0"])]),catalog);
  const expanded=catalog.map(f=>f.id==="bleach"?{...f,characters:[...f.characters,{...f.characters[0],id:"bleach-2",name:"Byakuya"}]}:f);
  const result=reconcile(initial,expanded);
  assert.deepEqual(result.lists[0].order,["bleach-1","bleach-2"]);
  assert.deepEqual(result.lists[0].excluded,["bleach-0"]);
});
test("old likes-only lists migrate to full rosters without losing manual order",()=>{
  const raw=JSON.stringify({version:1,favorites:["bleach-0","marvel-1"],lists:[{id:"old",name:"Old list",franchises:["bleach","marvel"],order:["marvel-1","bleach-0"],createdAt:"2026-11-09"}]});
  const loaded=readCollection(raw,catalog);
  assert.deepEqual(loaded.favorites,["bleach-0","marvel-1"]);
  assert.deepEqual(loaded.lists[0].order,["marvel-1","bleach-0","bleach-1","marvel-0"]);
  assert.deepEqual(loaded.lists[0].excluded,[]);
});
test("reload preserves names, scopes, likes, exclusions, and independent rankings",()=>{
  const expected=reconcile(state(["marvel-1"],[{...list("a",["bleach","marvel"],["marvel-1","bleach-1","marvel-0"],["bleach-0"]),name:"Soul × Stark"},list("b",["bleach"],["bleach-1","bleach-0"])]),catalog);
  assert.deepEqual(readCollection(JSON.stringify(expected),catalog),expected);
  assert.deepEqual(readCollection(null,catalog),emptyCollection());
});
test("removed catalogue references are pruned without disturbing ranks",()=>{
  const saved=state(ids,[list("a",["bleach","naruto","marvel"],[...ids].reverse(),["naruto-0"])]);
  const result=readCollection(JSON.stringify(saved),catalog.filter(f=>f.id!=="naruto"));
  assert.deepEqual(result.lists[0].order,["marvel-1","marvel-0","bleach-1","bleach-0"]);
  assert.deepEqual(result.lists[0].excluded,[]);
  assert.deepEqual(result.favorites,["bleach-0","bleach-1","marvel-0","marvel-1"]);
});
test("malformed data is rejected and recoverable invalid entries are sanitized",()=>{
  for(const raw of ['{broken','null','42','[]','{}','{"version":2,"favorites":[],"lists":[]}'])assert.throws(()=>readCollection(raw,catalog),raw);
  const raw=JSON.stringify({version:1,favorites:["bleach-0","bleach-0",42,"missing"],lists:[null,{}, {...list("valid",["bleach","bleach","missing"],["bleach-0","bleach-0",null] as unknown as string[]),excluded:["bleach-1",false,"missing"]}]});
  const result=readCollection(raw,catalog);
  assert.deepEqual(result.favorites,["bleach-0"]);
  assert.equal(result.lists.length,1);
  assert.deepEqual(result.lists[0].order,["bleach-0"]);
  assert.deepEqual(result.lists[0].excluded,["bleach-1"]);
  assert.strictEqual(toggleFavorite(result,"unknown",catalog),result);
});
test("all characters can be removed and restored without any likes",()=>{
  let result=reconcile(state([],[list("a",["bleach"])]),catalog);
  result=removeFromList(result,"a","bleach-0",catalog);
  result=removeFromList(result,"a","bleach-1",catalog);
  assert.deepEqual(readCollection(JSON.stringify(result),catalog).lists[0].order,[]);
  assert.deepEqual(restoreToList(result,"a",null,catalog).lists[0].order,["bleach-0","bleach-1"]);
});
test("moves work both directions and ignore invalid positions",()=>{
  assert.deepEqual(moveCharacter(["a","b","c","d"],0,3),["b","c","d","a"]);
  assert.deepEqual(moveCharacter(["a","b","c","d"],3,0),["d","a","b","c"]);
  for(const [from,to] of [[0,0],[-1,2],[4,0],[0,4],[0,-1]])assert.deepEqual(moveCharacter(["a","b","c","d"],from,to),["a","b","c","d"]);
});
