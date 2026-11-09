export type Character = { id: string; name: string; image: string; description: string; franchise: string; section?: string; sourceUrl?: string; imageFit?: "cover" | "contain" };
export type Franchise = { id: string; name: string; category: string; tagline: string; description: string; accent: string; logo: string; secondaryLogo?: string; cover: string; sourceUrl?: string; characters: Character[] };
export type FavoriteList = { id: string; name: string; franchises: string[]; order: string[]; createdAt: string };
export type Collection = { version: 1; favorites: string[]; lists: FavoriteList[] };
export const STORAGE_KEY = "frequency.collection.v1";
export const emptyCollection = (): Collection => ({ version: 1, favorites: [], lists: [] });
export function reconcile(data: Collection, catalog: Franchise[]): Collection {
  const characterFranchises = new Map(catalog.flatMap(f => f.characters.map(c => [c.id, f.id] as const)));
  const known = new Set(catalog.map(f => f.id));
  const favorites = [...new Set(data.favorites)].filter(id => characterFranchises.has(id));
  const lists = data.lists.map(list => {
    const franchises = [...new Set(list.franchises)].filter(id => known.has(id));
    const eligible = favorites.filter(id => franchises.includes(characterFranchises.get(id)!));
    const order = [...new Set(list.order)].filter(id => eligible.includes(id));
    return { ...list, franchises, order: [...order, ...eligible.filter(id => !order.includes(id))] };
  });
  return { version: 1, favorites, lists };
}
export function readCollection(raw: string | null, catalog: Franchise[]): Collection {
  if (!raw) return emptyCollection();
  const data = JSON.parse(raw);
  if (data.version !== 1 || !Array.isArray(data.favorites) || !Array.isArray(data.lists)) throw new Error("Unrecognized collection");
  const favorites = data.favorites.filter((id: unknown) => typeof id === "string");
  const lists = data.lists.filter((l: FavoriteList) => l && typeof l.id === "string" && typeof l.name === "string" && Array.isArray(l.franchises) && Array.isArray(l.order)).map((l: FavoriteList) => ({ ...l, franchises: l.franchises.filter(id => typeof id === "string"), order: l.order.filter(id => typeof id === "string") }));
  return reconcile({version: 1, favorites, lists}, catalog);
}
export function toggleFavorite(state: Collection, id: string, catalog: Franchise[]): Collection {
  return reconcile({ ...state, favorites: state.favorites.includes(id) ? state.favorites.filter(x => x !== id) : [...state.favorites, id] }, catalog);
}
export function moveCharacter(order: string[], from: number, to: number): string[] {
  if (from < 0 || from >= order.length || to < 0 || to >= order.length || from === to) return order;
  const next = [...order];
  next.splice(to, 0, next.splice(from, 1)[0]);
  return next;
}
