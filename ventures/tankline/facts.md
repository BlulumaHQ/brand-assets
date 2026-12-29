# Tankline facts

查證日期：2026-12-29。標「已開頁」的是用 WebFetch 開頁讀到的（工具回傳的可能是較早的暫存副本，且是工具整理過的文字，貼上網前請再人工點開核對原句）；標「搜尋摘要」的只看到搜尋結果。直接用 curl 抓原頁被這個工作環境的網路設定擋掉。

## 1 名字與說明
- 名字：Tankline（slug：tankline）
- 中文：排好今天要洗的車，告訴你車上水箱的水撐到第幾台、哪一站之前要補水、至少補多少。
- English: Put in today's jobs and see which one your water tank runs short on, when to refill, and how much.
- 給誰：北美一個人開廂型車、自備水箱的到府洗車 (mobile detailing) 師傅。
- 怎麼用：設水箱大小與保留量；把「車種 x 服務」的用水量改成自己的；照順序排今天的工作；看第一行答案。做完一台可輸入水箱實際剩多少，後面重算。

## 2 對手
| 對手 | 定價 | 抱怨／不足 | 來源 |
|---|---|---|---|
| Urable（detailing 管理軟體） | Express $70、Pro $110、Enterprise $183 每月，無免費方案 | App Store 一則舊評論（2021）：打開日期不對、選項太多、「not really even designed for mobile」；開發者回覆已修。評測頁列的價格與功能分級是評測者意見 | https://toolradar.com/tools/urable/pricing 、https://makerstack.co/reviews/urable-review/ 、https://apps.apple.com/us/app/id1453577195 （已開頁） |
| Jobber（到府服務管理） | 個人 Core $39、Connect $119、Grow $199 每月（Capterra 所列；官網定價頁當天導向維護頁，未查到官網數字） | Capterra 整理：對小店偏貴、加購項目多、方案跳級大 | https://www.capterra.com/p/127994/Jobber/pricing/ （已開頁） |
| Rinse for Detailers（iPhone app） | 免費，另有 Rinse Pro（頁面未列價） | 只有 2 則評分，未查到抱怨；頁面沒提到任何水箱功能 | https://apps.apple.com/app/id6810899947 （已開頁） |
| 網路文章的手算公式 | 免費 | 公式是「每天台數 x 每台用量 + 15–20% 緩衝」，數字沒附出處；不管順序、不告訴你哪一站會缺水 | https://engineerfix.com/what-size-water-tank-do-you-need-for-mobile-detailing/ （已開頁） |
| 腦袋記／自己的試算表 | 免費 | 論壇師傅：先抓每台平均用量、加起來再多抓；先打電話問客人有沒有水源 | https://autogeekonline.net/threads/mobile-guys-how-much-water-to-bring.10346 （已開頁） |

- 論壇上師傅自己的說法（單一網友經驗，不能當平均值）："last thing is to run out of water doing a detail lol. That would be embarrassing"；另一位："I use less than 20 gallons per car." https://autogeekonline.net/threads/question-for-mobile-detailing-guys-with-small-vans.120345/ （已開頁，第 1 頁）
- 搜尋中沒有看到專門算「今天的行程 vs 車上水箱」的工具；這只代表這次沒查到，不代表沒有。

結論：
1. 抄：用自己的每台用量加緩衝（保留量）的老辦法。
2. 避開：大而全的管理軟體（客戶、收款、排程）、月費與一堆選項。
3. 不一樣：只回答一件事，照順序算到第幾站缺水、幾點前補、至少補多少，並用自己量到的數字修正。

