import path from 'node:path';
import { fileURLToPath } from 'node:url';
import dotenv from 'dotenv';
import express from 'express';
import { getOrCreateSpeech } from './ttsCache.js';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '..');
const cacheDir = path.resolve(rootDir, process.env.TTS_CACHE_DIR || 'cache');
const port = Number(process.env.PORT || 3000);

const defaults = {
  languageCode: process.env.TTS_LANGUAGE_CODE || 'ja-JP',
  voiceName: process.env.TTS_VOICE_NAME || 'ja-JP-Neural2-B',
  audioEncoding: process.env.TTS_AUDIO_ENCODING || 'MP3',
  speakingRate: Number(process.env.TTS_SPEAKING_RATE || '1'),
  pitch: Number(process.env.TTS_PITCH || '0')
};

const app = express();

app.use(express.json());
app.use('/cache', express.static(cacheDir));

app.get('/health', (_req, res) => {
  res.json({
    ok: true,
    cacheDir,
    defaults
  });
});

app.post('/api/tts', async (req, res) => {
  const {
    text,
    languageCode = defaults.languageCode,
    voiceName = defaults.voiceName,
    audioEncoding = defaults.audioEncoding,
    speakingRate = defaults.speakingRate,
    pitch = defaults.pitch,
    ssmlGender = 'NEUTRAL'
  } = req.body ?? {};

  try {
    const result = await getOrCreateSpeech({
      text,
      cacheDir,
      languageCode,
      voiceName,
      audioEncoding,
      speakingRate: Number(speakingRate),
      pitch: Number(pitch),
      ssmlGender
    });

    res.json({
      ok: true,
      cached: result.cached,
      cacheKey: result.cacheKey,
      fileName: result.fileName,
      audioUrl: `/cache/${result.fileName}`
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unknown error';
    const status = message.includes('required') || message.includes('too long') ? 400 : 500;
    res.status(status).json({
      ok: false,
      error: message
    });
  }
});

app.listen(port, () => {
  console.log(`TTS cache server listening on http://localhost:${port}`);
  console.log(`Serving cache files from ${cacheDir}`);
});
