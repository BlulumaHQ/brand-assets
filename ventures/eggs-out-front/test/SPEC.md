# Eggs Out Front 規格

## 輸入與上限
- stand name 必填 1–60；intro 0–140；find 0–200（單行）；phone 選填。
- 付款 7 種（Cash box, Venmo, PayPal, Cash App, Zelle, Interac e-Transfer, Check），各一行說明 0–60。不產生付款連結。
- phone：只含數字、空格、( ) . -，可有開頭一個 +；數字 10–15 位；括號要成對。連結 = tel: + (+) + 純數字。
- 時間：週一到週日，closed / open-close / dawn（Dawn to dusk）。open 要兩個時間、close 必須晚於 open（不跨午夜）。
- 品項 0–40：name 1–60；price `^(\d{1,4}(\.\d{1,2})?|\.\d{1,2})$`（0–9999.99），或 Pay what you like；unit = dozen/each/lb/bunch/bag/jar/custom(1–30)；status in/soon/out；soon 可填日期（2000–2100），新增或修改時不可早於今天。

## 輸出規則
- 價格一律兩位小數 `$5.00`，以整數分儲存。`per dozen/lb/bunch/bag/jar`、`each`、自訂照打。PWYL：`Pay what you like (per dozen)`。
- 時間：`8 am`、`8:30 am`、`12 pm`(中午)、`12 am`(午夜)；區間 `8 am–6 pm`。
- 合併：週一起，相鄰且顯示字串完全相同的日子併成一段 `Mon–Fri`；只有一天寫 `Mon`；不跨週日接週一。closed 也照樣合併。
- 品項分組順序 In today、Coming soon、Sold out，組內照使用者順序；空組不出現。
- In today 標題帶日期 `In today · Dec 29, 2026`（靜態頁過幾天不會假裝是當天）。
- Coming soon 日期：date >= 下載日 → `Expected Jan 4, 2027`；date < 下載日 → 不寫日期，只留在 Coming soon，App 提醒換日期或改狀態。永遠不會自動變 In today。
- `Updated <日期>` = 產生當天的當地日期。
- 控制字元換成空格、落單的 surrogate 換成 U+FFFD、前後去空白；全部 HTML 轉義。
- 任何欄位有錯：預覽顯示要修的清單，不能下載、不能印。

## 過期提示
下載時存下整份 HTML 和日期。之後用「下載那天的日期」重建目前資料，字串不同 = 舊了；改回原樣就不提示。只是換日不算舊，另外用一行寫出下載檔的日期。

## 示範資料
每個欄位、每種付款、每天、每個品項各有 example 標記。改過就拿掉；改示範品項時價格和日期清空，要自己填；第一次改任何一天的時間，整組時間就算使用者的：其他示範日回到 closed、改的那天另一個時間清空，畫面列出哪些天是 closed；勾選/取消示範付款會清掉示範說明。示範品項不提供快速改狀態。Clear 只清還帶標記的。下載/列印時還有標記就先列出來再確認。

## 攤位牌
In today 品項（使用者順序）+ 價格 + 付款方式；一頁 Letter 或 A4；在隱藏 iframe 量高度，字級從 30pt 往下縮到放得下。

## 同分規則
沒有排序或分數；順序只由使用者決定。

## 驗收後補充
- 付款和時間每一組 dt/dd 包在自己的 div；備註和名稱同一列或正下方。
- 按鈕、勾選列 mousedown 不搶焦點，click 時先提交焦點欄位；Download/Print 在提示框上方。
- 時鐘在 2000–2100 外時，示範日期夾到範圍內。
- 另一分頁寫入時保留未按 Add 的草稿（正在編輯的品項若在那邊被改掉，表單關閉並說明）。
- 存檔壞掉時 Export 停用並寫原因；匯入與目前相同的檔會說沒有變更。
