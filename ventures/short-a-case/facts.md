# Short a Case（slug: short-a-case）

查核日期：2026-12-29。num=246。

## 一句話
- EN: Short a Case shows a kitchen lead who to order from before tonight's cutoff, how many cases of each, and how far each order is from the supplier's minimum.
- 中：今晚截單前要跟誰叫、每樣叫幾箱、離各家最低訂購額差多少。

## 很窄的客人
獨立餐廳的廚房主管：1 間店、4 到 10 家供應商，現在靠白板、紙本 order guide 和簡訊叫貨。（這是產品設定，尚未訪談任何客人。）

## 對手結論
- 抄什麼：截單前提醒（Backbar 在截單約 2 小時前提醒還沒下單的供應商）、用 par 算建議量、不要求供應商一起加入（Choco 說供應商不在平台上也能下單）。
- 避開什麼：長設定、月費高、綁約麻煩（MarketMan 評論抱怨設定花時間、客服回應慢；另有一位評論者提到取消要 60 天通知）。
- 我們哪裡不一樣：只做「今晚」這一件事，主畫面就是截單倒數、箱數和最低額差距，差一點時列出加哪 1 箱就到；不用帳號、不接 POS、不收發票、不自動送單。「對手沒有這個功能」我們沒有逐一驗證，對外不要這樣寫。

### 出處
- MarketMan 官網定價（讀過頁面）：Starter 每月 $249、Growth $299、Enterprise $449 起；智慧訂貨列在 Growth 以上。https://marketman.com/
- MarketMan 評論抱怨（Capterra，讀到的是 2026-12-14 的存檔；該頁同時寫 114 則評論 96% 正面，抱怨是少數）：https://www.capterra.com/p/136439/Marketman-Restaurant-Inventory
- MarketMan 另一份評測（金額和官網不同，可能是舊資料）：提到 $500 安裝費、小店覺得貴。https://fitsmallbusiness.com/marketman-review
- Choco：FAQ 寫餐廳免費、供應商付費，訂單會轉成供應商要的格式；該頁沒提截單和最低額。https://choco.com/us/faq
- Backbar：截單提醒功能說明 https://www.getbackbar.com/support/managing-order-cutoff-notifications ；Capterra 列價每位使用者每月 $79 起、另有免費版（2026-12-25 存檔）https://www.capterra.com/p/213971/Backbar/
- BlueCart：Capterra 列有免費版；使用者抱怨多為 2017 到 2018 年（資料輸入慢、重複、系統慢）。https://www.capterra.com/p/150106/BlueCart/
- 截單與最低訂購額的一般定義（Local Line 說明頁）：最低額按供應商以金額計；過了截單就順延到下一次配送。https://support.localline.ca/kb/buyers/placing-orders/order-minimums-and-cutoffs

## 查名結果（2026-12-29）
**Short a Case：採用。** 這是初步查名，不是商標律師檢索。
- 查了："Short a Case" app OR restaurant ordering company；"Short a Case" app（一般和加強搜尋）；"Short a Case" company；"Short Case"/"ShortCase" restaurant inventory ordering software；"a case short" + Facebook；限定 apps.apple.com、play.google.com、facebook.com 搜 Short a Case ordering；case 類叫貨 app。
- 同名同類：搜尋結果裡沒看到。
- 最接近的：Google Play 的「Short Case」（日本遊戲類 app）和「Short Cases in Medicine」（醫學考試教材）；App Store 的「Short Order」（LOKE 做的餐飲會員點餐 app，顧客端，不是後廚叫貨）https://apps.apple.com/us/app/short-order/id1607448445 。
- 未查：App Store / Google Play 站內搜尋（本環境網路擋住）、網域 shortacase.com 是否可註冊、USPTO / CIPO 商標資料庫、Facebook 站內搜尋。
- 第一個候選就沒撞名，Caselow、Tenpm Truck、Parfull、Walkincount 沒有再查。
- 和 /home/claude/factory/taken.txt 既有名稱沒有重複（清單裡列給本組自用的那一列除外）。

