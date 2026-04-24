# Google TTS Cache Server

這個小專案把 Google Cloud Text-to-Speech 包成一個很簡單的快取服務：

- 第一次請求某段文字時，呼叫 Google TTS
- 生成出的音檔存到本機 `cache/`
- 同一段文字搭配同一組語音設定，之後直接回傳已存在的 MP3

這樣就不會每次按播放都重打 Google API。

## 1. 安裝

```bash
npm install
```

## 2. 設定

把 `.env.example` 複製成 `.env`，再依照你的需求調整：

```env
PORT=3000
TTS_CACHE_DIR=cache
TTS_LANGUAGE_CODE=ja-JP
TTS_VOICE_NAME=ja-JP-Neural2-B
TTS_AUDIO_ENCODING=MP3
TTS_SPEAKING_RATE=1.0
TTS_PITCH=0
```

另外你還需要讓 Google SDK 找得到金鑰：

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"
```

如果你想永久設定，也可以改用 Windows 的系統環境變數。

## 3. 啟動

```bash
npm run dev
```

啟動後可用：

- `GET /health`
- `POST /api/tts`
- `GET /cache/<fileName>`

## 4. API 用法

```bash
curl -X POST http://localhost:3000/api/tts ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"食べる\"}"
```

成功時會回傳：

```json
{
  "ok": true,
  "cached": false,
  "cacheKey": "7d2f...",
  "fileName": "7d2f....mp3",
  "audioUrl": "/cache/7d2f....mp3"
}
```

第二次送一樣的文字和語音設定時，`cached` 會變成 `true`。

## 5. 前端播放範例

```js
async function playWord(text) {
  const response = await fetch('http://localhost:3000/api/tts', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });

  const data = await response.json();
  if (!data.ok) throw new Error(data.error);

  const audio = new Audio(`http://localhost:3000${data.audioUrl}`);
  await audio.play();
}
```

## 6. 快取命名規則

檔名不是直接用文字，而是用這些資訊做 SHA-256：

- `text`
- `languageCode`
- `voiceName`
- `audioEncoding`
- `speakingRate`
- `pitch`
- `ssmlGender`

所以：

- 同字不同聲音，會是不同檔案
- 同字同設定，永遠命中同一個快取
- 檔名安全，不怕日文或特殊字元造成路徑問題

## 7. 補充

- 單次請求若超過 `5000 bytes`，API 會直接拒絕，避免撞到 Google TTS 限制
- 每個音檔旁邊會多存一份 `.json` metadata，方便你之後管理或批次清理
