// Runs the Piper voices off the main thread, so listening never stutters.
import { load, synth } from './voice.js';
self.onmessage = async ({ data }) => {
  try {
    if (data.type === 'load') {
      await load(data.voice, f => postMessage({ id: data.id, progress: f }));
      postMessage({ id: data.id, done: true });
    } else if (data.type === 'synth') {
      const r = await synth(data.voice, data.text, data.speed), samples = Float32Array.from(r.samples), rate = r.rate;
      postMessage({ id: data.id, done: true, samples, rate }, [samples.buffer]);
    }
  } catch (e) { postMessage({ id: data.id, error: String(e && e.message || e) }); }
};
