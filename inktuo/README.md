# 墨拓 InkTuo（logo 外框 SVG）

**草稿，待 Sony 確認。** 依 inktuo 網站現行 header 排版轉成外框（path），不是正式 logo 檔。

| 檔案 | 用途 |
|---|---|
| `symbol.svg` | 圖示（朱紅印章、「拓」字，Ma Shan Zheng 轉外框）。12/10 版本 |
| `logo.svg` | 完整 lockup（彩色），用在白色或淺色背景。字色：墨拓 `#121212`、InkTuo `#5f5b54` |
| `logo-white.svg` | 完整 lockup（白色版），用在深色背景（網站 header 同款）。字色：墨拓 `#f2f0eb`、InkTuo `#cfccc4` |

**依據**
- 網站：`inktuo/public/index.html` 的 `.logo`：墨拓 Noto Sans TC 700 22px（body 字型 Inter 先，中文落到 Noto Sans TC）；InkTuo Inter 500 15px；圖示與字之間 gap 12px。
- 字型檔取自 Google Fonts（OFL）：Noto Sans TC（variable，wght 700）、Inter（variable，wght 500、opsz 15）。
- 文字已轉外框，不需要安裝字型。

**還沒確認**
- 彩色版的字色是依網站色票推的，不是 Sony 定稿。
- 白色版與網站 header 逐像素比對，平均差異約 7／255，肉眼一致。
- 若有正式 logo 檔，以正式檔為準，這裡的檔案會被取代。
