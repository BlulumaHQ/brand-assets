# Eggs Out Front：事實檔

查證日期：2026-12-29。引文是用 WebFetch 打開頁面後抽出的原句（有些工具給的是快取副本）；本環境不能用 curl 再逐字核對。要公開引用前，請再開一次原頁。

## 1. 對手

| 對手 | 價格 | 限制 | 抱怨 | 網址與原句 |
|---|---|---|---|---|
| Homegrown（單頁訂購頁） | 每月 $10，另有刷卡費 | 不是客製多頁網站，沒有部落格、進階 SEO | 查無（頁面是他們自己寫的） | https://findhomegrown.com/blog/farm-stand-website-setup ：「costs $10/month with no percentage fees beyond standard payment processing (2.9 percent plus $0.30 per transaction).」「Homegrown does not give you a custom-designed multi-page website, a blog, or advanced SEO tools.」 |
| Farmish（找在地食物的 App） | 免費；Market Membership 月 $10、年 $99 | 是 App 裡的刊登，不是自己的網頁 | 介面卡住 | https://apps.apple.com/us/app/farmish/id1612056194 ：「Once in a listing we couldn't find our way out and would end up quitting and relaunching.」（25 個評分，平均 3.5） |
| EggMap Mobile（蛋攤地圖） | 免費 | 僅 iPhone | 查無（只有 1 個評分） | https://apps.apple.com/app/id6757963897 ；作者貼文 https://permies.com/t/377325/EggMap-Mobile ：「its free for everyone」 |
| GrazeCart（農場電商） | 定價頁 Starter 每月 $89（年繳）；Capterra 寫起價 $124，兩處不一致 | 給要做電商、配送的農場 | 付款方式、商品選項 | https://grazecart.com/pricing ；https://www.capterra.com/p/229562/GrazeCart/ ：「I'm sad that the only Credit Card payment option is Stripe.」「There is no multi-size option (Small, Med, Large, for example)」 |
| Local Line（農場銷售平台） | 月繳 Core $109、Premium $199、Ultimate $399；代做網站 $999 選配 | Core 2 個價目表、5 個供應商 | 查無 | https://localline.co/pricing |

三行結論：
- 學什麼：一頁就好，客人要看的是今天有什麼、價格、時間、怎麼付。
- 避什麼：不做訂購、金流、地圖、帳號；那些是別人收月費在做的事。
- 哪裡不同：產出是一個可帶走的 index.html 檔和一張攤位牌，不用留在我們平台上。代價是每次有變動要自己重新上傳。

## 2. 查名結果

這是初步查名，不是商標律師檢索。

定案：**Eggs Out Front**（slug `eggs-out-front`，候選第 1 個）。
- 搜過 `"Eggs Out Front"`、加 farm stand app / company / sign、App Store / Google Play、Facebook farm：搜尋結果沒看到同名的公司、App 或農場粉專。
- 單字加類別：蛋類 App 有 EggMap Mobile、EggMart、Eggsplore 等，名字不同。「Out Front」有其他用途（例如維基百科的 Out Front 條目，未打開讀），在農產攤類別沒看到同名。
- 未查：美國 USPTO 與加拿大 CIPO 商標資料庫、網域、各社群帳號、Google Play 站內直接搜尋。
- 名字有 Eggs，但產品也給菜、花攤用；對外文案要講清楚。
- 其餘四個候選因第 1 個可用，未查。

## 3. 產品做什麼、給誰、規則和限制

給路邊擺自家雞蛋、蔬菜、花、用誠實箱收錢、沒有網站的人。填好攤子資料，下載單一 `index.html`（沒有 JavaScript、沒有外部資源），放到任何網頁空間；再印一張攤位牌。

