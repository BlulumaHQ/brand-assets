# Came in Tiny 規則（先寫規格，再寫程式）

## 輸入
- .svg 檔或貼上原始碼，最大 5,242,880 bytes。
- 拒絕並說明：空檔、gzip(.svgz)、PNG/JPG/GIF/PDF/ZIP 改名、解析錯誤/截斷、根節點不是 SVG。
- UTF-8（含 BOM）、UTF-16 LE/BE 可開；下載一律 UTF-8。
- DOCTYPE：只展開內部、純文字的 ENTITY；外部/參數/巢狀/含 "<" 的 ENTITY 若有被引用就拒絕開啟並說明。DOCTYPE 本身不輸出。

## 清掉（逐項列給使用者看）
script、foreignObject、iframe/embed/object/audio/video/handler/listener、XHTML 元素、on* 屬性、改 href/on* 的動畫、
非 # 且非內嵌點陣圖(data:image/png|jpeg|gif|webp|bmp)的 href、CSS 外部 url()、@import、image-set、xml:base、xml-stylesheet。

## 目前大小
- 單位：無/px 依 D（96 或 72）；in=1、cm=1/2.54、mm=1/25.4、pt=1/72、pc=1/6（吋）。
- 只有寬高都是實際單位時才只有一個答案。
- width/height 都可讀（>0）：用它們。只有一個且有 viewBox：另一邊照 viewBox 比例、同單位。
- 其他情況有 viewBox：viewBox 寬高當 px。什麼都沒有：看不出來，只能用圖形外框。
- % em ex、0、負數、非數字 = 沒有。viewBox 要剛好 4 個數（空白或逗號），寬高 >0，名稱大小寫要正確。
- 比例不一致（>0.1%）：說明 meet/slice/none 的後果；輸出保留 preserveAspectRatio，寬高等比例縮放。

## 改大小
- 寬或高，in 0.1–120、cm 0.254–304.8；空白/非數字/負數/超出範圍 = 錯誤，不下載。另一邊 < 0.001 in 拒絕。
- 吋數寫到小數 6 位。寬高其一是目標值，另一邊 = 目標 × 原畫布比例（混用單位時比例用 96 算）。
- canvas 模式：viewBox 原字串保留；沒有就補 0 0 w h（96 的 px）。
- artwork 模式：viewBox = 量到的圖形外框；內容有 % 尺寸時不開放。
- 72/96 px 版：width/height = 吋 × 72 或 96，不帶單位。
- 輸出重開一次，吋數與目標差 <= 0.001，否則不下載。

## 圖形外框
清洗後的 SVG 用 <img blob> 畫到 canvas 掃 alpha。先掃畫布加 viewBox 的 3 倍與 27 倍範圍（碰邊再擴到 243 倍），最後只掃外框、長邊 2000px。
誤差約為圖形長邊的 0.1%（每邊約 1 個掃描像素）。白色也算圖形；完全透明不算。

## 清單
只算實際會畫出來的（<defs> 沒被用到的不算；<use> 算引用的）。text、image（沒有 href 的不算）、只有線沒填色、漸層/圖樣/濾鏡/遮罩/裁切、隱藏、不同填色數。
<style> 只處理 tag、.class、tag.class、#id 選擇器；其他選擇器就說不確定。

## 儲存
localStorage "came-in-tiny-v1"：presets（最多 30，名稱 1–40）、recent（最多 10：檔名、吋寬高、單位是否確定、當地日期）。不存內容。
壞資料不覆蓋。每次寫入前重讀（兩分頁）。改資料動作 0.6 秒鎖。

## 同分/邊界
寬高相同時任一邊填同值結果相同。剛好 0.1 與 120 可收。剛好 5 MB 可收。

## 驗收修正
- CSS 用小型 tokenizer（註解、字串與跳脫、url()、@ 規則）；@import 整句拿掉。
- 內嵌 data:image/svg+xml 拿掉並照實列為 "embedded SVG picture removed"，清單也報。
- 裁到圖形：在 sandbox（無 script）iframe 用路徑取點／getBBox 找出超出裁切框的圖形並報數量；有圖形但掃不到也要說。
- 有 non-scaling-stroke：不開放裁切。CSS 裡圖形尺寸用 %：不開放裁切。
- <style> 有設 width/height：在根節點加 inline !important 蓋掉並告知；下載、預覽、量測一致。
- 混用單位（一邊實際單位一邊 px/無）：吋版與 96 版用 96 的形狀，72 版用 72 的形狀，畫面列出兩個尺寸。
- 裝置年份不在 2000–2100：不寫入檔案紀錄並告知。
