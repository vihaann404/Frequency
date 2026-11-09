# Frequency

A retrofuturistic fan app for exploring anime, television, and film characters, collecting favourites, and building independently ranked crossover lists.

The initial catalogue contains **9 franchises and 54 characters**: Bleach, Naruto, Breaking Bad / Better Call Saul, Game of Thrones, Marvel, DC, Star Wars, Lord of the Rings, and Bungo Stray Dogs. Franchise cards use actual published logos and local artwork. The interface is generated from the catalogue, so adding another franchise does not require UI changes.

## Run locally

Use Node.js 22.13 or newer and npm. From this project directory:

```sh
npm run install:ci
npm run dev -- --port 5173 --hostname 127.0.0.1
```

Open the local URL printed by the development server. The project uses React, TypeScript, and Vinext with the Sites Cloudflare Worker build integration. The development server supports hot reload.

## Validate and build

```sh
node scripts/validate-catalog.mjs
node --experimental-strip-types --test tests/collection.test.ts
npx tsc --noEmit
npm run build
```

The catalogue check verifies required fields, stable unique IDs, matching character/franchise names, and existing nonempty local image files. It allows the catalogue to grow beyond the initial nine franchises. Collection tests cover global favourite state, franchise-scoped membership, independent ranking, and saved-data reconciliation.

To preview the built Worker locally:

```sh
npm start
```

Use the URL printed by Wrangler. Local development and built previews do not publish the app. Hosting configuration lives in `.openai/hosting.json`; use the Sites workflow to package and publish a version.

## Favourites and ranking

- A heart belongs to the shared collection. Toggling it updates the character everywhere it appears.
- Each named list stores its own selected franchise IDs and character order. Any franchise combination is supported.
- Lists include globally favourited characters from their selected franchises. Newly eligible favourites append to the end. Removing a heart removes that character from every list.
- Moving a character changes only the open list's ranking. Other lists retain their own order.
- Changing a list's franchise scope preserves the relative order of characters that remain eligible.
- Unknown catalogue IDs are removed when saved data is reconciled. Keep IDs stable when renaming characters or franchises.

Collection state is stored in browser `localStorage` under `frequency.collection.v1`. Favourites, list names, franchise selections, and rankings persist after refreshing or reopening the same site in the same browser profile. **There is no device or browser sync.** Different site origins have separate collections; clearing site data removes the saved collection. Blocked storage and private browsing can limit persistence.

## Developer-managed catalogue

`data/franchises.json` is the canonical data source. Only the developer changes franchises, characters, and their asset files in the project. Regular users have no catalogue add, edit, or delete controls, and the app exposes no catalogue write endpoint.

Follow [Adding or editing a franchise](docs/ADDING_FRANCHISES.md) for the short JSON template and update procedure. The home screen, character pages, filters, and list franchise options automatically reflect the data after rebuilding and publishing.

Important project files:

- `app/page.tsx`: the browsing, favourites, and ranking interface.
- `app/globals.css`: responsive synthwave and CRT-inspired styling.
- `lib/collection.ts`: collection types, reconciliation, favourite toggling, and ordering.
- `data/franchises.json`: the editable franchise and character catalogue.
- `public/assets/`: downloaded logos, character pictures, cover art, and provenance records.
- `scripts/validate-catalog.mjs`: catalogue and asset integrity checks.
- `tests/collection.test.ts`: collection behaviour tests.

The `data/anime.json`, `data/heroes.json`, and `data/screen.json` files and associated download scripts document the initial asset import; they are not the runtime source of truth. Make future catalogue edits in `data/franchises.json`.

## Artwork

Franchise logos are existing published assets, not generated replacements. Character imagery and marks remain the property of their respective rights holders. Source URLs are recorded in the catalogue and asset provenance files. Keep those records when adding or replacing artwork, and do not place secrets in the public catalogue or assets.
