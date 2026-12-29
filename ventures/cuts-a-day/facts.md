# Cuts a Day

## 一句話
- 中：打算開第一間理髮店的租椅理髮師，算出新店每天要剪幾個頭才付得起帳單、幾個才拿得到跟現在一樣多，再印一頁 12 個月現金表。
- EN: For a barber renting a chair who wants a first shop: how many cuts a day cover the bills, how many keep your current pay, and a one-page 12-month cash table.

## 很窄的客人
現在在別人店裡租椅子、想開自己第一間 1 到 4 張椅子小店的理髮師（北美）。

## 對手結論
- 抄：打開就能用、不用註冊、資料留在瀏覽器、把公式講清楚（StartBusinessByState、ChairScale 這樣做）。
- 避開：訂閱制的整套商業計畫軟體。GetApp 整理的 LivePlan 使用者抱怨是只用一次卻要月費、漲價。
- 不一樣：只回答理髮師開店這一件事，用「每天幾個頭」回答，同一頁帶爬坡、出租椅子和 12 個月現金表。

出處（查於 2026-12-29）：
- StartBusinessByState 租椅 vs 開店計算機：免費、輸入月營收等、比較業主現金，頁面自己說沒有算爬坡期和季節。https://startbusinessbystate.com/salon-booth-rental-vs-ownership-calculator/
- ChairScale 理髮師收入計算機：免費，輸入價格、每天客人數等算收入；該頁沒有租椅 vs 開店或損益兩平。https://chairscale.com/tools/barber-income-calculator
- LivePlan：GetApp 頁面列 Standard 每月 20 美元、Premium 40 美元，以及上述抱怨（經網頁摘要工具讀取，引用價格前請再核對原頁）。https://www.getapp.com/sales-software/a/liveplan/pricing/
- SCORE 12 個月現金流範本：空白範本，要自己填每月數字。https://www.score.org/resource/template/12-month-cash-flow-statement（未核對原文：工具只回摘要，頁面沒明寫「要自己填每月數字」）
- 沒查到理髮師本人針對這類計算工具的抱怨。

## 查名（2026-12-29）
這是初步查名，不是商標律師檢索。
- 選用：Cuts a Day（slug：cuts-a-day）。
- 查過的字串："Cuts a Day" barber app OR company；"Cuts a Day" app barbershop calculator；"Cuts a Day" company OR barbershop facebook；"Cuts Per Day" barber app Google Play；"Daily Cuts" barber app income tracker；"Cuts a Day" trademark haircut software；barber calculator app "cuts" per day goal income；"Day Cuts" OR "CutsADay" barber shop app。
- 結果：搜尋結果裡沒有看到叫 Cuts a Day 的 app、公司或同類產品。
- 最接近的：theCut（理髮師預約 app，https://apps.apple.com/US/app/id1101408626 ）；Justia 上有 CUTCULATOR 商標紀錄（只看到搜尋摘要，狀態未查，https://trademark.justia.com/862/42/cutculator-86242929.html ）。兩者名稱不同，但都在理髮類且含 cut。（未核對原文：網址轉到 trademarks.justia.com，抓取需要權限、沒有人回應；只看過搜尋摘要）
- App Store、Google Play、Facebook 只透過網路搜尋查，沒有進商店或 Facebook 站內搜尋。USPTO、CIPO 資料庫直接查詢：未查。網域：未查。
- 其他候選（Barepole、Own Pole、Shopward、Chairbreak）：第一個已通過，Shopward、Chairbreak 未查；Barepole、Own Pole 各搜了一次，沒看到同名產品。

