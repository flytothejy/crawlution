/** Hand-picked illustrated portraits (ElevenLabs gpt-image-2, Creator plan), one per family (base species) plus one per other species.
 *  Keyed by family; each family's base species uses it for stage 2+ (stage 1 is the larva look). */
import type { V3FamId } from '../shared/v3';
import trophyUrl from './art/ui/trophy.webp?url';

export const trophyHtml = `<img class="crest" src="${trophyUrl}" alt="">`;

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

const SPECIES_FILES = import.meta.glob('./art/species/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
/** One portrait per non-base species (Pro plan, style-matched to the family anchors), keyed by id without `v3:`. */
export const SPECIES_ART: Record<string, string> = {};
for (const [p, u] of Object.entries(SPECIES_FILES)) SPECIES_ART[p.slice(14, -5)] = u;

/** Illustrated portrait for a `species@stage` key, or null to fall back to the drawn one. */
export function artFor(key: string): string | null {
  const at = key.lastIndexOf('@');
  if (at < 0) return null;
  const stage = Number(key.slice(at + 1));
  if (stage < 2) return null;
  const id = key.slice(0, at);
  const own = SPECIES_ART[id.replace(/^v3:/, '')];
  if (own) return own;
  const fam = SPECIES_FAM[id];
  return fam ? FAMILY_ART[fam] ?? null : null;
}

const CRESTS = import.meta.glob('./art/crest/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
/** Round family emblem (128px), keyed by family. */
export const CREST: Partial<Record<V3FamId, string>> = {};
for (const [p, u] of Object.entries(CRESTS)) CREST[p.slice(12, -5) as V3FamId] = u;
/** Inline emblem for text lines; falls back to the given emoji. */
export const crestHtml = (fam: V3FamId | undefined, fallback = '') => (fam && CREST[fam] ? `<img class="crest" src="${CREST[fam]}" alt="">` : fallback);

const GROUNDS = import.meta.glob('./art/ground/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
/** Painted floor tiles (512px, seamless), keyed by map theme. */
export const GROUND_ART: Record<string, string> = {};
for (const [p, u] of Object.entries(GROUNDS)) GROUND_ART[p.slice(13, -5)] = u;

const HEAD_FILES = import.meta.glob('./art/head/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
/** 그림 머리판(위에서 본 모습). 440×320, 머리 중심 (160,160), 반지름 80px — 코드 머리판(heads.ts)과 같은 자리·크기 */
export const HEAD_ART: Record<string, string> = {};
for (const [p, u] of Object.entries(HEAD_FILES)) HEAD_ART[p.slice(11, -5)] = u;
/** 그림 머리판 주소. 2단계(성충)부터. 주소에 ?heads=old 를 붙이면 예전 도형 머리로 비교할 수 있다 */
export function headArtFor(key: string): string | null {
  if (typeof location !== 'undefined' && /[?&]heads=old/.test(location.search)) return null;
  const at = key.lastIndexOf('@');
  if (at < 0 || Number(key.slice(at + 1)) < 2) return null;
  return HEAD_ART[key.slice(0, at).replace(/^v3:/, '')] ?? null;
}
