import base64
import hashlib
import json
import os
import pathlib
import urllib.error
import urllib.parse
import urllib.request
import wave
from http import HTTPStatus

from flask import Flask, Response, jsonify, request


BASE_DIR = pathlib.Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _load_dotenv():
    dotenv_path = BASE_DIR / ".env"
    if not dotenv_path.exists():
        return
    for line in dotenv_path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY", "")).strip()
GEMINI_TTS_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts").strip()
GEMINI_TTS_MODEL_FALLBACK = os.environ.get("GEMINI_TTS_MODEL_FALLBACK", "gemini-2.5-pro-preview-tts").strip()
GEMINI_TTS_VOICE = os.environ.get("GEMINI_TTS_VOICE", "Kore").strip()
GEMINI_TTS_STYLE = os.environ.get("GEMINI_TTS_STYLE", "Speak clearly and naturally in Japanese.").strip()
ALLOWED_ORIGINS = {
    value.strip()
    for value in os.environ.get("ALLOWED_ORIGINS", "http://127.0.0.1:8080,http://localhost:8080").split(",")
    if value.strip()
}
ALLOW_ALL_ORIGINS = "*" in ALLOWED_ORIGINS

app = Flask(__name__)


def _cors_headers():
    origin = request.headers.get("Origin", "")
    if ALLOW_ALL_ORIGINS:
        return {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"
        }
    if origin and origin in ALLOWED_ORIGINS:
        return {
            "Access-Control-Allow-Origin": origin,
            "Vary": "Origin",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"
        }
    return {}


def _json_error(message, status=HTTPStatus.BAD_REQUEST):
    response = jsonify({"error": message})
    response.status_code = status
    for key, value in _cors_headers().items():
        response.headers[key] = value
    return response


def _wav_path(cache_key: str) -> pathlib.Path:
    return CACHE_DIR / f"{cache_key}.wav"


def _meta_path(cache_key: str) -> pathlib.Path:
    return CACHE_DIR / f"{cache_key}.json"


def _cache_key(text: str, voice: str, style: str, slow: bool) -> str:
    payload = json.dumps(
        {
            "text": text,
            "voice": voice,
            "style": style,
            "slow": slow,
            "model": GEMINI_TTS_MODEL
        },
        ensure_ascii=False,
        sort_keys=True
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _model_sequence() -> list[str]:
    sequence: list[str] = []
    for model_name in (GEMINI_TTS_MODEL, GEMINI_TTS_MODEL_FALLBACK):
        if model_name and model_name not in sequence:
            sequence.append(model_name)
    return sequence


def _pcm_to_wav_bytes(pcm_bytes: bytes) -> bytes:
    temp_path = CACHE_DIR / "_temp.wav"
    with wave.open(str(temp_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(24000)
        wav_file.writeframes(pcm_bytes)
    wav_bytes = temp_path.read_bytes()
    temp_path.unlink(missing_ok=True)
    return wav_bytes


def _build_prompt(text: str, style: str, slow: bool) -> str:
    speed_instruction = "Speak at a slower learning pace." if slow else "Speak at a normal study pace."
    return f"{style} {speed_instruction} Say exactly this Japanese text:\n{text}"


def _call_gemini_tts(text: str, voice: str, style: str, slow: bool, model_name: str) -> bytes:
    if not GEMINI_API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY.")

    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{urllib.parse.quote(model_name)}:generateContent"
    )
    body = {
        "contents": [
            {
                "parts": [
                    {
                        "text": _build_prompt(text, style, slow)
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice
                    }
                }
            }
        }
    }

    request_body = json.dumps(body).encode("utf-8")
    api_request = urllib.request.Request(
        endpoint,
        data=request_body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": GEMINI_API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(api_request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API error: {details}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Gemini connection error: {error}") from error

    try:
        encoded_audio = payload["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError(f"Unexpected Gemini TTS response: {payload}") from error

    pcm_bytes = base64.b64decode(encoded_audio)
    return _pcm_to_wav_bytes(pcm_bytes)


def _serve_wav(wav_bytes: bytes):
    response = Response(wav_bytes, mimetype="audio/wav")
    response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    for key, value in _cors_headers().items():
        response.headers[key] = value
    return response


def _generate_with_model_rotation(text: str, voice: str, style: str, slow: bool) -> tuple[bytes, str]:
    errors: list[str] = []
    for model_name in _model_sequence():
        try:
            return _call_gemini_tts(text, voice, style, slow, model_name), model_name
        except RuntimeError as error:
            errors.append(f"{model_name}: {error}")
    raise RuntimeError("All Gemini TTS models failed. " + " | ".join(errors))


@app.after_request
def _append_cors_headers(response):
    for key, value in _cors_headers().items():
        response.headers[key] = value
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify(
        {
            "ok": True,
            "hasGeminiKey": bool(GEMINI_API_KEY),
            "cacheFiles": len(list(CACHE_DIR.glob("*.wav"))),
            "models": _model_sequence(),
            "defaultVoice": GEMINI_TTS_VOICE
        }
    )


@app.route("/api/tts", methods=["GET", "OPTIONS"])
def tts():
    if request.method == "OPTIONS":
        return ("", HTTPStatus.NO_CONTENT, _cors_headers())

    text = request.args.get("text", "").strip()
    voice = request.args.get("voice", GEMINI_TTS_VOICE).strip() or GEMINI_TTS_VOICE
    style = request.args.get("style", GEMINI_TTS_STYLE).strip() or GEMINI_TTS_STYLE
    slow = request.args.get("slow", "false").lower() in {"1", "true", "yes", "on"}

    if not text:
        return _json_error("Missing text.")
    if len(text) > 500:
        return _json_error("Text is too long.", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)

    for model_name in _model_sequence():
        cache_key = _cache_key(text, voice, style, slow) + "-" + hashlib.sha1(model_name.encode("utf-8")).hexdigest()[:8]
        wav_path = _wav_path(cache_key)
        meta_path = _meta_path(cache_key)

        if wav_path.exists():
            response = _serve_wav(wav_path.read_bytes())
            response.headers["X-TTS-Model"] = model_name
            response.headers["X-TTS-Cache"] = "HIT"
            return response

    try:
        wav_bytes, selected_model = _generate_with_model_rotation(text, voice, style, slow)
    except RuntimeError as error:
        return _json_error(str(error), HTTPStatus.BAD_GATEWAY)

    cache_key = _cache_key(text, voice, style, slow) + "-" + hashlib.sha1(selected_model.encode("utf-8")).hexdigest()[:8]
    wav_path = _wav_path(cache_key)
    meta_path = _meta_path(cache_key)
    wav_path.write_bytes(wav_bytes)
    meta_path.write_text(
        json.dumps(
            {
                "text": text,
                "voice": voice,
                "style": style,
                "slow": slow,
                "model": selected_model
            },
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )
    response = _serve_wav(wav_bytes)
    response.headers["X-TTS-Model"] = selected_model
    response.headers["X-TTS-Cache"] = "MISS"
    return response


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8787"))
    app.run(host=host, port=port, debug=False)
