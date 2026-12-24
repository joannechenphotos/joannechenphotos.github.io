import { getCollection, getEntry } from 'astro:content';

/** Projects that should appear, oldest first, so each keeps its spot on the pond. */
export async function getProjects() {
  const all = await getCollection(
    'projects',
    ({ data }) => data.visible && data.photos.length > 0,
  );
  return all
    .map((entry) => ({ ...entry.data, slug: entry.id.replace(/\/index$/, '') }))
    .sort((a, b) => +a.created - +b.created || a.slug.localeCompare(b.slug));
}

export type Project = Awaited<ReturnType<typeof getProjects>>[number];

export async function getWelcome() {
  const entry = await getEntry('welcome', 'welcome');
  if (!entry) throw new Error('src/content/welcome/welcome.yml is missing');
  return entry.data;
}

/** Builds a link that works at the site root or under a sub-path. */
export const link = (path = '') =>
  `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${path.replace(/^\//, '')}`;
