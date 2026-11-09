# Anime artwork provenance

All logos and images here are original files downloaded from official franchise sites. No logo has been redrawn or generated. The catalog in `data/anime.json` records each asset's source URL alongside the relevant character or franchise.

- **Bleach:** `https://bleach-anime.com/en/` and its official character section. The logo is the official English *Thousand-Year Blood War* logo; the artwork is supplied by the anime's official site.
- **Naruto:** Logo and cover from `https://naruto-official.com/en/anime/naruto1`. Character illustrations from Bandai Namco's official *Ultimate Ninja Storm Connections* character pages at `https://naruto-game-sc.bn-ent.net/character/`.
- **Bungo Stray Dogs:** Logo, cover, and all character illustrations from `https://bungo-stray-dogs.jp/`.

These third-party franchise assets remain the property of their respective rights holders. Downloading them does not grant a general redistribution license. See each linked official site for its terms.

The full-body PNGs preserve transparency and are suitable for `object-fit: contain`. Cover images are official portrait key visuals and work best with a crop around `center 32%` in a landscape tile. The white Bleach and Bungo Stray Dogs logos are intended for a dark background.

`scripts/anime-assets.py` documents the download mapping and can restore missing files.
