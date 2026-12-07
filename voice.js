// Piper (open-source, MIT) Vietnamese voices, run on the phone itself.
import * as ort from './lib/ort.wasm.min.mjs';
import { createPiperPhonemize } from './lib/piper.js';

const LIB = new URL('./lib/', import.meta.url).href;
ort.env.wasm.wasmPaths = LIB;
ort.env.wasm.numThreads = 1;      // no SharedArrayBuffer on a plain static host

const HF = 'https://huggingface.co/diffusionstudio/piper-voices/resolve/main/vi/vi_VN/';
export const VOICES = {
  vais1000: { file: 'vais1000/medium/vi_VN-vais1000-medium.onnx', label: 'Giọng nữ rõ (Piper VAIS, 63 MB)' },
  '25hours': { file: '25hours_single/low/vi_VN-25hours_single-low.onnx', label: 'Giọng nữ miền Bắc (Piper 25h, 63 MB)' },
  vivos: { file: 'vivos/x_low/vi_VN-vivos-x_low.onnx', label: 'Giọng nhẹ, tải nhanh (Piper Vivos, 28 MB)' },
};

async function fetchCached(url, onProgress) {
  let cache = null;
  try { cache = await caches.open('piper-vi-v1'); const hit = await cache.match(url); if (hit) return hit.arrayBuffer(); } catch (e) {}
  const r = await fetch(url);
  if (!r.ok) throw new Error('download ' + r.status);
  const total = +r.headers.get('content-length') || 0;
  let buf;
  if (onProgress && r.body && total) {
    const reader = r.body.getReader(), chunks = []; let got = 0;
    for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; onProgress(got / total); }
    const all = new Uint8Array(got); let o = 0; for (const c of chunks) { all.set(c, o); o += c.length; }
    buf = all.buffer;
  } else buf = await r.arrayBuffer();
  try { cache && await cache.put(url, new Response(buf.slice(0))); } catch (e) {}
  return buf;
}

// rebuild ids from the voice's own phoneme table (older voices use a different numbering)
function mapIds(phonemes, map) {
  const id = p => (map[p] || [])[0];
  const out = [id('^')];
  for (const p of phonemes) { const v = map[p]; if (v) { out.push(...v); if (map['_']) out.push(id('_')); } }
  out.push(id('$'));
  return out.filter(x => x !== undefined);
}
async function phonemize(text, espeakVoice, idMap) {
  // a fresh phonemizer each time: its main() can only run once per instance
  return new Promise((resolve, reject) => {
    createPiperPhonemize({
      print: l => { try { const j = JSON.parse(l); resolve(idMap && j.phonemes ? mapIds(j.phonemes, idMap) : j.phoneme_ids); } catch (e) { reject(e); } },
      printErr: l => reject(new Error(l)),
      locateFile: f => f.endsWith('.wasm') ? LIB + 'piper_phonemize.wasm' : f.endsWith('.data') ? LIB + 'piper_phonemize.data' : f,
    }).then(m => m.callMain(['-l', espeakVoice, '--input', JSON.stringify([{ text }]), '--espeak_data', '/espeak-ng-data']), reject);
  });
}

const loaded = {};
export async function load(id, onProgress) {
  if (loaded[id]) return loaded[id];
  const v = VOICES[id];
  loaded[id] = (async () => {
    const cfg = JSON.parse(new TextDecoder().decode(await fetchCached(HF + v.file + '.json')));
    const model = await fetchCached(HF + v.file, onProgress);
    const session = await ort.InferenceSession.create(model, { executionProviders: ['wasm'] });
    return { cfg, session };
  })();
  try { return await loaded[id]; } catch (e) { delete loaded[id]; throw e; }
}

// text → { samples: Float32Array, rate }
export async function synth(id, text, speed = 1) {
  const { cfg, session } = await load(id);
  const ids = await phonemize(text, cfg.espeak.voice, cfg.phoneme_id_map);
  const feeds = {
    input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
    input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
    scales: new ort.Tensor('float32', Float32Array.from([cfg.inference.noise_scale, cfg.inference.length_scale / speed, cfg.inference.noise_w]), [3]),
  };
  if (Object.keys(cfg.speaker_id_map || {}).length) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([0n]), [1]);
  const out = await session.run(feeds);
  return { samples: out.output.data, rate: cfg.audio.sample_rate };
}

export function toWav(samples, rate) {
  const b = new DataView(new ArrayBuffer(44 + samples.length * 2));
  const w = (o, s) => [...s].forEach((c, i) => b.setUint8(o + i, c.charCodeAt(0)));
  w(0, 'RIFF'); b.setUint32(4, 36 + samples.length * 2, true); w(8, 'WAVEfmt ');
  b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true); b.setUint32(24, rate, true);
  b.setUint32(28, rate * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); w(36, 'data'); b.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) b.setInt16(44 + i * 2, Math.max(-1, Math.min(1, samples[i])) * 32767, true);
  return new Blob([b.buffer], { type: 'audio/wav' });
}
