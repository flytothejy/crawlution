/** Hand-picked illustrated portraits (ElevenLabs gpt-image-2, Creator plan), one per family for now.
 *  Keyed by family; each family's base species uses it for stage 2+ (stage 1 is the larva look). */
import type { V3FamId } from '../shared/v3';

const FILES = import.meta.glob('./art/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;

export const FAMILY_ART: Partial<Record<V3FamId, string>> = {};
for (const [p, u] of Object.entries(FILES)) FAMILY_ART[p.slice(6, -5) as V3FamId] = u;

const SPECIES_FAM: Record<string, V3FamId> = {
  rhino: 'beetle',
  'v3:wangjine': 'centipede',
  kingmantis: 'mantis',
  giantdf: 'dragonfly',
  hornet: 'bee',
  'v3:wangant': 'ant',
  orbspider: 'spider',
  'v3:swallow': 'butterfly',
};

/** Illustrated portrait for a `species@stage` key, or null to fall back to the drawn one. */
export function artFor(key: string): string | null {
  const at = key.lastIndexOf('@');
  if (at < 0) return null;
  const stage = Number(key.slice(at + 1));
  const fam = SPECIES_FAM[key.slice(0, at)];
  return fam && stage >= 2 ? FAMILY_ART[fam] ?? null : null;
}
