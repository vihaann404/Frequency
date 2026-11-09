import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import sharp from 'sharp';

const root = path.resolve(import.meta.dirname, '..');
const assetRoot = path.join(root, 'public', 'assets', 'heroes');
const data = JSON.parse(await fs.readFile(path.join(root, 'scripts', 'heroes-expanded-draft.json'), 'utf8'));
const failures = JSON.parse(await fs.readFile(path.join(root, 'scripts', 'heroes-download-failures.json'), 'utf8'));
if (failures.length) throw new Error('Resolve download failures before publishing the roster');
const legacyOrder = {
  marvel: ['marvel-spider-man','marvel-iron-man','marvel-captain-america','marvel-thor','marvel-black-widow','marvel-loki'],
  dc: ['dc-batman','dc-superman','dc-wonder-woman','dc-the-flash','dc-the-joker','dc-harley-quinn'],
  'star-wars': ['star-wars-luke-skywalker','star-wars-darth-vader','star-wars-leia-organa','star-wars-han-solo','star-wars-obi-wan-kenobi','star-wars-yoda'],
};
let before = 0, after = 0;
const lowResolution = [], hashes = new Map();
const characters = data.flatMap(f => f.characters);
for (let start = 0; start < characters.length; start += 8) {
  await Promise.all(characters.slice(start, start + 8).map(async c => {
    const input = path.join(root, 'public', c.image);
    const buffer = await fs.readFile(input);
    const metadata = await sharp(buffer).metadata();
    if (!metadata.width || !metadata.height) throw new Error(`Invalid image: ${c.id}`);
    if (metadata.width < 250 || metadata.height < 250) lowResolution.push({name:c.name,width:metadata.width,height:metadata.height});
    const output = await sharp(buffer).rotate().resize({width:700,height:900,fit:'inside',withoutEnlargement:true}).webp({quality:82,effort:5}).toBuffer();
    const imagePath = path.join(assetRoot, `${c.id}.webp`);
    await fs.writeFile(imagePath, output);
    before += buffer.length; after += output.length;
    c.image = `/assets/heroes/${c.id}.webp`;
    const hash = crypto.createHash('sha256').update(output).digest('hex');
    hashes.set(hash, [...(hashes.get(hash)||[]), c.name]);
  }));
}
for (const f of data) {
  const priority = legacyOrder[f.id];
  f.characters.sort((a,b) => {
    const ia = priority.indexOf(a.id), ib = priority.indexOf(b.id);
    return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib);
  });
  if (f.characters.length !== new Set(f.characters.map(c=>c.id)).size) throw new Error('Duplicate IDs '+f.id);
  if (priority.some(id=>!f.characters.some(c=>c.id===id))) throw new Error('Missing legacy ID '+f.id);
}
const duplicates = [...hashes.values()].filter(names=>names.length>1);
console.log(JSON.stringify({counts:data.map(f=>({id:f.id,characters:f.characters.length})),beforeBytes:before,afterBytes:after,lowResolution,duplicates},null,2));
await fs.writeFile(path.join(root,'scripts','heroes-image-validation.json'),JSON.stringify({beforeBytes:before,afterBytes:after,lowResolution,duplicates},null,2)+'\n');
await fs.writeFile(path.join(root,'data','heroes.json'),JSON.stringify(data,null,2)+'\n');

// Delete only our unused original portraits, after writing/validating all optimised images.
const keep = new Set(data.flatMap(f=>[f.logo,f.cover,f.secondaryLogo,...f.characters.map(c=>c.image)]).filter(Boolean).map(p=>path.basename(p)));
for (const name of await fs.readdir(assetRoot)) {
  const target = path.resolve(assetRoot,name);
  if (path.dirname(target)!==assetRoot) throw new Error('Unexpected asset path');
  if (!keep.has(name) && /\.(jpg|jpeg|png|webp)$/i.test(name)) await fs.unlink(target);
}
console.log('Updated data/heroes.json; original logos/covers preserved.');