## 3 查名（這是初步查名，不是商標律師檢索）
依序查五個候選。App Store／Google Play／Facebook 只透過 WebSearch 查，沒有在商店內直接搜尋（未查）。
| 名字 | 查的字串 | 最接近的結果 | 判斷 |
|---|---|---|---|
| Tankline | "Tankline" app；"Tankline" water tank monitoring company；Tankline company；Tankline mobile detailing OR car wash OR water tank Google Play Facebook；tank app mobile car wash water level tracker detailers；Line app detailing water "tank line" software | 兩家做儲槽內襯工程的公司：https://tankline.co.uk/ （英國）、https://tankline.ae/ （阿布達比）；tank 類 app 多是油槽／水位監測（如 https://apps.apple.com/us/app/tankspotter/id1170051252 ） | 留。不同類別，沒看到同名 app 或洗車產品。註冊商標前要請人查英國、阿聯那兩家 |
| Refill Stop | "Refill Stop" app water refill | Refill（飲水裝填地圖）https://www.refill.org.uk/ 、https://apps.apple.com/us/app/refill/id1137588733 | 不用：Refill 是同樣講「裝水」的知名 app |
| Dry by Three | "Dry by Three" app OR company detailing water | 沒看到同名 | 備選 |
| Bucket Four | "Bucket Four" app OR company car wash detailing | 沒看到同名 | 備選 |
| Wetday | "Wetday" app | 天氣類：Dry Feet、WetterBaby 等 https://apps.apple.com/us/app/dry-feet/id1146822478 | 備選，但容易被當天氣 app |

定 Tankline：直接講「水箱裡的水到哪一條線」，和清單上列的既有名字都不像。未查：美國 USPTO、加拿大 CIPO 商標庫、網域。

## 4 計算規格
## 4 計算規格

### 單位
- 所有水量以整數儲存，1 單位 = 1e-10 L。1 US gal = 37854117840 單位（US gal 定義為 3.785411784 L），1 L = 1e10 單位。
- 輸入最多一位小數，換成整數單位時沒有誤差。切換 gal / L 只改顯示，不改任何儲存值。
- 表單裡的文字如果跟「目前儲存值的顯示」一樣，就保留原儲存值（避免換算後按儲存造成漂移）。
- 顯示到 0.1：剩餘量、開始量、結束量、高出保留量的部分一律無條件捨去；缺水量、最少補水量、「補滿要加多少」、低於保留量的部分一律無條件進位；使用者輸入的量（容量、保留量、用量、實測值、平均）四捨五入。整數不顯示 .0。
- 上限：容量、單一用量 5000 gal；水管流量 100 gal/min。容量必須大於 0；保留量 0 以上且小於容量；出門水量 0 到容量；實測剩餘 0 到容量；流量空白或大於 0。

### 未設定的用量
- 新增車種或服務後，新的組合是「未設定」(null)，不是 0。用水表欄位空白 = 未設定；明確輸入 0 才算 0。備份匯出匯入保留 null。
- 用量未知的工作之後，水量是「未知」，直到某一站可加水（回到容量）或某筆完成的工作有實測值。水量未知時不排補水點。
- 只要有未完成的工作用量未知（或完成工作的未知用量讓現在水量不明），主答案寫出第一個缺量的車種、服務和工作，不給「夠」的結論；在那之前已確定要補水的地方仍會寫出。該筆工作旁有欄位，填了寫進用水表。
- 補水段落裡含未知用量時，寫「補滿」，不給最少量。

### 順序與用量
- 先算做完的工作（照清單順序），再算沒做的（照清單順序）。時間只是標示，清單順序可手動調整。
- 一筆工作的用量 = 這筆另外填的值；沒填就用「完成當下凍結的值」（已完成）或用水表（未完成）。用客人的水 = 0。
- 出門水量空白 = 滿水；大於容量（例如後來改小水箱）時以容量計。
- 切單位後的顯示例外：水量剛好等於自己輸入過的數（容量、出門水量、實測值）時四捨五入顯示，同一個數不會一處 246.1、一處 246。

### 做完的工作
- before = 勾了「做這台前補過水」? 容量 : 上一筆結束量。
- after = 有實測值 ? min(實測, 容量) : max(0, before - 用量)。沒有實測且用量 > before 時提示「帳上水用完了，請輸入實際剩多少」。
- 按 Done 時，如果這一站標了「可以在這裡加水」，自動勾「做這台前補過水」（可取消）。

### 補水規則
- 補水地點：任兩站之間（含第一站之前）都可以去補；標了「可以在這裡加水」的站，假設開工前補滿，這種不算一次補水。
- 水位與清單上的前後水量，假設在每個補水點補滿，不超過容量。
- 對沒做的工作依序：若本站可加水，level = 容量。用量 need > 0 時：
  - need > 容量 - 保留量（超量工作）：補水無法解決。若 level < 容量，在前面排一次補滿。
  - 否則 level - need < 保留量 才排一次補滿。
  - after = max(0, level - need)。用量 0 的站永遠不觸發補水。