- 版面 3 種：單欄清單、大價格卡片、側欄。
- 最多 40 項。價格 0.00–9999.99 或 Pay what you like。
- 時間週一起算，相鄰且相同的日子合併；不支援跨午夜。第一次改任何一天的時間後，示範時間全部退掉（其他天變 closed），畫面列出哪些天是 closed。
- 頁面寫下載當天的日期；「In today」標題帶日期。
- Coming soon 的日期過了，不會自動變有貨；重新下載時頁面不寫那個日期。已下載的舊檔仍寫「Expected 某日」，因為靜態頁不會自己變。
- 付款說明是純文字，不產生付款連結、不收款。
- 下載後有改動，App 會提示舊檔過期。
- 資料只在這個瀏覽器；可匯出、匯入 JSON。存檔壞掉時不能匯出，只能下載原文。
- 畫面寫明：各地對蛋和食品販售規定不同，要自己查。

## 4. 貼文和網站可用的事實

法規（只講那一個地方；不是法律意見）：
1. 奧勒岡州：攤上的蛋要保持 45°F 以下。 https://extension.oregonstate.edu/pub/em-9350 ：「Eggs used for display that are not kept at or below 45°F cannot be sold.」
2. 明尼蘇達州：賣自家農場產品一般不用執照（頁面另有冷藏、標示等要求）。 https://www.mda.state.mn.us/food-feed/sale-eggs-minnesota ：「Producers selling a product of their own farm or garden are generally excluded from licensing.」
3. 明尼蘇達州：分級後的蛋要冷藏。同上網址：「Eggs must be refrigerated at 45 degrees F or less after grading and be maintained at that temperature during storage.」
4. 加拿大 BC 省：分級規定的例外是自家農場生產、直接賣給消費者的蛋（原頁還限定在農場或住家販售）。 https://www2.gov.bc.ca/gov/content/industry/agriculture-seafood/food-safety/good-agricultural-practices/9-4-egg-handling ：「does not apply to eggs that are produced on the producer’s own farm and are distributed directly to consumers」
5. BC 省同一頁的建議：「Label cartons with the farm name and address so you can identify your eggs」

攤位標示：
6. Penn State Extension： https://extension.psu.edu/product-signage-that-sells-best-practices-for-farm-markets ：「Every product should have a clearly visible price at the point of display.」
7. 同頁：「Confusing or hard‑to‑find pricing is one of the quickest ways to lose a sale.」

客人會問什麼（來源是賣同類服務的公司，非研究）：
8. https://findhomegrown.com/blog/farm-stand-customer-questions-unattended 列的問題包括「When are you open?」「Do you have [specific item] today?」「How do I pay?」

誠實箱報導：
9. 加拿大 BC 省 Lake Country，2025-08-07：B&T Orchards 無人攤被拿走超過 $100 的農產。 https://globalnews.ca/news/11323028/lake-country-b-c-farm-stand-operating-on-the-honour-system-raided ：「open 24-7 and stocked with fruits, vegetables and baked goods, operates entirely on the honour system.」
10. 美國羅德島，2023-06-21：路邊誠實箱的蛋被拿走。 https://katu.com/news/nation-world/100-worth-of-farm-fresh-eggs-stolen-from-honor-box-in-rhode-island-outdoor-cooler-keeeps-backyard-community-theft-thieves-stealing-surveillance-footage-small-business ：「By Monday morning, 20 dozen eggs were missing.」（產品不防偷，不要暗示能防。）

產品本身的功能：
11. 下載的是一個 HTML 檔，沒有 JavaScript、沒有外部資源。
12. 相同時間的日子自動合併，例如 Mon–Fri 8 am–6 pm。
13. 攤位牌在 Letter 和 A4 都排成一頁。

## 5. 沒做、沒測的事

- 沒做：訂購、收款、地圖、照片、帳號、多攤位、跨午夜營業、節日休息、代客上傳。
- 沒測：真的紙本列印與各瀏覽器的列印對話框（只用 Chromium 產 PDF 量頁數，並確認按鈕有呼叫列印）；Safari、Firefox、實體手機；螢幕閱讀器；實際上傳到任何主機；意見表單的伺服器端。
- 攤位牌塞滿 40 項超長文字時字會縮到約 6.5pt，一頁放得下但遠看讀不到。一般短品名會大很多。
- 「按鈕按下時欄位還有焦點」只用 Chromium 滑鼠點擊測過，沒在手機觸控上測。
- 沒找任何真實攤主試用過。

### 最後一輪修正
欄位還在輸入時直接點勾選框，第一下就有效（test/checkbox_test.py）。