## 產品真的能做的事（和 app 一致）
- 供應商：名稱、每週哪幾天可下單、每天的截單時間（可標「過午夜」，算下單日隔天凌晨）、送貨是下單日後第 0 到 6 天、最低訂購額（可 0）、聯絡備註。
- 品項：名稱、供應商、叫貨單位（case / bag / box / each）、一單位含多少計數單位、par、忙日 par（有 Busy week 開關）、單價、存放位置、清點表上的順序。
- 清點：依存放位置打現有量（可小數）；空白代表還沒數，和 0 不同；每筆顯示何時數的，超過 24 小時標舊。
- 建議量：不足 par 時無條件進位到整箱；可手動改，標 changed by hand，可還原。
- 手改的數量只算當次：過了截單回到建議值，那一行寫「You had set N for the last order」並有「Use N again」。
- Tonight：按下一個截單排序；剩多久、送貨日、箱數、金額、最低額差多少；差額時列出最便宜的最多 3 個「加 1 就到」的品項，沒有單一品項夠就只說還差多少（還沒數的品項不列入建議）；沒數的品項另外列出。
- 截單時間到了畫面自己換下一次（游標停在數量格也一樣，打到一半的字保留）。
- 漏掉截單會顯示「missed the 星期 日期 cutoff at 時間」，直到按「I have dealt with it」、標記送出，或下一次截單過去。
- Preview order：純文字訂單，複製後按 Mark as sent；送出的單凍結，可 Undo、可看最近 60 張；標送出後該供應商的清點歸零。
- 到貨核對：每行填收到幾箱，列出短缺；輸入無效值會保留原本存的數字。
- 已送出、還沒核對到貨的數量，下一張單上會寫「already on the way, due 日期」，並寫明沒有扣掉；過了到貨日 7 天內仍未核對也會提醒。
- Preview 開著時過了截單會提示，並改算下一次截單和送貨日；若其實有趕上，要自己按「I sent it before the cutoff」。
- 游標在數量格裡過了截單，格子改顯示新一輪的建議值；還沒存的半截字會留著並標明屬於上一輪，不會存進新一輪。
- 清掉示範後，保留下來仍是虛構的欄位（供應商名、最低額、下單日、備註、價格、par、包裝量）會標出來請使用者檢查；沒改過的示範清點數清空。
- 列印清點表和今晚的單（寫明是否用 Busy week pars、印了哪些供應商、哪些沒印）。
- 最低額和價格最多兩位小數，超過會報錯。匯出 / 匯入 JSON 備份。資料只存在這台裝置。
- 打開就有示範廚房（4 家虛構供應商、16 樣），最近一家約 2 小時後截單、差 $3.50。

## 不能做的事
- 不接供應商系統、不自動送出、不寄簡訊或 email。
- 不會主動推播提醒（頁面沒開就不會通知）。
- 不同裝置、不同人之間不同步。
- 不讀發票、不接 POS、不算食材成本或損耗。
- 價格要自己輸入和更新；金額不含稅、運費、押金。
- 不處理假日改配送、單次改截單時間；每家每個星期幾只能有一個截單。
- 最低額只支援金額，不支援「最少幾箱」。
- 時間用這台裝置的時區。

## 設計班可用事實

### 7 篇貼文
1. 新 logo 亮相：Short a Case，早期測試、測試期間免費使用。（我們自己的產品）
2. 免費有用：截單和最低訂購額是兩件事，趕上時間但金額不夠也要處理；每家寫下「幾點前、哪天到、最低多少」三個數字。出處 https://support.localline.ca/kb/buyers/placing-orders/order-minimums-and-cutoffs
3. 免費有用：清點表上「沒數」留空、「沒有了」寫 0，兩個不要混。（我們自己的產品規則，也是一般做法建議，沒有外部出處）
4. 免費有用：箱數算法，par 減現有，除以一箱的量，無條件進位。例：par 14 罐、現有 5、一箱 6，叫 2 箱。（我們自己的產品測試）
5. 真實製作故事：我們測示範資料時發現，半夜 00:29 打開，最近的截單在 8 個半小時後，看不出急迫；改成任何時間打開都約 2 小時後截單。（我們自己的產品測試）
6. 產品畫面：示範的 Harbor Produce (example)，$176.50，差最低額 $3.50，下面列出加 1 箱香菜 $18.00 就到。畫面上要標明是示範。（我們自己的產品）
7. 邀請試用：打開就有示範，不用帳號；清掉示範換成自己的供應商，跑一次今晚的單，告訴我們缺什麼。（我們自己的產品）

### 網站痛點（產品假設，尚未訪談驗證）
- 各家截單時間和配送日不同，靠記憶和白板。
- 叫完才發現沒到最低額，或隔天才發現漏叫。
- 沒數到的品項被當成不用叫。

### 和現有做法的差別
- 白板和紙本：不會倒數、不會加總金額；這裡會。紙還是可以用（能印清點表和訂單）。
- 簡訊叫貨：照舊用簡訊，只是內容先整理好再複製。
- 大型庫存系統：MarketMan 官網列價每月 $249 起（https://marketman.com/），功能範圍大很多；我們只做叫貨這一步。

### 常見問題
1. Does it send the order to my supplier? No. You copy the text and send it your usual way, then mark it sent.（我們自己的產品）
2. Where is my data? In this browser on this device. Export a backup file to keep a copy or move it.（我們自己的產品）
3. What if a cutoff is after midnight? Tick "Cutoff is after midnight". It still belongs to the order day.（我們自己的產品）
4. What happens to items I did not count? They are listed as not counted and left out of the order. They are never treated as zero.（我們自己的產品）
5. Does it cost anything? It is free to use while we test.（我們自己的產品）

## 出處核對 2026-12-29
- 核對：掛網址的事實 10 條（以一行或一列計；用 WebFetch 讀原頁，工具回的是網頁摘要與短引文，部分是快取副本）。
- 改了：2 句。MarketMan 抱怨：「上手支援不足」改「客服回應慢」，「取消要 60 天通知」註明只有一位評論者提到（在對手結論段，出處是下面的 Capterra 頁）；Backbar 價格補上「每位使用者」。
- 未核對：無。
