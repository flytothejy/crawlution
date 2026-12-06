// 배경음악: 한 곡(32마디, 112BPM, D장조)을 세 층으로 나눠 상황에 맞춰 섞는다(버티컬 레이어링).
//   tonal: 멜로디·화음(마림바·우쿨렐레·현악)  perc: 손 타악기(카혼·셰이커·우드블록)  bass: 콘트라베이스
// 세 층은 같은 녹음에서 나눈 것이라 박자가 어긋나지 않고, 셋을 다 켜면 원곡과 똑같다(src/client/bgm/README.md).
import tonalUrl from './bgm/bgm_tonal.mp3?url';
import percUrl from './bgm/bgm_perc.mp3?url';
import bassUrl from './bgm/bgm_bass.mp3?url';

/** 파일 앞뒤에 붙인 여유(초). 앞은 반복 끝부분, 뒤는 반복 처음 부분이라 mp3 디코더가 소리를 조금 밀어도 이음매가 맞는다 */
const PAD = 0.5;
/** 반복 길이: 정확히 32마디 */
const LOOP = 68.57129166666667;
const BEAT = 60 / 112;
const BAR = BEAT * 4;

export type MusicState = 'home' | 'calm' | 'action' | 'down';
const LAYERS = ['tonal', 'perc', 'bass'] as const;
type Layer = (typeof LAYERS)[number];
/** 상황별 섞는 비율. lp: 고음을 깎는 필터(Hz), gain: 전체 */
const MIX: Record<MusicState, Record<Layer, number> & { lp: number; gain: number }> = {
  home: { tonal: 1, perc: 0.45, bass: 0, lp: 5000, gain: 0.85 }, // 홈·선택·결과: 잔잔하게
  calm: { tonal: 1, perc: 0.75, bass: 0.7, lp: 18000, gain: 0.9 }, // 판 중 평소
  action: { tonal: 1, perc: 1, bass: 1, lp: 18000, gain: 1 }, // 싸우는 중: 원곡 그대로
  down: { tonal: 1, perc: 0.5, bass: 0.6, lp: 650, gain: 0.75 }, // 쓰러져서 기다리는 중: 먹먹하게
};
/** 효과음보다 한참 작게 깐다 */
const BASE_LEVEL = 0.34;
/** 마지막 싸움 뒤 이만큼(초) 지나면 평소로 */
const ACTION_HOLD = 6;

function bytes(url: string): Promise<ArrayBuffer> {
  // 아티팩트 화면은 fetch(data:)를 막으므로 data: 주소는 직접 푼다
  if (!url.startsWith('data:')) return fetch(url).then((r) => r.arrayBuffer());
  const bin = atob(url.slice(url.indexOf(',') + 1));
  const a = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i);
  return Promise.resolve(a.buffer);
}

export class Music {
  private ctx: AudioContext | null = null;
  private out: GainNode | null = null;
  private duckG: GainNode | null = null;
  private filt: BiquadFilterNode | null = null;
  private g = {} as Record<Layer, GainNode>;
  private t0 = 0;
  private started = false;
  private loading = false;
  private actionUntil = 0;
  private timer = 0;
  state: MusicState = 'home';
  on = true;
  private volume = 0.8;

  /** 효과음과 같은 AudioContext에 붙인다. dest는 효과음과 같은 압축기라 큰 효과음이 나면 음악이 자연히 눌린다 */
  attach(ctx: AudioContext, dest: AudioNode) {
    if (this.ctx) return;
    this.ctx = ctx;
    this.out = ctx.createGain();
    this.out.gain.value = 0;
    this.duckG = ctx.createGain();
    this.filt = ctx.createBiquadFilter();
    this.filt.type = 'lowpass';
    this.filt.Q.value = 0.5;
    this.filt.frequency.value = MIX[this.state].lp;
    for (const k of LAYERS) {
      this.g[k] = ctx.createGain();
      this.g[k].gain.value = MIX[this.state][k];
      this.g[k].connect(this.filt);
    }
    this.filt.connect(this.duckG).connect(this.out).connect(dest);
    this.timer = window.setInterval(() => this.tick(), 400);
    if (this.on) this.load();
  }