## 產品真的能做的事（跟 app.html 一致）
- 輸入現在的週椅租、每週剪數、價格、小費、耗材，看現在每週和每月留下多少（稅前）。
- 輸入新店每月費用（房租、NNN/CAM、水電網路、保險、軟體、貸款還款、最多 8 行自訂）、刷卡費 %、每週營業天數、可改的新價格和小費。
- 第一屏顯示「每天幾個頭付得起帳單」「每天幾個頭拿得到跟現在一樣多」，向上取整，並列進位前的值（兩位小數四捨五入；會看似矛盾時寫 just over N）。現在是倒貼時不顯示第二個數字，改說明現在每週、每月倒貼多少。
- 出租椅子：張數、週租、從第幾個月起（空白算第 1 個月）；另列出租時的兩個數字。
- 開店前花費、手上現金、貸款金額；第 1 到 3 個月爬坡（預設 60/75/90，可改，是假設不是行業數據）。每月領用空白算 $0，畫面和列印會寫明。
- 12 個月現金表，標出月底現金最低的月份，低於 0 時顯示差多少。
- 列印一頁 Letter：假設清單、12 個月表、兩個主答案、Prepared by。
- 最多 6 個情境並排比較（兩個主答案和最低現金）。
- 資料只存在這台裝置；可匯出、匯入 JSON 備份；有示範數字，可一鍵清掉並復原。

## 不能做的事
- 不給理財、貸款、稅務、法律建議，不判斷該不該開店。
- 不算利息、稅、貸款資格；不保證貸款單位接受這張表。
- 只看月底現金，月中可能更低。不算季節起伏、員工薪水要自己加成一行、抽成制理髮師的收入沒有建模。
- 不檢查一天剪得了那麼多頭嗎。
- 沒有雲端同步、帳號、PDF 檔下載（用瀏覽器列印存 PDF）。

## 貸款單位對現金流預測的官方說法（facts 出處）
- SBA：商業計畫的財務預測第一年應做到每季甚至每月，並和資金需求對得上（此為轉述，非逐字）。https://www.sba.gov/business-guide/plan-your-business/write-your-business-plan
- BDC（加拿大）：「Banks typically require a monthly cash flow forecast for the remainder of the current year and the following year.」https://www.bdc.ca/en/articles-tools/money-finance/get-financing/how-to-get-business-loan-canada
- 注意：BDC 說的是「今年剩下的月份加明年」，本工具只做開店起 12 個月，可能不夠，請對方確認要幾個月。

## 設計班可用的事實：7 篇貼文
1. 新 logo 亮相。事實：Cuts a Day 是給租椅理髮師算開店數字的早期測試工具，測試期間免費。（我們自己的產品）
2. 有用：先知道現在每週留下多少。公式：每週剪數 ×（價格＋小費－耗材）－ 椅租。例：50 ×（35＋7－1.25）－250 = 1,787.50 美元（示範數字）。（我們自己的產品測試）
3. 有用：貸款單位常要每月現金流預測。出處：BDC 與 SBA 上面兩個網址。
4. 有用：小費和刷卡費會改變每剪淨額。例：(35＋7)×(1－2.75%)－1.25 = 39.60 美元（示範數字，費率是示範值）。（我們自己的產品測試）
5. 製作故事：我們另外獨立寫了一份計算程式，用 6,000 組隨機數字跟畫面上的數字比對，結果一致。（我們自己的產品測試）
6. 產品畫面：示範店 5 個頭付帳單、12 個頭拿回現在的收入（沒出租椅子、每週 6 天）；示範現金表最低點在開店第 3 個月，-1,436.93 美元。必須標 example numbers。（我們自己的產品測試）
7. 邀請試用：免費測試中，填自己的數字，告訴我們缺什麼。（我們自己的產品）

## 網站用
痛點（屬產品假設，沒有訪談佐證）：知道自己一週剪幾個，但不知道開店後一天要剪幾個；貸款單位要月現金表。
跟現有做法的差別：試算表或空白範本要自己列公式；這裡填數字就有「每天幾個頭」和月表。（SCORE 範本見上）

常見問題：
1. Is this financial or lending advice? No. It only adds up the numbers you type. All figures are before tax.
2. Where do the 60/75/90% come from? They are starting assumptions you can change. They are not industry data.
3. Do you calculate my loan payment or interest? No. You type the monthly payment.
4. Where is my data? In this browser on this device. Export a backup to keep a copy.
5. Will a lender accept the printed sheet? We can’t say. Ask your lender what they need and how many months.

## 出處核對 2026-12-29
- 核對：掛網址的事實 7 條（以一行或一列計；用 WebFetch 讀原頁，工具回的是網頁摘要與短引文，部分是快取副本）。
- 改了：0 句。
- 未核對：2 句：SCORE 範本的描述（只拿到摘要）；Justia CUTCULATOR 紀錄（轉址後抓取權限沒有人回應）。