- 這是「能撐就撐」的貪婪法：補水次數最少，且每一次都是所有最少次數方案裡最晚的位置。測試用暴力法列舉所有補水位置組合驗證。
- 「剛好用到保留量」不算缺水。
- 每個補水點的「至少加多少」：假設前面每次都只加最少量。目標 = 保留量 + 從這站到下一個補水點或可加水站之前（或今天結束）的用量總和；至少量 = max(0, 目標 - 當時水量)。超量工作前則是補滿。第一個補水點另外顯示「補滿要加多少」。
- 充水時間 = ceil(至少量 / 流量) 分鐘。

### 主答案（依序判斷）
1. 沒設水箱：請先設定。2. 沒有工作：顯示現在水量。3. 全部做完：剩多少、比保留量多或少多少。
4. 第一個超量工作排在第一次補水之前（含同一站）：說這一台一次水箱做不到（大於容量，或大於容量減保留量）。緊接的副句一定寫下一個必須補水的地方和最少量（超量站前要補滿時先寫補滿加多少，再寫下一個）；其他超量工作也列出。
   （「用量未知」的規則優先於第 3 到 6 條。）
5. 有補水點：「在第 N 站缺水，X 時間前補，至少 Y」。
6. 否則：「今天結束剩 X，比保留量多/少 Y」；顯示出來是 0 時說「剛好在保留量」。

### 連點、復原、草稿
- 會改資料或移動版面的按鈕按過後，同一位置（30px 內）或鍵盤重複，1.2 秒內一律忽略；指標移開、或按了別的鍵/打字就解除。
- 復原保留最近 50 步，每步只還原自己改到的項目；別處後來改過的項目保留並提示。關掉或重新整理頁面後清空。固定按鈕「Undo last change」在 Undo and backup 區。
- 沒存的內容（工作表單、水箱欄位、行內欄位）不因清示範、換日、換單位、另一分頁、過午夜、再按新增而消失；取消有改過的表單會先問。重新整理或關頁仍會消失。
- 瀏覽器存不進去時，資料留在本頁、可下載備份，提示訊息寫明沒存，且不接受其他分頁覆蓋本頁。

### 實測用量與平均
- 只有「開工前水量可靠」時記錄：這站勾了補過水（容量），或它是第一筆完成的工作（出門水量），或上一筆完成的工作有實測值。用量 = before - 實測，大於 0 且用自己水箱才記。
- 當天任何工作變動後重算當天紀錄。改水箱設定不回頭改舊紀錄。
- 平均 = 同車種同服務最近 5 筆（日期新到舊、同日清單後到前）的平均，四捨五入到整數單位；按「Use it」才把它以目前單位四捨五入到 0.1 寫進用水表。

### 重量
- lb = 水量(gal) × 8.34，四捨五入到整數 lb；kg = gal × 8.34 × 0.45359237，四捨五入到整數。只算水。

### 日期
- 日期鍵用本地年月日；加減天數用本地中午。只接受 2000-01-01 到 2100-12-31。看「今天」時跨過午夜自動換天。
- 跨午夜的工作勾「Starts after midnight」，留在出車那一天。

## 5 功能與沒做的事
有做：
- 水箱設定：容量、保留量、水管流量（可空）、US gal / L 切換（儲存值不變）。
- 車種 x 服務用水表（新增的組合為未設定），可改，可新增／移除車種與服務（有工作在用的不能移除）；預設值全部標 Example，是我們編的範例，不是參考值。
- 任選日期的工作清單（昨天、今天、明天）：時間、備註、車種、服務、用量、客人的水、這站可加水、跨午夜、做完、調順序。
- 主答案、每站前後水量與水位條、補水點與最少補水量、超量工作警告、充水時間。
- 做完後輸入實際剩水量、記錄實測用量、最近 5 次平均（按了才套用）。
- 水重（lb / kg）與車門柱標籤提醒。
- 複製前一天的工作、複製當天純文字摘要、備份匯出／匯入、多步復原、範例資料與清除。
沒做：地圖、路線、各地排水法規判斷、車輛載重或合法性判斷、水箱感測器、漏水與預沖耗水估計、帳號與跨裝置同步、提醒通知。清除範例資料時，沒按過 Save 的範例水箱設定也會清掉，需要重新輸入。
意見回饋表單只有前端欄位，送出要由上線的伺服器程式接手（本次沒檢查送出）。

