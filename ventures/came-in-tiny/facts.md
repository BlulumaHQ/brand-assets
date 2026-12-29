# Came in Tiny 事實與查證（查閱日 2026-12-29；引文由網頁讀取工具擷取）

## 1 對手
| 名稱 | 價格 | 做什麼／限制（原句） | 網址 |
|---|---|---|---|
| Maker Growth Hub SVG Resizer | 免費 | "This one costs nothing. No account, no limits, no watermark." / "Nothing is uploaded. It runs in your browser, so your files never leave your machine." 另有改插槽厚度、kerf | https://makergrowthhub.com/tools/svg-resizer |
| PicSvg Resize | 頁面沒列價格 | "Everything happens in your browser: your file is never uploaded." / "trims the empty space around your drawing and writes the size you want directly in the file." 支援 px、mm、cm、in、pt；頁面沒寫限制 | https://picsvg.com/resize-svg.php |
| SVGLab Resize | 免費 | "Yes. This SVG resize tool is free to use, with no account required." / "viewBox is added if missing: a file with no viewBox gets one derived from its original width and height"；沒寫單位與限制 | https://svglab.app/resize-svg |
| Diynify Cricut Mat Size Checker | 頁面沒列價格 | 檢查尺寸放不放得進墊板；結果自稱 "planning estimates"；頁面沒提 DPI | https://diynify.com/free-cricut-mat-size-checker-for-svg-projects/ |

抱怨（使用者遇到的問題，不是針對上列工具；針對上列工具的抱怨：查無）：
- "when I export my files they appear much smaller then the original size." https://community.adobe.com/questions-652/my-svg-is-small-813636
- "opened it in Cricut Design Space… and it was completely the wrong size." / "Not a little off—way off." https://www.artgraphicsstudio.net/post/why-my-svg-size-kept-changing-in-cricut-and-how-i-finally-fixed-it

三行結論：
- 學：瀏覽器內處理、免帳號、可裁掉空白、直接把吋寫進檔案，這些已是常見做法。
- 避：只給改寬高、不說目前會是幾吋；宣稱某軟體一定用幾 dpi。
- 不同：先並列 96 與 72 兩種吋數、可選對畫布或對圖形、列出拿掉的危險內容與切割前提醒。各對手頁面沒有逐項實測，不宣稱他們沒有這些功能。

### 72 / 96 查證
| 軟體 | 結果 | 原句 | 來源 |
|---|---|---|---|
| CSS 規格 | 1in = 96px | "1in = 2.54cm = 96px" | https://www.w3.org/tr/css-values-3/ |
| Inkscape（官方） | 0.92 起 90 改 96 | "The default resolution was changed from 90dpi to 96dpi, to match the CSS standard." | https://wiki.inkscape.org/wiki/Release_notes/0.92 |
| Silhouette Studio（官方客服文） | 72（此句放在該頁 DXF 尺寸段落） | "SVG files need to be at the default rate of 72 DPI to retain their size." | https://silhouetteamerica.freshdesk.com/support/solutions/articles/35000276938-importing-and-exporting-troubleshooting |
| Cricut Design Space（官方） | 查無 | 上傳說明頁沒有 DPI 數字 | https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space |
| Illustrator（Adobe 官方文件查無；以下是社群） | 社群說法為 72 | "Illustrator assumes that things are 72 ppi. But some devices convert measurements by assuming it's 96 ppi."（Monika Gause） | https://community.adobe.com/questions-652/my-svg-is-small-813636 |
| Illustrator（使用者功能許願） | 同上 | "When using Save As... SVG, Illustrator sets the bounding box pixel dimensions in the SVG header using 72 pixels per inch." | https://illustrator.uservoice.com/forums/333657-illustrator-feature-requests/suggestions/35920162-provide-svg-output-scaling-option-with-96-ppi-def |

畫面只說 "Some programs read it at 72, some at 96."，不點名。

