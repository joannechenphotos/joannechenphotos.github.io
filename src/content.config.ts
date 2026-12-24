import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

/** The upload page writes "photo.webp"; Astro needs "./photo.webp". */
const besideEntry = (value: unknown) =>
  typeof value === 'string' && value !== '' && !/^(\.{1,2}\/|\/|https?:)/.test(value)
    ? `./${value}`
    : value;

export const FLOWERS = ['pink', 'white', 'yellow', 'coral'] as const;

// Kept forgiving on purpose: a half-finished project must never stop the whole
// site from publishing. Projects without photos are skipped in lib/projects.ts.
const projects = defineCollection({
  loader: glob({ pattern: '*/index.md', base: './src/content/projects' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      year: z.coerce.string().optional(),
      description: z.string().optional(),
      flower: z.enum(['surprise', ...FLOWERS]).catch('surprise'),
      visible: z.boolean().default(true),
      created: z.coerce.date(),
      photos: z
        .array(
          z.object({
            src: z.preprocess(besideEntry, image()),
            caption: z.string().optional(),
          }),
        )
        .default([]),
    }),
});

const welcome = defineCollection({
  loader: glob({ pattern: 'welcome.yml', base: './src/content/welcome' }),
  schema: ({ image }) =>
    z.object({
      name: z.string(),
      summary: z.string(),
      headshot: z.preprocess(besideEntry, image()).optional(),
      email: z.string().optional(),
      instagram: z.string().optional(),
      linkedin: z.string().optional(),
    }),
});

export const collections = { projects, welcome };
