import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import textToSpeech from '@google-cloud/text-to-speech';

const client = new textToSpeech.TextToSpeechClient();
const inFlight = new Map();

function stableStringify(value) {
  if (Array.isArray(value)) {
    return `[${value.map((item) => stableStringify(item)).join(',')}]`;
  }

  if (value && typeof value === 'object') {
    return `{${Object.keys(value)
      .sort()
      .map((key) => `${JSON.stringify(key)}:${stableStringify(value[key])}`)
      .join(',')}}`;
  }

  return JSON.stringify(value);
}

function toAudioBuffer(audioContent) {
  if (Buffer.isBuffer(audioContent)) {
    return audioContent;
  }

  if (audioContent instanceof Uint8Array) {
    return Buffer.from(audioContent);
  }

  if (typeof audioContent === 'string') {
    return Buffer.from(audioContent, 'base64');
  }

  throw new Error('Google TTS did not return audio content.');
}

function createCacheKey(payload) {
  return crypto.createHash('sha256').update(stableStringify(payload)).digest('hex');
}

function countUtf8Bytes(text) {
  return Buffer.byteLength(text, 'utf8');
}

export async function getOrCreateSpeech({
  text,
  cacheDir,
  languageCode,
  voiceName,
  audioEncoding = 'MP3',
  speakingRate = 1,
  pitch = 0,
  ssmlGender = 'NEUTRAL'
}) {
  const trimmedText = text?.trim();

  if (!trimmedText) {
    throw new Error('Text is required.');
  }

  const byteLength = countUtf8Bytes(trimmedText);

  if (byteLength > 5000) {
    throw new Error(`Text is too long for a single Google TTS request (${byteLength} bytes > 5000 bytes).`);
  }

  const requestPayload = {
    text: trimmedText,
    languageCode,
    voiceName,
    audioEncoding,
    speakingRate,
    pitch,
    ssmlGender
  };

  const cacheKey = createCacheKey(requestPayload);
  const extension = audioEncoding.toLowerCase();
  const fileName = `${cacheKey}.${extension}`;
  const filePath = path.join(cacheDir, fileName);
  const metaPath = path.join(cacheDir, `${cacheKey}.json`);

  await fs.mkdir(cacheDir, { recursive: true });

  try {
    await fs.access(filePath);
    return {
      cacheKey,
      cached: true,
      fileName,
      filePath,
      metaPath
    };
  } catch {
    // Cache miss, continue.
  }

  if (!inFlight.has(cacheKey)) {
    const work = (async () => {
      const [response] = await client.synthesizeSpeech({
        input: { text: trimmedText },
        voice: {
          languageCode,
          name: voiceName,
          ssmlGender
        },
        audioConfig: {
          audioEncoding,
          speakingRate,
          pitch
        }
      });

      const audioBuffer = toAudioBuffer(response.audioContent);

      await fs.writeFile(filePath, audioBuffer);
      await fs.writeFile(
        metaPath,
        JSON.stringify(
          {
            text: trimmedText,
            languageCode,
            voiceName,
            audioEncoding,
            speakingRate,
            pitch,
            ssmlGender,
            byteLength,
            createdAt: new Date().toISOString(),
            fileName
          },
          null,
          2
        ),
        'utf8'
      );

      return {
        cacheKey,
        cached: false,
        fileName,
        filePath,
        metaPath
      };
    })().finally(() => {
      inFlight.delete(cacheKey);
    });

    inFlight.set(cacheKey, work);
  }

  return inFlight.get(cacheKey);
}
