export const MAX_RESULTS = 50;

export function search(names: string[], term: string) {
  return names.filter((name) => name.includes(term)).slice(0, MAX_RESULTS);
}
