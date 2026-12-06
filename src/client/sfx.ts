// 효과음·진동·배경음악. 녹음 소리를 쓰고, 녹음이 없거나 아직 안 풀린 소리는 WebAudio로 합성한다.
import { platform } from './platform';
import { Music } from './music';
// 진동은 navigator.vibrate가 있는 기기(안드로이드 등)에서만 동작한다.

export type SoundName =
  | 'eat' | 'eatBig' | 'gem' | 'like' | 'yuck'
  | 'hit' | 'hitBig' | 'crit' | 'hurt' | 'hurtBig' | 'block'
  | 'skill' | 'molt' | 'kill' | 'crush' | 'ring'
  | 'warn' | 'lifeLost' | 'respawn' | 'captured' | 'win' | 'lose' | 'click' | 'ready'
  // 기술 모션 소리(예고 → 발동 → 타격)
  | 'windup' | 'windupWing' | 'dash' | 'wingDash' | 'heave' | 'slam' | 'land' | 'brace' | 'flit' | 'impact'
  // 녹음 소리만 있는 것(합성 소리 없음)
  | 'back' | 'tab' | 'unlock' | 'start'
  | 'ultBeetle' | 'ultCentipede' | 'ultMantis' | 'ultDragonfly' | 'ultBee' | 'ultAnt' | 'ultSpider' | 'ultButterfly';

