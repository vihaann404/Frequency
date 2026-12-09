# Frequency

A retrofuturistic fan app for exploring anime, television, and film characters, collecting favourites, and building independently ranked crossover lists.

The catalogue contains **12 franchises and 1,029 characters**: Bleach, Naruto, Breaking Bad / Better Call Saul, Game of Thrones, Marvel, DC, Star Wars, Lord of the Rings, Bungo Stray Dogs, The Big Bang Theory / Young Sheldon, Suits, and Harry Potter. Franchise cards use actual published logos and local artwork. The interface is generated from the catalogue, so adding another franchise does not require UI changes.


| Franchise | Characters |
| --- | ---: |
| Bleach | 163 |
| Naruto | 96 |
| Breaking Bad / Better Call Saul | 57 |
| Game of Thrones | 108 |
| Marvel | 196 |
| DC | 135 |
| Star Wars | 104 |
| Lord of the Rings | 56 |
| Bungo Stray Dogs | 45 |
| The Big Bang Theory / Young Sheldon | 20 |
| Suits | 9 |
| Harry Potter | 40 |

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
- A new list can start with every character from selected franchises or as an empty custom lineup. In a custom lineup, **Add characters** searches the complete catalogue across every franchise. Hearts are independent of list membership and ranking.
- Adding an individual character to a franchise-roster list switches it to a custom lineup; additions do not like the character or change another list.
- Moving a character changes only the open list's ranking. Other lists retain their own order.
- The × button removes a character from that list only. Removed IDs are saved independently for each list; Restore removed can add one or all of them back at the end.
- Newly added catalogue characters append to franchise-roster lists without disturbing custom rankings or restoring excluded characters. Custom lineups keep their chosen members.
- Changing a list's franchise scope preserves the relative order of characters that remain eligible.
- Unknown catalogue IDs are removed when saved data is reconciled. Keep IDs stable when renaming characters or franchises.

Collection state is stored in browser `localStorage` under `frequency.collection.v1`. Favourites, list names, franchise selections, and rankings persist after refreshing or reopening the same site in the same browser profile. **There is no device or browser sync.** Different site origins have separate collections; clearing site data removes the saved collection. Blocked storage and private browsing can limit persistence.

## Developer-managed catalogue

`data/franchises.json` is the canonical data source. Only the developer changes franchises, characters, and their asset files in the project. Regular users have no catalogue add, edit, or delete controls, and the app exposes no catalogue write endpoint.

Follow [Adding or editing a franchise](docs/ADDING_FRANCHISES.md) for the short JSON template and update procedure. The home screen, character pages, filters, and list franchise options automatically reflect the data after rebuilding and publishing.

Important project files:

- `components/frequency.tsx`: the browsing, favourites, and ranking interface.
- `app/globals.css`: responsive synthwave and CRT-inspired styling.
- `lib/collection.ts`: collection types, reconciliation, independent likes, per-list removal/restoration, and ordering.
- `data/franchises.json`: the editable franchise and character catalogue.
- `public/assets/`: downloaded logos, character pictures, cover art, and provenance records.
- `scripts/validate-catalog.mjs`: catalogue and asset integrity checks.
- `tests/collection.test.ts`: collection behaviour tests.

The `data/anime.json`, `data/heroes.json`, and `data/screen.json` files and associated download scripts document the initial asset import; they are not the runtime source of truth. Make future catalogue edits in `data/franchises.json`.

## Artwork

Franchise logos are existing published assets, not generated replacements. Character imagery and marks remain the property of their respective rights holders. Source URLs are recorded in the catalogue and asset provenance files. Keep those records when adding or replacing artwork, and do not place secrets in the public catalogue or assets.
