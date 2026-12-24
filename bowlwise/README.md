# 碗算 BowlWise（logo 外框 SVG）

**草稿，待 Sony 確認。** 依 bowlwise 網站現行 header 排版轉成外框（path），不是正式 logo 檔。

| 檔案 | 用途 |
|---|---|
| `symbol.svg` | 圖示（碗＋黃色太陽弧）。已是外框，12/10 版本 |
| `logo.svg` | 完整 lockup（彩色），用在白色或淺色背景。字色：碗算 `#1f4e8c`、BowlWise `#14213a` |
| `logo-white.svg` | 完整 lockup（白色版），用在深色背景（網站 header 同款）。字色：白，BowlWise 不透明度 0.85 |

**依據**
- 網站：`bowlwise/public/index.html` 的 `.logo`：碗算 LXGW WenKai TC 700 26px；BowlWise Inter 600 15px；圖示與字之間 gap 12px。
- 字型檔取自 Google Fonts（OFL）：LXGW WenKai TC Bold、Inter（variable，wght 600、opsz 15）。
- 文字已轉外框，不需要安裝字型。圖示 viewBox 64，lockup 內以 48px 高顯示時與網站一致。

**還沒確認**
- 彩色版的字色是依網站色票推的，不是 Sony 定稿。
- 白色版與網站 header 逐像素比對，平均差異約 4–6／255，肉眼一致。
- 若有正式 logo 檔，以正式檔為準，這裡的檔案會被取代。
