import { readFileSync, realpathSync, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const publicRoot = realpathSync(path.join(root, "public"));
const errors = [];
const franchiseIds = new Set();
const characterIds = new Set();
const assets = new Set();
let characterCount = 0;

function object(value, label) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    errors.push(`${label} must be an object.`);
    return false;
  }
  return true;
}

function text(value, label) {
  if (typeof value !== "string" || !value.trim()) {
    errors.push(`${label} must be a nonempty string.`);
    return false;
  }
  return true;
}

function uniqueId(value, label, ids) {
  if (!text(value, label)) return;
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value)) {
    errors.push(`${label} must use lowercase letters, digits, and single hyphens.`);
  }
  if (ids.has(value)) errors.push(`${label} duplicates ID "${value}".`);
  ids.add(value);
}

function asset(value, label) {
  if (!text(value, label)) return;
  if (!value.startsWith("/assets/") || /[\\?#]/.test(value)) {
    errors.push(`${label} must be a local /assets/ image path, without queries or fragments.`);
    return;
  }
  if (!/\.(?:svg|png|jpe?g|webp|avif|gif)$/i.test(value)) {
    errors.push(`${label} must reference an image file.`);
    return;
  }
  const resolved = path.resolve(publicRoot, `.${value}`);
  const relative = path.relative(publicRoot, resolved);
  if (relative.startsWith(`..${path.sep}`) || relative === ".." || path.isAbsolute(relative)) {
    errors.push(`${label} resolves outside public/.`);
    return;
  }
  try {
    const actual = realpathSync(resolved);
    const actualRelative = path.relative(publicRoot, actual);
    if (actualRelative.startsWith(`..${path.sep}`) || actualRelative === ".." || path.isAbsolute(actualRelative)) {
      errors.push(`${label} points outside public/ through a symbolic link.`);
      return;
    }
    const stat = statSync(actual);
    if (!stat.isFile() || stat.size === 0) {
      errors.push(`${label} must reference a nonempty file: ${value}`);
      return;
    }
    assets.add(value);
  } catch {
    errors.push(`${label} references a missing or unreadable file: ${value}`);
  }
}

let catalog;
try {
  catalog = JSON.parse(readFileSync(path.join(root, "data", "franchises.json"), "utf8"));
} catch (error) {
  console.error(`Catalog validation failed: ${error.message}`);
  process.exit(1);
}

if (!Array.isArray(catalog) || catalog.length === 0) {
  errors.push("data/franchises.json must contain a nonempty array of franchises.");
} else {
  catalog.forEach((franchise, index) => {
    const label = `franchises[${index}]`;
    if (!object(franchise, label)) return;
    uniqueId(franchise.id, `${label}.id`, franchiseIds);
    for (const field of ["name", "category", "tagline", "description", "accent"]) {
      text(franchise[field], `${label}.${field}`);
    }
    if (typeof franchise.accent === "string" && !/^#[0-9a-f]{6}$/i.test(franchise.accent)) {
      errors.push(`${label}.accent must be a six-digit hex colour.`);
    }
    asset(franchise.logo, `${label}.logo`);
    asset(franchise.cover, `${label}.cover`);
    if (franchise.secondaryLogo !== undefined) asset(franchise.secondaryLogo, `${label}.secondaryLogo`);
    if (!Array.isArray(franchise.characters) || franchise.characters.length === 0) {
      errors.push(`${label}.characters must contain at least one character.`);
      return;
    }
    franchise.characters.forEach((character, characterIndex) => {
      const characterLabel = `${label}.characters[${characterIndex}]`;
      if (!object(character, characterLabel)) return;
      characterCount += 1;
      uniqueId(character.id, `${characterLabel}.id`, characterIds);
      for (const field of ["name", "description", "franchise"]) {
        text(character[field], `${characterLabel}.${field}`);
      }
      if (character.franchise !== franchise.name) {
        errors.push(`${characterLabel}.franchise must exactly match its parent name "${franchise.name}".`);
      }
      asset(character.image, `${characterLabel}.image`);
      if (character.imageFit !== undefined && !["contain", "cover"].includes(character.imageFit)) {
        errors.push(`${characterLabel}.imageFit must be "contain" or "cover" when supplied.`);
      }
    });
  });
}

if (errors.length) {
  console.error(`Catalog validation failed (${errors.length} issue${errors.length === 1 ? "" : "s"}):\n${errors.map(error => `- ${error}`).join("\n")}`);
  process.exitCode = 1;
} else {
  console.log(`Catalog valid: ${catalog.length} franchises, ${characterCount} characters, ${assets.size} local image assets.`);
}
