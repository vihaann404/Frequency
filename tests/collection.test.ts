import assert from "node:assert/strict";
import test from "node:test";
import {
  emptyCollection,
  moveCharacter,
  readCollection,
  reconcile,
  toggleFavorite,
  type Collection,
  type FavoriteList,
  type Franchise,
} from "../lib/collection.ts";

const catalog: Franchise[] = [
  { id: "bleach", name: "Bleach", names: ["Ichigo", "Rukia"] },
  { id: "naruto", name: "Naruto", names: ["Naruto", "Sasuke"] },
  { id: "marvel", name: "Marvel", names: ["Spider-Man", "Iron Man"] },
].map(({ id, name, names }) => ({
  id, name, category: id === "marvel" ? "Comics & Cinema" : "Anime",
  tagline: "Test franchise", description: "Test catalog", accent: "#00ffff",
  logo: `/assets/${id}.svg`, cover: `/assets/${id}.jpg`,
  characters: names.map((character, index) => ({
    id: `${id}-${index}`, name: character, image: `/assets/${id}-${index}.jpg`,
    description: `A character from ${name}.`, franchise: name,
  })),
}));

const allCharacters = catalog.flatMap(f => f.characters.map(c => c.id));
const makeList = (id: string, franchises: string[], order: string[] = []): FavoriteList => ({
  id, name: id, franchises, order, createdAt: "2026-11-09T10:00:00.000Z",
});
const makeState = (favorites: string[], lists: FavoriteList[]): Collection => ({ version: 1, favorites, lists });

test("any franchise combination yields exactly its eligible favourites", () => {
  const lists = Array.from({ length: 7 }, (_, index) => {
    const mask = index + 1;
    return makeList(`combination-${mask}`, catalog.filter((_, bit) => mask & (1 << bit)).map(f => f.id));
  });
  const state = reconcile(makeState(allCharacters, lists), catalog);
  for (const list of state.lists) {
    const expected = catalog.filter(f => list.franchises.includes(f.id)).flatMap(f => f.characters.map(c => c.id));
    assert.deepEqual(list.order, expected, list.name);
  }
});

test("ranking fourth to first shifts intervening characters and leaves another list independent", () => {
  const initial = reconcile(makeState(allCharacters, [
    makeList("first", ["bleach", "naruto"]),
    makeList("second", ["bleach", "naruto"]),
  ]), catalog);
  const before = JSON.stringify(initial);
  const ranked = reconcile({ ...initial, lists: initial.lists.map(list => list.id === "first"
    ? { ...list, order: moveCharacter(list.order, 3, 0) }
    : list) }, catalog);
  assert.deepEqual(ranked.lists[0].order, ["naruto-1", "bleach-0", "bleach-1", "naruto-0"]);
  assert.deepEqual(ranked.lists[1].order, ["bleach-0", "bleach-1", "naruto-0", "naruto-1"]);
  assert.equal(JSON.stringify(initial), before, "the previous collection must remain immutable");
});

test("heart changes synchronize overlapping lists while respecting every list's scope", () => {
  const initial = makeState([], [
    makeList("anime", ["bleach", "naruto"]),
    makeList("crossover", ["bleach", "marvel"]),
    makeList("marvel-only", ["marvel"]),
  ]);
  const liked = toggleFavorite(initial, "bleach-0", catalog);
  assert.deepEqual(liked.favorites, ["bleach-0"]);
  assert.deepEqual(liked.lists.map(l => l.order), [["bleach-0"], ["bleach-0"], []]);
  const unliked = toggleFavorite(liked, "bleach-0", catalog);
  assert.deepEqual(unliked.favorites, []);
  assert.deepEqual(unliked.lists.map(l => l.order), [[], [], []]);
});

test("a new favourite appends after existing custom rankings in every eligible list", () => {
  const initial = reconcile(makeState(["bleach-0", "marvel-0", "bleach-1"], [
    makeList("crossover", ["bleach", "marvel"], ["bleach-1", "marvel-0", "bleach-0"]),
    makeList("marvel-only", ["marvel"], ["marvel-0"]),
    makeList("anime-only", ["bleach"]),
  ]), catalog);
  const result = toggleFavorite(initial, "marvel-1", catalog);
  assert.deepEqual(result.lists[0].order, ["bleach-1", "marvel-0", "bleach-0", "marvel-1"]);
  assert.deepEqual(result.lists[1].order, ["marvel-0", "marvel-1"]);
  assert.deepEqual(result.lists[2].order, initial.lists[2].order);
});

