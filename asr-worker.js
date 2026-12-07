// Speech → English text with Whisper (open source), running on the phone.
import { pipeline, env } from './asr/transformers.min.js';
env.allowLocalModels = false;
env.backends.onnx.wasm.wasmPaths = new URL('./asr/', import.meta.url).href;
env.backends.onnx.wasm.numThreads = 1;
let asr = null;
const JUNK = /^(thank you\.?|thanks for watching!?|you|bye\.?|\.+|okay\.?)$/i;
self.onmessage = async ({ data }) => {
  if (data.type === 'load') {
    try {
      const files = {};
      asr = await pipeline('automatic-speech-recognition', data.model, {
        dtype: 'q8', device: 'wasm',
        progress_callback: p => {
          if (p.status === 'progress' && p.total) { files[p.file] = [p.loaded, p.total];
            const v = Object.values(files); postMessage({ type: 'progress', f: v.reduce((a, x) => a + x[0], 0) / v.reduce((a, x) => a + x[1], 0) }); }
        },
      });
      postMessage({ type: 'ready' });
    } catch (e) { postMessage({ type: 'error', msg: String(e && e.message || e) }); }
  } else if (data.type === 'run') {
    try {
      const t0 = performance.now();
      const out = await asr(data.audio);
      let text = (out.text || '').replace(/\[[^\]]*\]|\([^)]*\)|\*[^*]*\*/g, ' ').replace(/\s+/g, ' ').trim();
      if (JUNK.test(text) || /^[^a-z0-9]*$/i.test(text)) text = '';
      postMessage({ type: 'text', id: data.id, text, ms: Math.round(performance.now() - t0) });
    } catch (e) { postMessage({ type: 'text', id: data.id, text: '', err: String(e) }); }
  }
};