## 6 貼文與網站素材
### 貼文 1：新 logo 亮相（只有品牌故事素材，logo 還沒做）
- Tankline：水箱上的那條水位線。到府洗車的一天，是照順序一台一台把水位往下拉。
- "Know which job your water runs out on, before you leave."

### 貼文 2：水有多重（已開頁）
- USGS："At 8.34 pounds per gallon, a million gallons comes in at 8,340,000 pounds." https://www.usgs.gov/water-science-school/science/a-million-gallons-water-how-much-it
- 換算（我們算的）：100 US gal 約 834 lb（378 kg），只算水。
- 車門柱標籤（美國 FMVSS 110，適用 GVWR 10,000 lb 以下的車）："The combined weight of occupants and cargo should never exceed XXX kilograms or XXX pounds." https://www.law.cornell.edu/cfr/text/49/571.110 （已開頁）。加拿大車輛的標籤規定未查。

### 貼文 3：洗一台車用多少水（公開資料，已開頁）
- EPA WaterSense："self-service vehicle washing tends to use the least amount of water—15.0 gpv (57 lpv), on average." https://www.epa.gov/system/files/documents/2023-11/ws-commercial-bmp-watersenseatwork_section5.4_vehiclewashes.pdf
- Maryland MDE："A standard garden hose uses about 10 gallons per minute." 以及 "power washers use, on average, about 2 to 5 gallons per minute," https://mde.maryland.gov/programs/Water/waterconservation/Pages/carwashing.aspx
- 注意：15 gal 是自助洗車場的平均，不是到府 detailing 的用量，貼文要寫清楚。

### 貼文 4：洗車水進雨水下水道（只引官方；各地不同）
- EPA："storm drains lead directly to local waterways, not to treatment facilities." https://www.epa.gov/system/files/documents/2023-01/bmp-vehicle-maintenance-and-washing.pdf （已開頁）
- Portland 市："Many storm drains in Portland flow directly to our rivers and streams without treatment."；"Ensure the mobile washer contains and collects all wash water." https://www.portland.gov/bes/preventing-pollution/prevent-pollution/vehicle-and-equipment-washing （已開頁）
- San Diego County："Waste water from car washing must be captured and emptied into a sink that drains to the sanitary sewer." https://www.sandiegocounty.gov/content/sdc/dpw/watersheds/IndustrialCommercial/Mobile_Vehicle_Washing.html （已開頁）
- 貼文必寫：Rules differ by city and county. Check yours.

### 貼文 5：製作的真實故事（只寫真的發生的）
- 草稿版的「第二次補水至少加多少」是假設前一次有加滿；如果師傅只照「至少」的量加，第二次的數字會太少。交付前檢查時改掉：現在每個「至少」都假設前面只加最少量，並有自動測試驗證照最少量加也不會低於保留量。
- 補水次數和最晚補水點，用暴力法把所有可能的補水位置列出來比對了 5,989 組案例。
- 驗收抓到的：新增車種沒填水量時，舊版把它當 0 gal 還說水很夠；慢一點的連點會刪掉兩筆。兩個都改掉並寫了自動測試。
- 手機寬度第一版，名字被折成 "Tanklin / e"，"F-150" 被拆成兩行；截圖看到後修掉。

### 貼文 6：產品畫面
- 390 寬第一屏："You run short at job 4 (Maple St, F-150). Refill before 1:30 PM, at least 21 gal."（示範資料，貼文要標明 example）

### 貼文 7：邀請試用
- "Early test. Free to use while we test. Tell us what is missing."

## 7 常見問題
1. Where do the default water numbers come from? They are made-up examples so the screen is not empty. Replace them with your own, or type what is left after a job and use your average.
2. Does it know how much water is in my tank? No. It works from the starting amount and the numbers you type. Type what is left after a job to correct it.
3. Is my data saved online? No. It stays in this browser on this device. Download a backup to keep a copy.
4. Will it tell me if my van can carry the water? No. It shows the weight of the water only. Check the label on the driver's door pillar.
5. Does it plan my route or find a fill spot? No. You set the order and you decide where to fill.

## 8 限制與免責
- Numbers are estimates based on what you enter. Real use changes with dirt, weather and method. Keep a reserve.
- Water weight only. Not a load, safety or legal check.
- Wash water rules differ by place. This tool gives no legal advice.
- Data is stored only on this device and can be lost if the browser data is cleared.
