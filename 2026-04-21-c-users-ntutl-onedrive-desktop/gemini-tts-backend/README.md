# Gemini TTS Backend

這個小後端負責：

- 用 `GEMINI_API_KEY` 呼叫 Gemini TTS
- 把同一句文字產出的音檔快取成 `.wav`
- 讓 GitHub Pages 前端和本機頁面共用同一份音檔

## 安裝

```powershell
cd gemini-tts-backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 啟動

先設定環境變數，至少要有：

```env
GEMINI_API_KEY=...
GEMINI_TTS_MODEL=gemini-2.5-flash-preview-tts
GEMINI_TTS_MODEL_FALLBACK=gemini-2.5-pro-preview-tts
```

然後執行：

```powershell
python app.py
```

預設網址：

```text
http://127.0.0.1:8787
```

## 測試

健康檢查：

```text
http://127.0.0.1:8787/health
```

語音 API：

```text
http://127.0.0.1:8787/api/tts?text=食べる
```

## 快取

音檔會存在：

```text
gemini-tts-backend/cache
```

相同文字、voice、slow 模式會直接命中快取，不會重打 Gemini。

如果主模型失敗，後端會自動改試 fallback 模型；兩個都失敗時，前端才會退回瀏覽器語音。
