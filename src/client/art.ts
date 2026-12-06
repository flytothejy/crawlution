/** Hand-picked illustrated portraits (ElevenLabs gpt-image-2, Creator plan), one per family (base species) plus one per other species.
 *  Keyed by family; each family's base species uses it for stage 2+ (stage 1 is the larva look). */
import { V3_BY_ID, type V3FamId } from '../shared/v3';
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
/** 그림 머리판(위에서 본 모습). 720×440(해상도 2), 머리 중심 (220,220)px, 머리 반지름 84px — 코드 머리판(heads.ts, 반지름 40)과 같은 크기.
 *  뿔·볏은 틀 안에서 길이 제한 없이 그린다(scripts/headcut.py) */
export const HEAD_CENTER = 110; // 해상도 2 기준 논리 단위
export const HEAD_ART: Record<string, string> = {};
for (const [p, u] of Object.entries(HEAD_FILES)) HEAD_ART[p.slice(11, -5)] = u;
/** 애벌레(1단계) 머리판: 모양이 성충과 다른 계열만 따로 그렸다. 나비 애벌레는 종마다 색이 달라 종별로 */
const LARVA: Partial<Record<V3FamId, string>> = { beetle: 'larva_beetle', bee: 'larva_bee', dragonfly: 'larva_naiad' };
/** 그림 머리판 주소. shape는 그 단계의 머리 모양(look.shape).
 *  애벌레가 굼벵이·수채(cute·naiad)면 애벌레 그림, 지네·사마귀·개미·거미처럼 성충과 모양이 같으면 성충 그림을 쓴다.
 *  주소에 ?heads=old 를 붙이면 예전 도형 머리로 비교할 수 있다 */
export function headArtFor(key: string, shape?: string): string | null {
  if (typeof location !== 'undefined' && /[?&]heads=old/.test(location.search)) return null;
  const at = key.lastIndexOf('@');
  if (at < 0) return null;
  const id = key.slice(0, at), bare = id.replace(/^v3:/, '');
  if (shape === 'cute' || shape === 'naiad') {
    const fam = V3_BY_ID.get(id)?.fam;
    const k = fam === 'butterfly' ? 'larva_' + bare : fam ? LARVA[fam] : undefined;
    return (k && HEAD_ART[k]) ?? null;
  }
  return HEAD_ART[bare] ?? null;
}

const FOOD_FILES = import.meta.glob('./art/food/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
/** 먹이 그림(256×256, 해상도 2, 물건이 가운데 220px 안에 꽉 차게). food_a·b·c는 밝은 회백색이라 먹이 색으로 물들인다 */
export const FOOD_ART: Record<string, string> = {};
for (const [p, u] of Object.entries(FOOD_FILES)) FOOD_ART[p.slice(11, -5)] = u;
/** 그림 틀(논리 128) 대비 물건 크기 비율 */
export const FOOD_FILL = 220 / 256;
