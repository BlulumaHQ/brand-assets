# Boxback（#263）事實檔
查詢日期：2026-12-29。產品 slug：boxback。

## 1 對手
註：以下引文是透過網頁讀取工具摘出的句子（多數是工具的存檔副本，非即時頁面）；公開引用前請打開原網址再核對一次。

| 名稱 | 網址 | 價格（頁面所見） | 使用者抱怨 |
|---|---|---|---|
| Flippd | https://apps.apple.com/app/id1633899291 ；https://intercom.help/flippd/en/articles/13791225-what-subscription-plans-does-flippd-offer | 可免費開始；網頁版 Pro "$9.99/month" 或 "$99.99/year"（App Store 價格可能不同） | 商店頁顯示的評論皆正面；抱怨：not found |
| Resell Tracker – Inventr（314 Apps LLC） | https://apps.apple.com/us/app/id6753903683 | 免費；訂閱 Monthly $9.99、Annual $79.99 | 頁面三則評論皆正面；抱怨：not found |
| SellerBook 2 | https://apps.apple.com/app/id6745430211 | 免費；Plus $5.99/月、$59.99/年；Pro $11.99/月、$119.99/年 | 一則評論（標題 "Bugs"）："Gmail verification doesn't work and it didn't even send to one of my Gmail's."（開發者回覆已修） |
| FlipperHelper | https://apps.apple.com/app/id6759716745 | 免費。說明寫 "No in-app purchases. No subscription."，但版本紀錄提到選購的 FlipperHelper Pro 訂閱（未見價格） | not found（只見一則五星） |
| Vendoo（跨平台刊登工具） | https://vendoo.co/pricing ；https://www.trustpilot.com/review/vendoo.co?page=2 | 月付 $14.99 / $29.99 / $59.99 | "Price is WAY too high for what it is."（2026-07-14）；"Vendoo didn't update the quantity of an item, leading to me selling something I was out of stock from."（2026-07-23） |

相關但非直接對手：DiscTrade（唱片買賣市集，https://apps.apple.com/us/app/disctrade/id6742487455 ）。

三行結論：
- 照抄：Flippd 的整批成本分攤（"Split a pallet or lot cost across its items with Bulk Purchases."）和 Inventr 的數量部分售出。
- 避開：要帳號、要訂閱、功能很多的通用轉賣管理工具。（這是我們的判斷，不是使用者研究結果。）
- 不同：只回答一件事——這箱回本沒、每張最低賣多少；按自己的估價比例分成本；不用帳號、資料只在本機。上面頁面中我們沒看到有人以「單箱唱片底價」為主軸（只看了這幾頁，不代表市場上沒有）。

## 2 查名結果（name_check）
**Boxback**（第一個候選，採用）。查詢日期 2026-12-29。**這是初步查名，不是商標律師檢索。**

搜尋過（WebSearch）：`"Boxback" app`、`Boxback company`、`"BoxBack" reseller OR tracker OR records OR vinyl`、`"Box Back" app Google Play payback`、`Boxback facebook page records shop`、`"Boxback" software OR startup OR returns "boxback.com"`。另以類別詞查過 record reseller / crate payback vinyl app。

看到最接近的：Box Backup（開源備份軟體）、BackBox（網路備份產品）、BoxBox（愛沙尼亞空間出租新創）、BoxBuddy / Boxie / Boxify（收納盤點 app）、Boox（循環包裝公司）。都不是唱片或轉賣記帳類別。沒看到同類別叫 Boxback 的產品。和 taken.txt 名單沒有相同或明顯相近者。

未查（打不開）：App Store 站內搜尋（itunes API 被代理拒絕）、Google Play 站內搜尋（讀取權限逾時）、Facebook 站內搜尋、商標資料庫、網域與帳號名稱是否可註冊。
其他四個候選（Cratepaid、Deadwax Math、Lotgroove、Dollar Bin Ledger）只順手搜過一次合併查詢，沒有完整查名。

## 3 產品做什麼、給誰、核心規則和限制
給週末擺唱片攤、整箱（約 40 到 300 張）收二手黑膠的賣家。回答：這箱回本了沒、每張最低賣多少才不虧。

