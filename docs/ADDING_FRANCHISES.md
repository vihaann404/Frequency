# Add or edit a franchise

`data/franchises.json` is the canonical catalog imported by the app. The home cards, character screens, filters, and favourite-list franchise options all read this array. No UI code changes are needed when adding a franchise.

1. Put the franchise's **actual logo**, cover artwork, and character pictures in `public/assets/<franchise-id>/`. Use existing original assets; do not recreate official logos. Record their source URLs.
2. Append an entry to `data/franchises.json`, following the template below. Replace the example values, give every franchise and character a unique stable ID, and keep `character.franchise` equal to its parent franchise's name.
3. Run the tests and build, then redeploy. The new franchise automatically becomes selectable in new and edited favourite lists. Existing lists keep their selected scope until the user edits them.

```json
{
  "id": "example-franchise",
  "name": "Example Franchise",
  "category": "TV & Film",
  "tagline": "A short invitation to this world.",
  "description": "A concise description of the franchise.",
  "accent": "#55d6ff",
  "logo": "/assets/example-franchise/logo.svg",
  "cover": "/assets/example-franchise/cover.jpg",
  "sourceUrl": "https://official-source.example/",
  "characters": [
    {
      "id": "example-franchise-character-one",
      "name": "Character One",
      "image": "/assets/example-franchise/character-one.jpg",
      "description": "One or two short sentences identifying this character and their role.",
      "franchise": "Example Franchise",
      "section": "Optional show, team, or story arc",
      "sourceUrl": "https://official-source.example/character-one"
    }
  ]
}
```

For a combined franchise such as Breaking Bad / Better Call Saul, add an optional `secondaryLogo` path. Use `section` to identify each character's individual show. Existing records also include optional `logoSourceUrl`, `coverSourceUrl`, or `imageSourceUrl` metadata for asset provenance.

Paths beginning `/assets/` resolve beneath `public/assets/`; do not include `public` in the JSON path. Keep IDs stable when renaming entries so saved favourites and rankings can still identify them. Removing a franchise or character prunes its unavailable references when a collection next loads.

Only developers edit the catalog and project asset files. There are no public catalog create, edit, or delete controls or write endpoints. The JSON is public read-only content; do not put secrets in it. `data/anime.json`, `data/heroes.json`, and `data/screen.json` are asset-import working files, not the app's runtime source of truth. Edit `data/franchises.json` for future catalog changes.

## Favourites and saved lists

Hearts are independent global likes. A named list can start with the complete character rosters of selected franchises, or as an empty custom lineup. Custom lists can add characters individually from across the catalogue. Each list stores its own order and excluded character IDs. Removing a character adds its ID to that list’s exclusions; it never unlikes the character or affects another list. Restoring removes the exclusion and appends the character. Newly added catalogue characters append to franchise-roster lists; custom lineups keep their selected members. Editing scope preserves retained ranks and exclusions.

Existing saved v1 lists migrate automatically: their previous order stays at the front and remaining selected-franchise characters are appended. Likes remain unchanged.

The collection is saved in browser `localStorage` under `frequency.collection.v1`. It persists after refresh and reopening the same site in the same browser profile. It does **not** sync across devices, browser profiles, or different site origins. Clearing browser site data removes it; private browsing or blocked storage can limit persistence. Franchise data itself remains in the deployed project, separate from users' collections.

## Validation

```sh
node scripts/validate-catalog.mjs
node --experimental-strip-types --test tests/collection.test.ts
npm run build
```

Also check that every referenced image loads, official logos remain unmodified and legible, the new franchise opens, and a list can select the new franchise.