test("removing a favourite preserves other ranks and re-favouriting appends it", () => {
  const initial = makeState(["bleach-0", "bleach-1", "naruto-0"], [
    makeList("ranked", ["bleach", "naruto"], ["naruto-0", "bleach-0", "bleach-1"]),
  ]);
  const removed = toggleFavorite(initial, "bleach-0", catalog);
  assert.deepEqual(removed.lists[0].order, ["naruto-0", "bleach-1"]);
  const restored = toggleFavorite(removed, "bleach-0", catalog);
  assert.deepEqual(restored.lists[0].order, ["naruto-0", "bleach-1", "bleach-0"]);
});

test("editing scope retains eligible ranks and appends newly eligible favourites", () => {
  const initial = makeState(allCharacters, [
    makeList("mixed", ["bleach", "naruto"], ["naruto-1", "bleach-1", "naruto-0", "bleach-0"]),
  ]);
  const edited = reconcile({ ...initial, lists: [{ ...initial.lists[0], franchises: ["bleach", "marvel"] }] }, catalog);
  assert.deepEqual(edited.lists[0].order, ["bleach-1", "bleach-0", "marvel-0", "marvel-1"]);
  assert.deepEqual(edited.favorites, allCharacters, "scope edits do not remove global favourites");
});

test("JSON save/reload preserves multiple names, scopes, heart state, and independent rankings", () => {
  const expected = reconcile(makeState(["bleach-0", "marvel-1", "bleach-1"], [
    { ...makeList("a", ["bleach", "marvel"], ["marvel-1", "bleach-1", "bleach-0"]), name: "Soul × Stark 💜" },
    { ...makeList("b", ["bleach"], ["bleach-0", "bleach-1"]), name: "Soul Society" },
  ]), catalog);
  assert.deepEqual(readCollection(JSON.stringify(expected), catalog), expected);
  assert.deepEqual(readCollection(null, catalog), emptyCollection());
});

test("catalog changes remove missing references without disturbing retained rankings", () => {
  const saved = makeState(allCharacters, [makeList("mixed", ["bleach", "naruto", "marvel"], [...allCharacters].reverse())]);
  const reducedCatalog = catalog.filter(f => f.id !== "naruto");
  const loaded = readCollection(JSON.stringify(saved), reducedCatalog);
  assert.deepEqual(loaded.favorites, ["bleach-0", "bleach-1", "marvel-0", "marvel-1"]);
  assert.deepEqual(loaded.lists[0].franchises, ["bleach", "marvel"]);
  assert.deepEqual(loaded.lists[0].order, ["marvel-1", "marvel-0", "bleach-1", "bleach-0"]);
});

test("malformed or unsupported saved collections are rejected for the UI recovery path", () => {
  for (const raw of ["{broken", "null", "42", "[]", "{}", '{"version":2,"favorites":[],"lists":[]}', '{"version":1,"favorites":"wrong","lists":[]}']) {
    assert.throws(() => readCollection(raw, catalog), raw);
  }
});

test("recoverable corrupt entries are sanitized and duplicates cannot create duplicate ranks", () => {
  const raw = JSON.stringify({
    version: 1,
    favorites: ["bleach-0", "bleach-0", "removed-character", 42, null, "marvel-0"],
    lists: [null, {}, { id: "bad", name: "Bad", franchises: "bleach", order: [] }, {
      ...makeList("valid", ["bleach", "bleach", "missing"], ["marvel-0", "bleach-0", "bleach-0", "missing"]),
      franchises: ["bleach", 4, "bleach", "missing"],
      order: [null, "marvel-0", "bleach-0", "bleach-0", "missing"],
    }],
  });
  const loaded = readCollection(raw, catalog);
  assert.deepEqual(loaded.favorites, ["bleach-0", "marvel-0"]);
  assert.equal(loaded.lists.length, 1);
  assert.deepEqual(loaded.lists[0].franchises, ["bleach"]);
  assert.deepEqual(loaded.lists[0].order, ["bleach-0"]);
  assert.deepEqual(toggleFavorite(loaded, "unknown-id", catalog), loaded);
});

test("move supports both directions, no-op positions, and out-of-range requests", () => {
  const order = ["a", "b", "c", "d"];
  assert.deepEqual(moveCharacter(order, 0, 3), ["b", "c", "d", "a"]);
  assert.deepEqual(moveCharacter(order, 3, 0), ["d", "a", "b", "c"]);
  assert.deepEqual(moveCharacter(order, 1, 2), ["a", "c", "b", "d"]);
  for (const [from, to] of [[0, 0], [-1, 2], [4, 0], [0, 4], [0, -1]]) {
    assert.deepEqual(moveCharacter(order, from, to), order);
  }
  assert.deepEqual(order, ["a", "b", "c", "d"]);
  assert.deepEqual(moveCharacter([], 0, 0), []);
});
