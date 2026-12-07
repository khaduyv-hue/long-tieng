// Speech → English text with Moonshine (open source, made for phones), running on the phone.
import { pipeline, env } from './asr/transformers.min.js';
env.allowLocalModels = false;
env.backends.onnx.wasm.wasmPaths = new URL('./asr/', import.meta.url).href;
env.backends.onnx.wasm.numThreads = self.crossOriginIsolated ? Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)) : 1;

let asr = null;
const JUNK = /^(thank you\.?|thanks for watching!?|you|bye\.?|\.+|okay\.?|so\.?|um+\.?|uh+\.?)$/i;

// The recognizer sometimes gets stuck repeating a phrase: cut repeats, drop loops
function clean(text) {
  let t = (text || '').replace(/\[[^\]]*\]|\([^)]*\)|\*[^*]*\*|♪/g, ' ').replace(/\s+/g, ' ').trim();
  for (let k = 0; k < 3; k++) t = t.replace(/(\b[\w' ,.!?-]{2,60}?)(?:[\s,.!?]+\1\b){2,}/gi, '$1');
  const w = t.toLowerCase().match(/[a-z']+/g) || [];
  if (w.length > 8 && new Set(w).size / w.length < 0.4) return '';
  if (JUNK.test(t) || !/[a-z]/i.test(t)) return '';
  return t;
}
const opts = a => ({
  max_new_tokens: Math.min(100, Math.ceil(a.length / 16000 * 5) + 8),   // ~ what a person can say in that time
  no_repeat_ngram_size: 4,
  repetition_penalty: 1.1,
});

async function checkClip() {
  const b = await (await fetch(new URL('./asr/check.wav', import.meta.url))).arrayBuffer();
  const pcm = new Int16Array(b, 44, (b.byteLength - 44) >> 1), a = new Float32Array(pcm.length);
  for (let i = 0; i < pcm.length; i++) a[i] = pcm[i] / 32768;
  return a;
}

async function build(model, device, progress) {
  return pipeline('automatic-speech-recognition', model, device === 'webgpu'
    ? { device: 'webgpu', dtype: { encoder_model: 'fp32', decoder_model_merged: 'q4' }, progress_callback: progress }
    : { device: 'wasm', dtype: 'q8', progress_callback: progress });
}

self.onmessage = async ({ data }) => {
  if (data.type === 'load') {
    const files = {};
    const progress = p => {
      if (p.status === 'progress' && p.total) {
        files[p.file] = [p.loaded, p.total];
        const v = Object.values(files);
        postMessage({ type: 'progress', f: v.reduce((s, x) => s + x[0], 0) / v.reduce((s, x) => s + x[1], 0) });
      }
    };
    const clip = await checkClip().catch(() => null);
    // try the phone's graphics chip first, check it hears correctly, else use the CPU
    let gpu = false;
    if (!data.noGpu && self.navigator && navigator.gpu) { try { gpu = !!(await navigator.gpu.requestAdapter()); } catch (e) {} }
    for (const device of (gpu ? ['webgpu'] : ['wasm'])) {
      try {
        asr = await build(data.model, device, progress);
        let ms = 0, ok = true;
        if (clip) {
          const t0 = performance.now();
          const out = await asr(clip, opts(clip));
          ms = performance.now() - t0;
          ok = /american/i.test(out.text || '');
        }
        if (!ok) throw new Error('check failed');
        postMessage({ type: 'ready', device, threads: env.backends.onnx.wasm.numThreads, speed: clip ? (clip.length / 16000) / (ms / 1000) : 0 });
        return;
      } catch (e) {
        asr = null;
        // a failed GPU try can spoil the runtime: ask for a fresh worker on the CPU
        if (device === 'webgpu') { postMessage({ type: 'retry-cpu' }); return; }
      }
    }
    postMessage({ type: 'error', msg: 'load failed' });
  } else if (data.type === 'run') {
    try {
      const out = await asr(data.audio, opts(data.audio));
      postMessage({ type: 'text', id: data.id, text: clean(out.text) });
    } catch (e) { postMessage({ type: 'text', id: data.id, text: '', err: String(e) }); }
  }
};
