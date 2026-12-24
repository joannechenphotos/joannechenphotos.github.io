import type { ImageMetadata } from 'astro';
import coral1 from '../assets/pond/lily-coral-1.webp';
import coral2 from '../assets/pond/lily-coral-2.webp';
import pink1 from '../assets/pond/lily-pink-1.webp';
import pink2 from '../assets/pond/lily-pink-2.webp';
import white1 from '../assets/pond/lily-white-1.webp';
import white2 from '../assets/pond/lily-white-2.webp';
import yellow1 from '../assets/pond/lily-yellow-1.webp';
import yellow2 from '../assets/pond/lily-yellow-2.webp';

const byColor: Record<string, ImageMetadata[]> = {
  pink: [pink1, pink2],
  white: [white1, white2],
  yellow: [yellow1, yellow2],
  coral: [coral1, coral2],
};
const mixed = [pink1, coral1, yellow1, white1, pink2, white2, coral2, yellow2];

/** Uses the project's position, so a flower keeps its look between visits. */
export function lilyFor(color: string, index: number): ImageMetadata {
  const set = byColor[color] ?? mixed;
  return set[index % set.length];
}