## 2 查名
- Came in Tiny：搜過 "Came in Tiny" company、app OR company cutting machine SVG、app App Store Google Play Facebook、came in tiny SVG Cricut、Tiny SVG resize tool、Tiny cut files shop。沒看到同名產品或公司。相近：TinySVG（SVG 壓縮工具，https://tinytools.itch.io/tinysvg/purchase ，搜尋結果所見，未打開）、TinyLittle（App Store，搜尋結果所見，未打開）。名稱整體不同，採用。
- 網域、社群帳號、商標資料庫：未查。其餘四個候選：未查（第一個可用就停）。
- 這是初步查名，不是商標律師檢索。
- slug：came-in-tiny

## 3 產品做什麼、給誰、規則和限制
給在家用切割機做貼紙、熱轉印，以及賣 SVG 檔的人。打開或貼上 SVG，看目前幾吋，改成要的寬或高（in/cm，0.1–120 in），下載。可選對畫布或對圖形本身；另有 72／96 per inch 無單位版本。最大 5 MB。完整規則見 test/SPEC.md。檔案只在瀏覽器處理。與任何切割機或軟體廠商無關。

## 4 貼文和網站可用事實
- "1in = 2.54cm = 96px"（CSS 規格）https://www.w3.org/tr/css-values-3/
- "The default resolution was changed from 90dpi to 96dpi, to match the CSS standard." https://wiki.inkscape.org/wiki/Release_notes/0.92
- "SVG files need to be at the default rate of 72 DPI to retain their size."（Silhouette 客服文）https://silhouetteamerica.freshdesk.com/support/solutions/articles/35000276938-importing-and-exporting-troubleshooting
- "SVGs are restricted to 5000 paths; more than 5000 will cause an upload error to occur."（Cricut 說明）https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space
- Cricut 說明頁把漸層／圖樣填色、clipping path、未轉外框的文字、連結圖片、內嵌非支援圖片列為不支援（此句是摘述，非原文）https://help.cricut.com/hc/en-us/articles/360009553213-Image-uploads-unsupported-items
- 同一個沒有實際單位、寬 288 的檔，每吋 96 是 3 in，每吋 72 是 4 in（產品本身的功能，示範葉子）。
- 檔案在瀏覽器內處理，不上傳（產品本身的功能）。
- 下載檔會拿掉 script、事件屬性、foreignObject、外部連結，並列給使用者看（產品本身的功能）。
- 圖形外框量測誤差約長邊 0.1%（產品本身的功能，自測）。

- <style> 設了寬高的檔，下載會在根節點加一行 inline 樣式蓋過它（產品本身的功能）。
- 一邊是實際單位、一邊是純數字的檔，72 版和 96 版的長寬比不同，畫面兩個都列（產品本身的功能）。

## 5 沒做、沒測
- 沒在 Cricut Design Space、Silhouette Studio、Illustrator、Inkscape 實際匯入下載檔。
- 只用 Chromium 測；Safari、Firefox、實體手機未測。
- 沒檢查 5000 paths 上限（不在本次範圍）。
- 裁到圖形的超界檢查只看前 3000 個圖形；被裁切／遮罩的圖形也可能被列入提醒。
- 有 non-scaling-stroke、或 CSS 用 % 定圖形尺寸時，不開放裁到圖形。
- <style> 只懂 tag、.class、tag.class、#id；其他會提示不確定。
- 圖形內有 % 尺寸時不開放「裁到圖形」。em/ex 寬高視為沒有。
- 圖形離畫布非常遠（超出約 13 個畫布寬）且畫布附近也有圖形時，遠的那塊可能量不到。
- 含文字的圖形外框依這台裝置的字型。
- 比對圖片用 librsvg，沒有用切割軟體的算圖引擎。

### 最後一輪修正
開檔時的細線檢查改成有 1.2 秒和 3000 個圖形的上限，超過會寫 could not check。文字不列入裁切提醒，很淡的文字被裁掉不會提醒。旋轉過的 use 圖形偶爾會多報。單條 20 萬段的 path 超過 60 秒打不開。