  private load() {
    if (this.loading || !this.ctx) return;
    this.loading = true;
    const ctx = this.ctx;
    const urls: Record<Layer, string> = { tonal: tonalUrl, perc: percUrl, bass: bassUrl };
    Promise.all(LAYERS.map((k) => bytes(urls[k]).then((b) => ctx.decodeAudioData(b))))
      .then((bufs) => {
        // 세 층을 같은 순간에 같은 위치에서 시작해야 박자가 맞는다
        this.t0 = ctx.currentTime + 0.15;
        LAYERS.forEach((k, i) => {
          const s = ctx.createBufferSource();
          s.buffer = bufs[i];
          s.loop = true;
          s.loopStart = PAD;
          s.loopEnd = PAD + LOOP;
          s.connect(this.g[k]);
          s.start(this.t0, PAD);
        });
        this.started = true;
        this.fadeOut(this.on ? this.level() : 0, 1.5, this.t0);
      })
      .catch(() => {
        this.loading = false; // 다음 번에 다시
      });
  }

  private level() {
    return BASE_LEVEL * this.volume * MIX[this.state].gain;
  }
  private fadeOut(v: number, sec: number, at?: number) {
    const p = this.out?.gain, t = this.ctx?.currentTime ?? 0;
    if (!p) return;
    const when = Math.max(t, at ?? t);
    p.cancelScheduledValues(t);
    p.setValueAtTime(p.value, t);
    p.setTargetAtTime(v, when, sec / 3);
  }

  /** 다음 박(또는 마디) 시각. 층이 박자에 맞춰 들어와야 어색하지 않다 */
  private next(unit: number) {
    const t = this.ctx!.currentTime;
    if (!this.started) return t;
    const pos = t - this.t0;
    return this.t0 + Math.ceil((pos + 0.03) / unit) * unit;
  }

  set(state: MusicState) {
    if (state === this.state && state !== 'action') return;
    const from = this.state;
    this.state = state;
    if (!this.ctx) return;
    // 베이스가 새로 들어오는 경우(홈 → 판)는 마디 첫 박에, 나머지는 다음 박에 맞춘다
    const when = from === 'home' && state !== 'home' ? this.next(BAR) : this.next(BEAT);
    const sec = state === 'action' ? 0.5 : state === 'down' ? 0.6 : 1.6;
    const t = this.ctx.currentTime;
    const m = MIX[state];
    for (const k of LAYERS) {
      const p = this.g[k].gain;
      p.cancelScheduledValues(t);
      p.setValueAtTime(p.value, t);
      p.setTargetAtTime(m[k], when, sec / 3);
    }
    const f = this.filt!.frequency;
    f.cancelScheduledValues(t);
    f.setValueAtTime(f.value, t);
    f.setTargetAtTime(m.lp, state === 'down' ? t : when, sec / 3);
    if (this.on) this.fadeOut(this.level(), sec, when);
  }

  /** 싸움이 났다: 잠깐 원곡 세기로 */
  action() {
    this.actionUntil = (this.ctx?.currentTime ?? 0) + ACTION_HOLD;
    if (this.state === 'calm') this.set('action');
  }
  private tick() {
    if (this.state === 'action' && this.ctx && this.ctx.currentTime > this.actionUntil) this.set('calm');
  }

  /** 필살기 같은 큰 소리가 날 때 음악을 잠깐 내린다(사이드체인) */
  duck(depth: number, sec: number) {
    const p = this.duckG?.gain, t = this.ctx?.currentTime ?? 0;
    if (!p) return;
    p.cancelScheduledValues(t);
    p.setValueAtTime(p.value, t);
    p.linearRampToValueAtTime(depth, t + 0.04);
    p.setValueAtTime(depth, t + sec);
    p.linearRampToValueAtTime(1, t + sec + 0.8);
  }

  setOn(on: boolean) {
    this.on = on;
    if (on) this.load();
    this.fadeOut(on ? this.level() : 0, on ? 1.2 : 0.4);
  }
  setVolume(v: number) {
    this.volume = v;
    if (this.on) this.fadeOut(this.level(), 0.2);
  }
}