- 一箱總成本 = 買價 + 其他費用。
- 成本按「數量 × 自己的估價」比例分給每一行（估價全為 0 就按數量），以分為單位，各行加總剛好等於總成本。已賣和自留的都分得到。
- 現場底價 = 該行分到的成本 ÷ 數量，無條件進位到分。
- 線上底價 = 扣掉自己輸入的百分比手續費、每筆固定費、自付郵資後，仍不低於現場底價的最小價格。固定費和郵資按「每張單獨成交」計。
- 已拿回 = 各筆（單價 × 數量 − 費用）加總。拿回 ≥ 總成本即回本，顯示依銷售日期推得的回本日和之後的利潤。
- 未回本時顯示還差多少，以及剩下可賣的每張平均要拿回多少。
- 清除範例資料時：沒動過的範例行和範例銷售會移除（只刪範例銷售不會讓那一行變成你的）。你改過、或記過自己銷售的範例行會保留，但你沒改過的範例值不留：估價變「未輸入」、數量改成你賣掉的數量（沒賣過則為 1）、品相清空、取消自留，標題保留並標「check this」。保留下來的範例箱，沒改過的箱名、購買日、買價、其他費用也變「未輸入」。復原可全部拿回。
- 缺估價時：箱內有兩行以上且總成本大於 0，任何一行缺估價就不顯示整箱的底價和各行分攤，畫面列出是哪幾行；回本金額照常顯示。
- 線上費率以儲存的值為準；另一分頁改了，這裡跟著改。
- 限制：不能賣超過剩餘數量；數量不能改到低於已賣；銷售日不能早於買箱日或在未來；低於底價只提醒、不擋；自留的要取消自留才能賣。
- 注意：自留唱片分走的成本，只靠其他張賣底價補不回來（畫面有寫）。改估價或加行會讓所有底價重算。底價是「該行自己的份額」，上方平均值會扣掉已拿回的錢，所以可能比較低。
- 不是行情查詢，也不是財務建議。不含任何平台的實際費率。
- 上限：每箱 2000 行、全部 5000 行、500 箱；估價與售價上限 $100,000，買價上限 $1,000,000。

## 4 可用於貼文和網站的事實
產品本身的功能：
- 輸入一箱的買價和每張的估價，就看到每張的現場底價和線上底價。（產品本身的功能）
- 在攤位上賣一張是兩下：Sell、Record sale。（產品本身的功能）
- 可一次貼上多行「標題, 數量, 估價」，加入前先預覽並列出錯誤行。（產品本身的功能）
- 價目表可複製成文字或列印。（產品本身的功能）
- 不用帳號，資料只存在這台裝置的這個瀏覽器；可匯出、匯入備份。（產品本身的功能）
- 手續費與郵資由使用者自己輸入，預設空白。（產品本身的功能）
- 批次貼上時，金額含千分位逗號（如 1,200）的行會被擋下並提示，避免切錯欄位。（產品本身的功能）

由規則推得、畫面上有寫明：
- 把一行自留，它分走的成本就不會被其他張的底價涵蓋，所以畫面特別寫明。（產品本身的功能）

外部事實（引用前請再核對）：
- Flippd 頁面原句："Split a pallet or lot cost across its items with Bulk Purchases." 來源 https://apps.apple.com/app/id1633899291
- 一位 Vendoo 使用者原句："Price is WAY too high for what it is." 來源 https://www.trustpilot.com/review/vendoo.co?page=2 （單一評論，不代表整體）

沒有客戶、使用人數、評價或成效數字可以引用。

## 5 沒做的事和限制
- 沒有真實使用者試用；沒有訪談唱片攤賣家。
- 只在 Chromium（playwright）測過；沒在實體手機、iOS Safari、Firefox 測；沒實際列印到印表機（只測列印樣式與產出 PDF）。
- 意見回饋表單沒有自己的送出程式，由伺服器接線；這次沒有測送出。
- 沒有條碼、查行情、雲端同步、多幣別（金額一律顯示 $）。
- 銷售紀錄不能直接修改，要刪掉重記。
- Undo 只能復原最近一次動作；之後有任何新變更（含另一分頁、改費率）就收回。
- 同一位置 0.5 秒內的第二次點按會忽略（防連點；Undo 鈕為 0.38 秒）；刻意很快地連刪相鄰兩列時，第二下可能要再點一次。
- 開著兩個分頁時，別的分頁改到正在編輯的項目，表單會關閉、未存內容丟棄（畫面會告知）。
- 「新增紀錄」和「批次貼上」的未存草稿按箱分開保留，只在頁面開著時有效，重新整理就沒了。
- 匯入備份時，含今天之後日期的檔案會被拒絕（跨時區匯出的檔案可能因此要隔天再匯入）。

## 6 上架文字建議
- title：Boxback: has your box of used records paid off yet?
- description：Type what a box of records cost. See what is left to get back and the lowest price for each record that does not lose money. Free early test.
- what_zh：整箱收二手唱片的攤主，用自己輸入的數字看這箱回本沒、每張最低賣多少。
- Facebook category：Software；App Page；Product/Service
- bio：Is your box of used records paid off? A floor price for each record, from numbers you type.
- usernames（是否可註冊：未查）：boxbackapp、getboxback、boxback.records
