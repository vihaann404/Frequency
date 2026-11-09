# Anime artwork provenance

All logos are original files downloaded from official franchise sites. No logo has been redrawn or generated. Character images are genuine official illustrations, anime stills, or manga artwork, obtained primarily from official sites and supplemented by reference archives. The catalog in `data/anime.json` records each asset's source URL alongside the relevant character or franchise.

- **Bleach:** `https://bleach-anime.com/en/` and its official character section, plus the official *Brave Souls* character pages at `https://www.bleach-bravesouls.com/en/character/`. The logo is the official English *Thousand-Year Blood War* logo. Original founding captain illustrations are Tite Kubo's published design sheets, indexed by name in the linked Tumblr reference archive. A few additional officers use anime stills or manga panels from the individually linked reference sources.
- **Naruto:** Logo and cover from `https://naruto-official.com/en/anime/naruto1`. Most character illustrations come from Bandai Namco's official *Ultimate Ninja Storm Connections* character pages at `https://naruto-game-sc.bn-ent.net/character/`. Additional supporting characters use genuine anime artwork or stills from the individually linked reference archives.
- **Bungo Stray Dogs:** Logo, cover, and most character illustrations come from `https://bungo-stray-dogs.jp/` and `https://bungosd.com/`, including the official *Dead Apple* and *Fifteen* pages. Additional supporting characters use genuine anime artwork or stills from the individually linked reference archives; Louisa's official design sheet was published by movie news site Eiga.com.

These third-party franchise assets remain the property of their respective rights holders. Downloading them does not grant a general redistribution license. See each linked official site for its terms.

The full-body PNGs preserve transparency and are suitable for `object-fit: contain`. Cover images are official portrait key visuals and work best with a crop around `center 32%` in a landscape tile. The white Bleach and Bungo Stray Dogs logos are intended for a dark background.

The expanded catalog has 163 Bleach entries, 96 Naruto entries, and 45 Bungo Stray Dogs entries. A few inseparable teams, such as the Lloyd twins and Sakon & Ukon, have a shared entry accurately labeled with both names. This is an extensive curated roster, not a claim to catalog every incidental character in these continuing stories.

`scripts/anime-assets.py` is the original small seed downloader. `scripts/anime-expand.py`, followed by `scripts/anime-supplement.py` and `scripts/anime-final-additions.py`, builds the expanded roster. These supplements contain the final additions and corrections; run them after the main expansion. Temporary downloaded page sources and visual QA contact sheets are kept outside the served assets under `work/anime-sources/`.
