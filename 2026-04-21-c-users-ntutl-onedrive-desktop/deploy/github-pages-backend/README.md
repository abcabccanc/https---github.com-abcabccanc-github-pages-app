# GitHub Pages + Small Backend + Google TTS

## Goal

Keep the current app features mostly intact while splitting deployment into:

- `GitHub Pages` for the static frontend
- a small `Python backend` for API routes and Google TTS

## Current code changes already made

- Frontend now supports a configurable API base URL via `webapp/config.js`
- Frontend audio now tries `/api/tts` first, then falls back to browser speech
- Every 3rd playback switches to a slower speaking rate
- Backend now exposes `/api/tts`
- Backend CORS can be expanded with environment variables

## Frontend deployment

Deploy the contents of your study project's `webapp` folder to GitHub Pages.

Before uploading, edit:

- `webapp/config.js`

Set:

```js
window.APP_CONFIG = {
  apiBaseUrl: "https://YOUR-BACKEND.example.com",
};
```

## Backend deployment

Deploy the Python backend separately to a Python host such as Railway, Fly.io, or Render.

Required environment variables:

```env
GOOGLE_API_KEY=...
GOOGLE_CLOUD_TTS_API_KEY=...
GOOGLE_CLOUD_TTS_VOICE=ja-JP-Neural2-B
ALLOWED_ORIGINS=https://YOURNAME.github.io
ALLOWED_HOSTS=YOUR-BACKEND.example.com
```

Notes:

- `GOOGLE_CLOUD_TTS_API_KEY` is preferred for `/api/tts`
- `GOOGLE_API_KEY` is still used for Gemini autofill if you keep that feature
- `ALLOWED_ORIGINS` can be a comma-separated list
- If your backend host changes, update `webapp/config.js`

## What stays on the backend

- `/api/cards`
- `/api/review`
- `/api/stats`
- `/api/add`
- `/api/delete`
- `/api/review/result`
- `/api/autofill`
- `/api/tts`

## What goes on GitHub Pages

- `index.html`
- `config.js`
- all CSS/JS inside the static frontend

## Recommendation

For the first deployment:

1. Get the backend running on a Python host
2. Verify `https://backend-host/api/stats`
3. Set `webapp/config.js`
4. Publish `webapp` to GitHub Pages
5. Test the site from mobile
