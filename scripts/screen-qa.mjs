import sharp from 'sharp';
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const catalog=JSON.parse(await readFile(path.join(root,'data/screen.json'),'utf8'));
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const hashes=new Map();
let count=0;const issues=[];
for(const franchise of catalog){
  for(const c of franchise.characters){
    const p=path.join(root,'public',c.image);
    const bytes=await readFile(p);const metadata=await sharp(bytes).metadata();
    if(!metadata.width || !metadata.height)throw new Error('Invalid image '+c.id);
    if(Math.min(metadata.width,metadata.height)<200)issues.push({id:c.id,width:metadata.width,height:metadata.height});
    const hash=createHash('sha256').update(bytes).digest('hex');
    if(hashes.has(hash))throw new Error(`Duplicate image ${c.id} and ${hashes.get(hash)}`);
    hashes.set(hash,c.id);count++;
  }

  for(let page=0;page<Math.ceil(franchise.characters.length/24);page++){
    const overlays=[];
    for(let i=0;i<24;i++){
      const c=franchise.characters[page*24+i];if(!c)break;
      const left=(i%6)*200,top=Math.floor(i/6)*270;
      const portrait=await sharp(path.join(root,'public',c.image)).resize(190,230,{fit:'contain',background:'#141419'}).toBuffer();
      overlays.push({input:portrait,left:left+5,top});
      const label=Buffer.from(`<svg width="200" height="40"><text x="5" y="17" fill="white" font-family="Arial" font-size="13">${escape(c.name)}</text><text x="5" y="34" fill="#9c9ca5" font-family="Arial" font-size="10">${escape(c.id)}</text></svg>`);
      overlays.push({input:label,left,top:top+230});
    }
    await sharp({create:{width:1200,height:1080,channels:3,background:'#141419'}}).composite(overlays).jpeg({quality:85}).toFile(path.join(root,`scripts/screen-qa-${franchise.id}-${page}.jpg`));
  }
}
console.log(JSON.stringify({validImages:count,smallImages:issues},null,2));