// 녹음 효과음(ElevenLabs 유료 플랜, src/client/sfx/README.md).
// 파일이 있는 소리는 녹음으로, 없는 소리는 아래 합성 소리로 낸다. 주소에 ?synth=1 을 붙이면 합성 소리만 낸다.
const FILES = import.meta.glob('./sfx/*.mp3', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;
const SAMPLE_URL: Record<string, string> = {};
for (const [p, u] of Object.entries(FILES)) SAMPLE_URL[p.slice(6, -4)] = u;
/** 녹음 소리 기본 크기. 타격·기술·필살기는 여러 겹을 쌓아 압축한 소리라 촘촘하다(sfx/README.md) */
const SVOL: Partial<Record<SoundName, number>> = {
  eat: 0.22, eatBig: 0.32, gem: 0.4, like: 0.5, yuck: 0.45,
  hit: 0.4, hitBig: 0.55, crit: 0.6, hurt: 0.45, hurtBig: 0.6, block: 0.4,
  skill: 0.7, windup: 0.55, windupWing: 0.5, dash: 0.6, wingDash: 0.6, heave: 0.6, slam: 0.8, land: 0.5, brace: 0.5, flit: 0.4, impact: 0.7,
  molt: 0.8, kill: 0.65, crush: 0.7, ring: 0.45, warn: 0.5, lifeLost: 0.55, respawn: 0.45, captured: 0.5, win: 0.55, lose: 0.5,
  click: 0.32, back: 0.3, tab: 0.28, ready: 0.35, unlock: 0.6, start: 0.55,
  ultBeetle: 1, ultCentipede: 1, ultMantis: 1, ultDragonfly: 1, ultBee: 1, ultAnt: 1, ultSpider: 1, ultButterfly: 1,
};
/** 자잘한 소리(먹기·작은 타격): 기술·필살기가 나는 동안 잠깐 줄여 큰 소리가 묻히지 않게 */
const LOW = new Set<string>(['eat', 'eatBig', 'gem', 'hit', 'hurt', 'block', 'flit']);
/** 자주 나는 소리는 음높이를 살짝씩 바꿔 덜 질리게 */
const VARY = new Set<SoundName>(['eat', 'eatBig', 'gem', 'hit', 'hitBig', 'hurt', 'hurtBig', 'block', 'kill', 'flit', 'land']);
/** 같은 소리 최소 간격(ms) */
const GATE: Partial<Record<SoundName, number>> = { eat: 55, eatBig: 80, hit: 45, hitBig: 60, hurt: 70, hurtBig: 90, block: 80, ready: 400 };
/** 녹음만 있는 소리가 아직 안 풀렸을 때 대신 낼 합성 소리 */
const SYNTH_STANDIN: Partial<Record<SoundName, SoundName>> = {
  back: 'click', tab: 'click', unlock: 'molt', start: 'respawn',
  ultBeetle: 'molt', ultCentipede: 'molt', ultMantis: 'molt', ultDragonfly: 'molt', ultBee: 'molt', ultAnt: 'molt', ultSpider: 'molt', ultButterfly: 'molt',
};
/** 계열별 물기 소리(파일 이름). 세게 물기·치명타는 이 소리를 바꿔서 낸다 */
const BITE: Record<string, string> = {
  beetle: 'biteBeetle', centipede: 'biteCentipede', mantis: 'biteMantis', dragonfly: 'biteDragonfly',
  bee: 'biteBee', ant: 'biteAnt', spider: 'biteSpider', butterfly: 'biteButterfly',
};
export type BiteTier = 'hit' | 'hitBig' | 'crit';
/** 계열별 기술 소리(파일 이름). 칸마다 음높이를 바꾼다: 공격 그대로, 방어 낮게, 특수 높게 */
const SKILL: Record<string, string> = {
  beetle: 'skillBeetle', centipede: 'skillCentipede', mantis: 'skillMantis', dragonfly: 'skillDragonfly',
  bee: 'skillBee', ant: 'skillAnt', spider: 'skillSpider', butterfly: 'skillButterfly',
};
const SLOT_RATE: Record<string, number> = { main: 1, sub: 0.84, spc: 1.16 };
/** 계열별 필살기 소리 */
export const ULT_SOUND: Record<string, SoundName> = {
  beetle: 'ultBeetle', centipede: 'ultCentipede', mantis: 'ultMantis', dragonfly: 'ultDragonfly',
  bee: 'ultBee', ant: 'ultAnt', spider: 'ultSpider', butterfly: 'ultButterfly',
};

/** 기술 이펙트 → 모션 소리. 없으면 null(일반 기술 소리) */
export function fxSound(kind: string, wk?: string): SoundName | null {
  switch (kind) {
    case 'windup':
      return wk === 'dive' || wk === 'snatch' ? 'windupWing' : 'windup';
    case 'charge':
      return 'dash';
    case 'dive':
      return wk === 'sky' ? 'wingDash' : 'wingDash';
    case 'snatch':
      return 'wingDash';
    case 'lift':
      return 'heave';
    case 'thud':
      return 'slam';
    case 'land':
      return 'land';
    case 'push':
      return 'brace';
    case 'hop':
      return wk === 'jump' ? 'wingDash' : 'flit';
    case 'lifted':
      // 떨어지며 꽝: 적을 내던지는 동작에만. 다른 자세(몸 말기·휘감기·반응)는 계열 기술 소리가 맡는다
      return wk && THROWN.has(wk) ? 'impact' : null;
    default:
      return null;
  }
}
const THROWN = new Set(['thrown', 'tossed', 'skyhurl', 'fling']);
/** 내 기술에서는 계열 기술 소리가 대신 내는 공통 예고 소리 */
export const OWN_SKIP = new Set<SoundName>(['windup', 'windupWing']);
/** 예고가 있는 기술: 시전 순간의 일반 기술 소리를 내지 않는다 */
export const MOTION_FX = new Set(['windup', 'push', 'hop']);

const KEY_SND = 'crawlution.sound';
const KEY_VIB = 'crawlution.vibe';

function load(key: string): boolean {
  return platform.get(key) !== '0';
}
function save(key: string, on: boolean) {
  platform.set(key, on ? '1' : '0');
}

export class Sfx {
  private ctx: AudioContext | null = null;
  private master: GainNode | null = null;
  private low: GainNode | null = null;
  private noiseBuf: AudioBuffer | null = null;
  private last = new Map<string, number>();
  private buf = new Map<string, AudioBuffer>();
  private loading = false;
  readonly samples = typeof location === 'undefined' || !/[?&]synth=1/.test(location.search);
  sound = load(KEY_SND);
  volume = 0.8;
  vibe = load(KEY_VIB);
  /** 배경음악(같은 AudioContext를 쓴다) */
  readonly music = new Music();
  readonly canVibrate = typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function';

  /** 사용자가 처음 누를 때 불러야 소리가 난다(모바일 브라우저 규칙) */
  unlock() {
    try {
      if (!this.ctx) {
        const AC = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
        if (!AC) return;
        this.ctx = new AC();
        this.master = this.ctx.createGain();
        this.master.gain.value = 0.85 * this.volume;
        this.low = this.ctx.createGain();
        this.low.connect(this.master);
        // 여러 소리가 겹쳐도 찢어지지 않게(소리마다 이미 압축돼 있어 가볍게만)
        const comp = this.ctx.createDynamicsCompressor();
        comp.threshold.value = -10;
        comp.knee.value = 8;
        comp.ratio.value = 4;
        comp.attack.value = 0.003;
        comp.release.value = 0.15;
        this.master.connect(comp).connect(this.ctx.destination);
        this.music.attach(this.ctx, comp);
        const len = this.ctx.sampleRate * 0.5;
        this.noiseBuf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
        const d = this.noiseBuf.getChannelData(0);
        for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
      }
      this.loadSamples();
      if (this.ctx.state === 'suspended') void this.ctx.resume();
    } catch {
      this.ctx = null;
    }
  }

  /** 녹음 소리 풀기. 다 풀리기 전에는 합성 소리로 낸다 */
  private loadSamples() {
    if (this.loading || !this.ctx || !this.samples) return;
    this.loading = true;
    const ctx = this.ctx;
    // 아티팩트 화면은 fetch(data:)를 막으므로 data: 주소는 직접 푼다
    const bytes = (url: string): Promise<ArrayBuffer> => {
      if (!url.startsWith('data:')) return fetch(url).then((r) => r.arrayBuffer());
      const bin = atob(url.slice(url.indexOf(',') + 1));
      const a = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i);
      return Promise.resolve(a.buffer);
    };
    for (const [name, url] of Object.entries(SAMPLE_URL)) {
      bytes(url)
        .then((b) => ctx.decodeAudioData(b))
        .then((ab) => void this.buf.set(name, ab))
        .catch(() => {
          /* 못 풀면 합성 소리 */
        });
    }
  }

  /**
   * 내가 문 소리. 계열 소리가 있으면
   * - 일반: 그대로(음높이 살짝씩)
   * - 세게: 낮고 크게
   * - 치명타: 낮고 크게 + 공통 치명타 소리를 겹친다
   */
  bite(fam: string, tier: BiteTier, k = 1) {
    if (!this.sound || !this.ctx || !this.master || this.ctx.state !== 'running') return;
    const b = this.buf.get(BITE[fam] ?? '');
    if (!b) return this.play(tier, k);
    if (tier === 'hit') {
      if (!this.gate('hit', 45)) return;
      this.sample(b, 0.36 * k, true, 1, BITE[fam], true);
    } else if (tier === 'hitBig') {
      if (!this.gate('hitBig', 60)) return;
      this.sample(b, 0.55 * k, false, 0.86 + Math.random() * 0.05, BITE[fam]);
    } else {
      this.sample(b, 0.55 * k, false, 0.88, BITE[fam]);
      const c = this.buf.get('crit');
      if (c) this.sample(c, 0.5 * k, false, 1, 'crit');
      else this.play('crit', 0.6 * k);
    }
  }

  /**
   * 내 기술(필살기 빼고) 소리. soft: 움직임 소리가 따로 나는 기술이라 작게 깔기만 한다
   * (계열 소리가 없으면 soft는 아무 소리도 안 낸다)
   */
  skillCast(fam: string, slot: string, k = 1, soft = false) {
    if (!this.sound || !this.ctx || !this.master || this.ctx.state !== 'running') return;
    const b = this.buf.get(SKILL[fam] ?? '');
    if (!b) return soft ? undefined : this.play('skill', k);
    this.duck(soft ? 0.6 : 0.4, 0.35);
    if (!soft) this.music.action();
    this.sample(b, (soft ? 0.6 : 0.85) * k, false, SLOT_RATE[slot] ?? 1, SKILL[fam] + (soft ? '(soft)' : ''));
  }

  /** 자잘한 소리를 잠깐(sec초) depth배로 줄였다가 되돌린다 */
  private duck(depth: number, sec: number) {
    const g = this.low?.gain, t = this.ctx!.currentTime;
    if (!g) return;
    g.cancelScheduledValues(t);
    g.setValueAtTime(g.value, t);
    g.linearRampToValueAtTime(depth, t + 0.02);
    g.setValueAtTime(depth, t + sec);
    g.linearRampToValueAtTime(1, t + sec + 0.25);
  }

  private sample(b: AudioBuffer, vol: number, vary: boolean, rate = 1, key = '', low = LOW.has(key)) {
    const ctx = this.ctx!;
    (globalThis as { __sfxLog?: string[] }).__sfxLog?.push(key + '@' + rate.toFixed(2));
    const src = ctx.createBufferSource();
    src.buffer = b;
    src.playbackRate.value = vary ? rate * (0.93 + Math.random() * 0.14) : rate;
    const g = ctx.createGain();
    g.gain.value = vol;
    src.connect(g).connect(low && this.low ? this.low : this.master!);
    src.start();
  }

  setSound(on: boolean) {
    this.sound = on;
    save(KEY_SND, on);
    if (on) this.unlock();
  }
  setVolume(v: number) {
    this.volume = Math.max(0, Math.min(1, v));
    if (this.master) this.master.gain.value = 0.85 * this.volume;
    this.music.setVolume(this.volume);
  }
  setVibe(on: boolean) {
    this.vibe = on;
    save(KEY_VIB, on);
  }

  buzz(pattern: number | number[]) {
    if (!this.vibe || !this.canVibrate) return;
    try {
      navigator.vibrate(pattern);
    } catch {
      /* 무시 */
    }
  }

  /** 같은 소리가 너무 자주 겹치지 않게 최소 간격(ms) */
  private gate(name: string, ms: number) {
    const now = performance.now();
    if (now - (this.last.get(name) ?? -1e9) < ms) return false;
    this.last.set(name, now);
    return true;
  }

  private tone(freq: number, dur: number, opt: { type?: OscillatorType; vol?: number; to?: number; at?: number; attack?: number } = {}) {
    const ctx = this.ctx!, t = ctx.currentTime + (opt.at ?? 0);
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = opt.type ?? 'sine';
    o.frequency.setValueAtTime(freq, t);
    if (opt.to) o.frequency.exponentialRampToValueAtTime(Math.max(20, opt.to), t + dur);
    const v = opt.vol ?? 0.2, a = opt.attack ?? 0.005;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(v, t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(this.master!);
    o.start(t);
    o.stop(t + dur + 0.02);
  }

  private noise(dur: number, opt: { vol?: number; freq?: number; to?: number; q?: number; type?: BiquadFilterType; at?: number } = {}) {
    const ctx = this.ctx!, t = ctx.currentTime + (opt.at ?? 0);
    const src = ctx.createBufferSource();
    src.buffer = this.noiseBuf;
    const f = ctx.createBiquadFilter();
    f.type = opt.type ?? 'bandpass';
    f.frequency.setValueAtTime(opt.freq ?? 1200, t);
    if (opt.to) f.frequency.exponentialRampToValueAtTime(opt.to, t + dur);
    f.Q.value = opt.q ?? 1.2;
    const g = ctx.createGain();
    const v = opt.vol ?? 0.3;
    g.gain.setValueAtTime(v, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(f).connect(g).connect(this.master!);
    src.start(t, Math.random() * 0.2);
    src.stop(t + dur + 0.02);
  }

  /** 소리 재생. k: 크기 배율(멀리서 난 소리는 작게) */
  play(name: SoundName, k = 1) {
    if (!this.sound || !this.ctx || !this.master || this.ctx.state !== 'running') return;
    const b = this.buf.get(name);
    if (b) {
      const g = GATE[name];
      if (g && !this.gate(name, g)) return;
      if (name.startsWith('ult')) (this.duck(0.25, 0.9), this.music.duck(0.3, 1.2), this.music.action());
      else if (name === 'molt' || name === 'skill') this.duck(0.45, 0.5);
      this.sample(b, (SVOL[name] ?? 0.5) * k, VARY.has(name), 1, name);
      return;
    }
    if (name in SYNTH_STANDIN) name = SYNTH_STANDIN[name as keyof typeof SYNTH_STANDIN]!;
    const v = (x: number) => x * k;
    switch (name) {
      case 'eat': {
        if (!this.gate(name, 55)) return;
        const f = 620 + Math.random() * 260;
        this.tone(f, 0.07, { type: 'triangle', vol: v(0.09), to: f * 1.5 });
        break;
      }
      case 'eatBig':
        if (!this.gate(name, 80)) return;
        this.tone(520, 0.08, { type: 'triangle', vol: v(0.13), to: 780 });
        this.tone(780, 0.1, { type: 'triangle', vol: v(0.11), to: 1170, at: 0.06 });
        break;
      case 'gem':
        [1318, 1760, 2349, 2637].forEach((f, i) => this.tone(f, 0.22, { type: 'triangle', vol: v(0.1), at: i * 0.05 }));
        this.tone(3520, 0.3, { type: 'sine', vol: v(0.05), at: 0.2 });
        break;
      case 'like':
        [523, 659, 784, 1046, 1318].forEach((f, i) => this.tone(f, 0.25, { type: 'square', vol: v(0.06), at: i * 0.06 }));
        [1046, 1318, 1568].forEach((f) => this.tone(f, 0.55, { type: 'triangle', vol: v(0.08), at: 0.32 }));
        this.noise(0.5, { vol: v(0.08), freq: 6000, to: 9000, type: 'highpass', at: 0.3 });
        break;
      case 'yuck':
        this.tone(240, 0.45, { type: 'sawtooth', vol: v(0.12), to: 70 });
        this.tone(250, 0.45, { type: 'sawtooth', vol: v(0.08), to: 80 });
        break;
      case 'hit': {
        if (!this.gate(name, 45)) return;
        this.noise(0.08, { vol: v(0.35), freq: 1800, q: 0.9 });
        this.tone(210 + Math.random() * 60, 0.07, { type: 'square', vol: v(0.08), to: 120 });
        break;
      }
      case 'hitBig':
        if (!this.gate(name, 60)) return;
        this.noise(0.14, { vol: v(0.45), freq: 1300, to: 500, q: 0.8 });
        this.tone(160, 0.16, { type: 'square', vol: v(0.12), to: 60 });
        break;
      case 'crit':
        this.noise(0.22, { vol: v(0.5), freq: 2400, to: 600, q: 0.7 });
        this.tone(90, 0.3, { type: 'sine', vol: v(0.35), to: 40 });
        this.tone(1568, 0.18, { type: 'square', vol: v(0.07), at: 0.02 });
        this.tone(2093, 0.25, { type: 'square', vol: v(0.06), at: 0.08 });
        break;
      case 'hurt':
        if (!this.gate(name, 70)) return;
        this.noise(0.1, { vol: v(0.3), freq: 700, q: 1 });
        this.tone(140, 0.12, { type: 'sine', vol: v(0.22), to: 70 });
        break;
      case 'hurtBig':
        if (!this.gate(name, 90)) return;
        this.noise(0.2, { vol: v(0.45), freq: 500, to: 200, q: 0.8 });
        this.tone(110, 0.25, { type: 'sine', vol: v(0.35), to: 45 });
        break;
      case 'block':
        if (!this.gate(name, 80)) return;
        this.tone(1900, 0.09, { type: 'triangle', vol: v(0.09) });
        this.tone(2600, 0.12, { type: 'sine', vol: v(0.06), at: 0.02 });
        break;
      case 'skill':
        this.noise(0.4, { vol: v(0.35), freq: 400, to: 3200, q: 1.4 });
        this.tone(330, 0.35, { type: 'sawtooth', vol: v(0.07), to: 990 });
        this.tone(90, 0.3, { type: 'sine', vol: v(0.25), to: 45, at: 0.05 });
        break;
      case 'windup':
        // 낮게 으르렁 + 땅 긁는 소리
        this.tone(70, 0.22, { type: 'sawtooth', vol: v(0.12), to: 140, attack: 0.05 });
        this.noise(0.18, { vol: v(0.18), freq: 500, to: 1400, q: 0.8 });
        break;
      case 'windupWing':
        // 날개 붕― 하고 빨라짐
        this.tone(110, 0.2, { type: 'sawtooth', vol: v(0.08), to: 260, attack: 0.03 });
        this.noise(0.2, { vol: v(0.12), freq: 2500, to: 5000, q: 2.5 });
        break;
      case 'dash':
        this.noise(0.32, { vol: v(0.38), freq: 300, to: 2200, q: 0.9 });
        this.tone(95, 0.3, { type: 'sine', vol: v(0.28), to: 55 });
        break;
      case 'wingDash':
        this.noise(0.3, { vol: v(0.3), freq: 1800, to: 600, q: 1.6 });
        this.tone(180, 0.25, { type: 'sawtooth', vol: v(0.05), to: 90 });
        break;
      case 'heave':
        this.noise(0.22, { vol: v(0.3), freq: 400, to: 2600, q: 1.2 });
        this.tone(120, 0.2, { type: 'square', vol: v(0.1), to: 260 });
        break;
      case 'slam':
        this.tone(55, 0.55, { type: 'sine', vol: v(0.55), to: 28 });
        this.noise(0.4, { vol: v(0.55), freq: 900, to: 120, q: 0.6 });
        this.noise(0.15, { vol: v(0.25), freq: 3000, q: 0.8, at: 0.02 });
        break;
      case 'land':
        this.tone(80, 0.3, { type: 'sine', vol: v(0.35), to: 40 });
        this.noise(0.25, { vol: v(0.35), freq: 1400, to: 300, q: 0.7 });
        break;
      case 'brace':
        this.tone(65, 0.5, { type: 'sawtooth', vol: v(0.1), to: 80, attack: 0.04 });
        this.noise(0.45, { vol: v(0.2), freq: 300, to: 700, q: 0.7 });
        break;
      case 'flit':
        this.noise(0.18, { vol: v(0.22), freq: 3000, to: 1200, q: 2 });
        break;
      case 'impact':
        this.tone(70, 0.3, { type: 'sine', vol: v(0.3), to: 35, at: 0.25 });
        this.noise(0.2, { vol: v(0.3), freq: 1000, to: 250, q: 0.8, at: 0.25 });
        break;
      case 'molt':
        [392, 494, 587, 784].forEach((f, i) => this.tone(f, 0.5, { type: 'triangle', vol: v(0.1), at: i * 0.08, attack: 0.03 }));
        this.tone(196, 0.9, { type: 'sine', vol: v(0.2), to: 392, at: 0.05, attack: 0.1 });
        this.noise(0.7, { vol: v(0.07), freq: 5000, to: 10000, type: 'highpass', at: 0.2 });
        break;
      case 'kill':
        this.tone(1046, 0.12, { type: 'square', vol: v(0.08) });
        this.tone(1568, 0.25, { type: 'square', vol: v(0.08), at: 0.08 });
        this.noise(0.12, { vol: v(0.3), freq: 900 });
        break;
      case 'crush':
        this.noise(0.5, { vol: v(0.5), freq: 300, to: 80, type: 'lowpass', q: 0.5 });
        this.tone(70, 0.5, { type: 'sine', vol: v(0.45), to: 30 });
        [784, 988, 1175].forEach((f, i) => this.tone(f, 0.3, { type: 'square', vol: v(0.06), at: 0.12 + i * 0.07 }));
        break;
      case 'ring':
        this.tone(440, 0.4, { type: 'triangle', vol: v(0.1), to: 880 });
        break;
      case 'warn':
        for (let i = 0; i < 3; i++) {
          this.tone(880, 0.16, { type: 'square', vol: v(0.08), at: i * 0.36 });
          this.tone(660, 0.16, { type: 'square', vol: v(0.08), at: i * 0.36 + 0.18 });
        }
        break;
      case 'lifeLost':
        [523, 440, 349, 262].forEach((f, i) => this.tone(f, 0.28, { type: 'triangle', vol: v(0.13), at: i * 0.13 }));
        this.tone(80, 0.6, { type: 'sine', vol: v(0.3), to: 40 });
        break;
      case 'respawn':
        [523, 784, 1046].forEach((f, i) => this.tone(f, 0.2, { type: 'triangle', vol: v(0.09), at: i * 0.07 }));
        break;
      case 'captured':
        this.noise(0.35, { vol: v(0.3), freq: 2500, to: 500, q: 0.6 });
        this.tone(600, 0.5, { type: 'sawtooth', vol: v(0.07), to: 200 });
        break;
      case 'win':
        [523, 659, 784, 1046, 784, 1046, 1318].forEach((f, i) => this.tone(f, i === 6 ? 0.8 : 0.18, { type: 'square', vol: v(0.07), at: i * 0.12 }));
        break;
      case 'lose':
        [392, 349, 330, 262].forEach((f, i) => this.tone(f, 0.35, { type: 'triangle', vol: v(0.12), at: i * 0.2 }));
        break;
      case 'click':
        this.tone(900, 0.05, { type: 'triangle', vol: v(0.1), to: 1300 });
        break;
      case 'ready':
        if (!this.gate(name, 400)) return;
        this.tone(1318, 0.12, { type: 'triangle', vol: v(0.08) });
        this.tone(1760, 0.18, { type: 'triangle', vol: v(0.08), at: 0.07 });
        break;
    }
  }
}
