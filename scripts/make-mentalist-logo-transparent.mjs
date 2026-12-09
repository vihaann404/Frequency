import sharp from "sharp";
import fs from "node:fs/promises";

const source = "public/assets/new-franchises/the-mentalist-logo.webp";
const output = "public/assets/new-franchises/the-mentalist-logo.png";
const { data, info } = await sharp(source).removeAlpha().raw().toBuffer({ resolveWithObject: true });
const rgba = Buffer.alloc(info.width * info.height * 4);
for (let i = 0, p = 0; i < data.length; i += info.channels, p += 4) {
  const red = data[i], green = data[i + 1], blue = data[i + 2];
  const alpha = red > green * 1.3 && red > blue * 1.2 ? red : 0;
  rgba[p] = 255;
  rgba[p + 1] = 0;
  rgba[p + 2] = 0;
  rgba[p + 3] = alpha;
}
await sharp(rgba, { raw: { width: info.width, height: info.height, channels: 4 } })
  .trim({ background: { r: 0, g: 0, b: 0, alpha: 0 }, threshold: 1 })
  .png()
  .toFile(output);
const catalogPath = "data/franchises.json";
const catalog = JSON.parse(await fs.readFile(catalogPath, "utf8"));
catalog.find((franchise) => franchise.id === "the-mentalist").logo = "/assets/new-franchises/the-mentalist-logo.png";
await fs.writeFile(catalogPath, `${JSON.stringify(catalog, null, 2)}\n`);
