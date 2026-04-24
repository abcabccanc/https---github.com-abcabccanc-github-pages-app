# GitHub Pages + Render 部署流程

## 目標

- `GitHub Pages` 放前端
- `Render` 放 Gemini TTS 後端
- `Supabase` 放登入和單字資料

## 1. 推上 GitHub

至少要把這些放進 repo：

- `github-pages-app/`
- `gemini-tts-backend/`
- `render.yaml`

## 2. 先部署 Render

1. 登入 [Render](https://render.com/)
2. `New +`
3. 選 `Blueprint`
4. 選你的 GitHub repo
5. Render 會讀 `render.yaml`

### 要填的環境變數

- `GEMINI_API_KEY`
- `ALLOWED_ORIGINS`

`ALLOWED_ORIGINS` 先填：

```text
http://127.0.0.1:8080,https://你的帳號.github.io
```

部署完成後你會拿到像這樣的網址：

```text
https://japanese-study-gemini-tts.onrender.com
```

先測：

- `/health`
- `/api/tts?text=食べる`

## 3. 改前端設定

打開：

- `github-pages-app/config.js`

把：

```js
geminiTtsBaseUrl: "http://127.0.0.1:8787"
```

改成你的 Render 網址，例如：

```js
geminiTtsBaseUrl: "https://japanese-study-gemini-tts.onrender.com"
```

## 4. 開 GitHub Pages

如果你的 Pages 可以選資料夾：
- 選 branch `main`
- 選資料夾 `github-pages-app`

如果你的 Pages 只能選 `/root`：
- 就把 `github-pages-app` 裡的前端檔案搬到 repo 根目錄
- 或另外開一個只放前端的 repo

## 5. 最後再更新 Render 的 CORS

等 GitHub Pages 網址出來後，把 Render 的：

```text
ALLOWED_ORIGINS
```

更新成：

```text
https://你的帳號.github.io
```

如果你還想保留本機測試，就寫成：

```text
http://127.0.0.1:8080,https://你的帳號.github.io
```

## 6. 注意

- Render 免費方案可能休眠，第一次播音會比較慢
- 現在的快取是存在 Render 容器本地磁碟，不是 Supabase
- 如果容器重建，快取可能會重算
