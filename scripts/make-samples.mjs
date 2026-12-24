// Creates placeholder projects so the site has something to show before real
// photos arrive. Usage: node scripts/make-samples.mjs [count]
import { mkdir, writeFile } from 'node:fs/promises';
import sharp from 'sharp';

const NAMES = ['Morning Fog', 'City at Dusk', 'Harbor Days', 'Paper Lanterns', 'Field Notes', 'Quiet Rooms'];
const HUES = [205, 18, 160, 340, 48, 270];
const count = Number(process.argv[2] ?? 2);

for (let i = 0; i < count; i++) {
  const title = i < NAMES.length ? NAMES[i] : `Sample Project ${i + 1}`;
  const slug = `sample-${String(i + 1).padStart(2, '0')}`;
  const dir = `src/content/projects/${slug}`;
  await mkdir(dir, { recursive: true });
  const photos = [];
  for (let n = 1; n <= 5; n++) {
    const [w, h] = n % 3 === 0 ? [1600, 2400] : [2400, 1600];
    const hue = (HUES[i % HUES.length] + n * 9) % 360;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">
      <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="hsl(${hue} 45% 78%)"/><stop offset="1" stop-color="hsl(${hue + 40} 40% 34%)"/>
      </linearGradient></defs>
      <rect width="100%" height="100%" fill="url(#g)"/>
      <circle cx="${w * (0.2 + n * 0.11)}" cy="${h * 0.36}" r="${h * 0.12}" fill="hsl(${hue + 20} 70% 90%)" opacity=".75"/>
      <text x="50%" y="88%" text-anchor="middle" font-family="Georgia, serif" font-size="88" fill="#fff" opacity=".85">Placeholder ${n}</text>
    </svg>`;
    await sharp(Buffer.from(svg)).webp({ quality: 80 }).toFile(`${dir}/photo-${n}.webp`);
    photos.push(`  - src: photo-${n}.webp${n === 1 ? '\n    caption: A sample caption' : ''}`);
  }
  await writeFile(`${dir}/index.md`, `---
title: ${title}
year: ${2026 - (i % 4)}
description: Placeholder project. Delete it once real work is uploaded.
flower: surprise
visible: true
created: ${new Date(Date.UTC(2026, 0, i + 1)).toISOString()}
photos:
${photos.join('\n')}
---
`);
}
console.log(`Made ${count} sample projects`);
