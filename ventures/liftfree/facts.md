# Liftfree（num=176）

## 1 名字、一句話、給誰、怎麼用
- 名字：Liftfree
- 中：客人電話問「什麼時候可以送來？」，輸入工時，幾秒內看到哪個車位最早排得下。
- EN: Type the job hours and see which bay can take the car first.
- 給誰：北美 1 到 4 個車位、老闆自己接電話排車的獨立修車廠。
- 怎麼用：設定車位、營業時間、午休、休假 → 輸入工時（必要時改最早送車日、分段、指定車位）→ 讀出答案 → 按「Book this time」存車和客人 → 簡訊文字自己複製去傳。車在等零件時，在該工作上標記。

## 2 對手（查證日期 2026-12-29）
| 對手 | 定價（來源寫的） | 抱怨 | 網址 |
|---|---|---|---|
| Shopmonkey | Basic $239/月、Clever $399、Genius $499（Capterra 定價頁，已開頁） | 貴："The monthly pricing is quite steep for a smaller independent shop."（Capterra 評論）。行事曆抱怨：該次開頁未查到 | https://www.capterra.com/p/169022/Shopmonkey/pricing/ 、 https://www.capterra.com/p/169022/Shopmonkey/reviews/ |
| Tekmetric | Start $179/月（Capterra）；BayDocket 的比較頁寫 $199，兩邊不一致，未向原廠確認 | 一則排程抱怨："The schedule was crazy complicated."（2023-11，Software Advice）；另有嫌貴 "Ok product, too expensive" | https://www.capterra.com/p/190952/Tekmetric/ 、 https://www.softwareadvice.com/auto-repair/tekmetric-profile/reviews/ |
| ARI | "ARI Pro is $39.99/month in the US"（官網，已開頁） | 未查到 | https://ari.app/ |
| BayDocket | "$149 a month, everything included"（自家文章） | 未查到使用者抱怨；自家頁列出沒有即時空檔查詢（"No live slot availability."） | https://baydocket.com/blog/auto-repair-scheduling-software |
| 替代做法：Google Calendar、白板、試算表 | Google Calendar 免費 | 同業（Trackara，自己有賣產品）寫它沒有客戶車輛資料、沒有工時估計 | https://pro.trackara.app/blog/mechanic-scheduling-software |

結論三行：
- 抄：以車位為主的看板、營業時間一次設好、免裝 App 的月費思路（目前測試期免費）。
- 避開：做成整套工單、發票、零件、行銷系統；要教育訓練才會用的行事曆。
- 不一樣：只回答一個問題（這個工時最早哪個車位），把等零件卡住車位算進去，並說出推出去可空出幾小時。「別家沒有這功能」我們沒有查證，不可以這樣寫。

## 3 查名（初步查名，不是商標律師檢索；2026-12-29）
| 名字 | 查了什麼 | 最接近的 | 結果 |
|---|---|---|---|
| Bay Two | "Bay Two" auto repair app OR software OR company；"Bay Two" app；"BayTwo" company software；"Bay Two" auto repair shop garage business name | Google Play 有同名 App "Bay Two"（https://play.google.com/store/apps/details?id=com.uoivkqla.baytwo ，頁面被網路設定擋住，類別未查到）；英國公司 BAYTWO LIMITED；同類一堆 Bay 開頭（BayDocket、Bay-Master、Baybolt） | 淘汰：同名 App 且 Bay 字太擠 |
| Liftfree | "Liftfree" app OR company auto shop；"LiftFree" automotive software；"Lift Free" app auto repair shop scheduling；"Liftfree" auto OR garage OR mechanic company；"Free Lift" app garage booking software "FreeLift"；"liftfree" facebook page；"Liftfree" site apps.apple.com | Google Play 開發者 LiftFree，出的是健身 App（Sigma Sets、DayDay Up）https://play.google.com/store/apps/developer?id=LiftFree ；GitHub 上有 FreeLift 健身專案、liftfree-mtb | 留：查到的同名都不是修車或排程類。App Store 只靠搜尋，未見同名；Facebook 只靠搜尋，未見同名專頁 |
| Waiting on Parts | "Waiting on Parts" app shop scheduling software；"Waiting on Parts" app OR company auto parts tracking | Taskade 的 "Waiting Parts Board" 範本；多家軟體把它當狀態名稱 | 未採用：是通用狀態詞，難辨識 |
| Next Bay | "Next Bay" app auto repair scheduling | nextBay，修車廠管理平台 https://nextbay.ca/ | 淘汰：同類撞名 |
| Offlift | "Offlift" app OR company | OffLift 軟體開發公司 https://www.offlift.com/ ；另與 Offbell、Offlo 太像 | 淘汰 |

風險：Liftfree 可能被讀成「不用舉升機」（lift-free），副標 "Which bay opens up first?" 用來補意思。網域、商標資料庫：未查。

## 4 計算規格

### 4.1 單位
- 日期是本地日曆日；一個「時刻」= 日序號 × 1440 + 當天分鐘。全部用店裡時鐘時間，夏令時間不影響（凌晨 1 到 3 點的跳時不計）。
- 所有時間都在 15 分鐘格線上。工時：大於 0、最多 200 小時、0.25 的倍數。
- 「現在」= 目前時刻無條件進位到下一個 15 分鐘（剛好在格線上、秒數為 0 就是當下；唯一例外：00:00:00 整那一瞬間視為 00:01，才不會被算成前一天）。早於它的時間不能排。今天 = 目前的本地日期。
- 區間一律半開 [開始, 結束)：一個 10:00 結束、另一個 10:00 開始，不算重疊。

### 4.2 營業時間
- 每週七天各自：開或不開、開門、關門（關門晚於開門，最晚 24:00；不支援跨午夜營業）。
- 午休（可關閉）是每天同一段，從營業時間中挖掉；午休在營業時間外就沒有作用。
- 休假日整天不營業。
- 「開著的時段」= 挖掉午休後的區段。

### 4.3 一件工作占用多久
- 從開始時刻往後，只消耗開著的分鐘，直到用完工時；結束 = 用完那一刻。
- 找空檔時的分段規則：同一天內跨午休，需要「可跨午休」；換到另一天（含跨過公休日），需要「可過夜」。不允許就代表這個開始時間不可用。
- 開始時刻必須落在開著的時段內 [段首, 段尾)。
- 車位在整個 [開始, 結束) 都算占用（過夜時車留在車位上）。
- 已經存在的預約，結束時間依目前營業時間重算（不再套分段限制）；如果它已不符合營業時間或當初的分段選項，畫面提醒，不自動移動。

### 4.4 最早時間
- 輸入：工時、最早送車日、分段選項、指定車位或任一。
- 下限 = max(現在, 送車日 00:00)。開始日最多到 max(送車日, 今天) + 90 天（含）。
- 取最早的開始時刻；同一開始時刻取清單中排最前面的車位。
- 送車日只接受今天到今天 + 365 天。
- 第 2 個選擇：開始時刻 >= 第 1 個 + 120 分鐘的最早者。第 3 個：開始時刻 >= max(第 2 個 + 120 分鐘, 第 1 個的隔天 00:00) 的最早者。第 2 個不存在就沒有第 3 個。

### 4.5 等零件
- 「車還在升降機上」分兩種：
  - 零件日是今天或以後（今天 = 目前本地日期）：保守假設零件最晚在那天收工前到，復工時刻 = max(零件日隔天 00:00, 原開始, 現在) 之後第一個開著的時刻；占用 [原開始, 復工 + 剩餘工時)（剩餘工時可跨午休、過夜）。
  - 零件日已過、或沒有零件日：占用 [原開始, 無限)。車位一直佔住，直到按「Parts are here」或改日期。
- 這一條規則同時用在答案、衝突、車位板、空檔時數、frees 句子。過了零件日那天的午夜，有日期的工作自動變成「無限」。
- 「Parts are here」：新開始 = max(現在, 原開始) 之後第一個開著的時刻，工時 = 剩餘工時。任何時候都可以按（提早到貨就提早排）。
- 「已推出去」：不占任何車位；剩餘工時另外找時間排。
- frees X：X = 該車位在 [max(現在, 原開始), T) 內、開著、且沒被其他預約占用的時數。T = 復工時刻（零件日今天或以後），或 今天 + 8 天 00:00（已過期或沒日期）。
- 句子（F = " Pushing it out frees X shop hour(s)"，X = 0 時整個 frees 部分不寫，永遠不出現 frees 0）：
  - 沒日期："BAY is blocked by CAR with no parts date, so it stays blocked." + [F + " between now and (今天+7)."]
  - 已過期："Parts for CAR were due D. BAY stays blocked until you tap Parts are here or change the date." + [同上]
  - 今天："Parts for CAR are due today. Have they arrived? BAY stays held until you tap Parts are here." + [F + "."]
  - 以後："BAY is blocked by CAR until parts land D." + [F + "."]。D：6 天內寫星期，更遠寫日期。
- 等零件清單："N hour(s) left, P, W"。P：沒日期 "no parts date"；過期 "parts overdue since D"；今天 "parts due today, not marked in"；以後 "parts due D"。W："pushed out, no bay held" 或 "on BAY"。

### 4.6 衝突
- 只看同一車位、兩個占用區間重疊、重疊部分的結束晚於今天 00:00，且不是兩筆都已完成。
- 兩筆依開始時刻（同時刻依 id）排序；建議移動後面那筆「booked」的工作，若後面那筆不是 booked 就移前面那筆；兩筆都不是就不建議。
- 建議時間 = 用該筆的工時和分段選項、不限車位、排除它自己、開始時刻 >= 它目前的開始時刻（且 >= 現在）找到的最早時間。按鈕按了才移。

### 4.7 車位板
- 今天加接下來 7 天。每天摘要：有幾件工作占到這一天（依車位加總），以及「bay hours free」= 所有車位在該天開著且沒被占用的時數加總；今天只算「現在」以後（"from now"）。
- 公休日寫 closed（休假原因），仍有車占著車位就寫 N car(s) still in。
- 「Later bookings」：開始時刻在今天 + 8 天以後的工作。

### 4.8 其他動作
- 提早做完：工時改成「開始到現在之間開著的分鐘」（最少 15 分鐘），狀態 done。開始後至少過了 15 個開著的分鐘才有這個按鈕。
- 零件到了：新開始 = max(現在, 原開始) 之後第一個開著的時刻，工時 = 剩餘工時，同一車位；撞到別人就照衝突規則提示。
- 改成等零件時，剩餘工時預設 = 原工時減去已經過的開著分鐘（最少 15 分鐘）。

### 4.9 找不到時的原因（依序）
1 90 天內沒有任何營業時段。2 照目前分段選項，沒有任何開始時間放得下（說出最長一天或最長不中斷時數）。3 可選的車位全部被「零件日已過或未知」的車卡住。4 夠長的時段都被訂走（如有車位被未知零件日卡住會一併說出）。

### 4.10 畫面文字格式
- 日期「Thu Jan 7」；與今天差超過 180 天加「, 2027」。時間「10:15 AM」。時數最多兩位小數；單數只在數字剛好是 1。
- 時刻寫法：今天寫 "today, 10:15 AM"，否則 "Thu Jan 7, 10:15 AM"。
- 工時輸入含逗號一律報錯（提示用 1.5 這種寫法）。
- 主答案："Bay 2, Thu Jan 7, 10:15 AM. Done by 12:45 PM."；結束在開始的同一天只寫時間，否則 "Done by Fri Jan 8, 9:30 AM."。替代選項前加 "Or "。
- 找不到："No opening in the 90 days from D."，D = max(送車日, 今天)，D 為今天時仍寫日期。
- 原因句：(1) "The shop has no open hours in those 90 days. Check weekly hours and days off." (2) 不可過夜且工時 > 最長一天開店時數："The longest shop day is X hour(s). Tick \"Can stay overnight\" for a job this long."；否則兩個分段選項都沒勾："The longest stretch without a break is X hour(s). Tick a split option for a job this long."；否則 "This job cannot fit the shop hours with these split options. Tick both split options and try again." (3) 只有一個可選車位："NAME is held by a car whose parts are overdue or have no date. Tap Parts are here, set a new date, or push a car out."；多個："Every bay is held ..."（同一句尾）。(4) "Every stretch long enough is already booked."，若有部分車位被卡："... booked, and A and B are held for overdue or undated parts."（一個用 is）。
- 簡訊："Hi NAME, we can take your CAR on D at T. We expect to be done by T2." 或 "by D2 at T2."，有店名加 " - SHOP"。沒有名字寫 "Hi,"；沒有車寫 "your vehicle"。
- 板子工作列："A to B"：A = 開始早於該日寫 "from D"，否則時間；B = 無限寫 "no end date"，結束日晚於該日寫 "D T"，否則時間。
- 衝突句裡的區間："D T to T2"（跨日 "D T to D2 T2"；無限 "D T, no end date"）。

### 4.11 儲存、復原、草稿
- 寫入 localStorage 失敗後，本頁以記憶體資料為準（不再讀回舊資料），備份含新資料，提示訊息寫明沒有存到這台裝置。
- 復原：保留最近 30 步（本分頁，重新整理仍在），每步只還原自己改到的那幾筆；之後被改過的項目保持不動並說明。固定按鈕「Undo last change」在 Your shop 區。
- 任何改資料、開關對話框的動作之後 1.2 秒內，同一位置（30px 內）的點按與 Enter/空白鍵不接受；指標移開、按 Tab/方向鍵、或開始打字就立即解除。
- 打過字的對話框要關閉時先問；另一個分頁存檔不關對話框，也不重置沒存的店面設定。

補充：找空檔第 2 類原因只看「現在」之後、送車日起 90 天內的開始時刻。

## 5 產品真實功能與沒做的事
功能：1 到 4 個車位（名稱、「不能做什麼」純標籤）；每週營業時間、午休、休假日；輸入工時得到最早車位與兩個較晚的選擇；可否跨午休、過夜；指定車位；存預約（車、客人、電話可空、工作）；今天加 7 天車位板和現在線；之後的預約清單；延長、提早完成、取消、移動；重疊時指出是哪兩筆並建議時間，按了才移；等零件（車在升降機上或推出去）和可空出的時數；簡訊文字複製；多步復原（最近 30 步，固定按鈕加清單）；本機儲存、JSON 備份匯入；意見表單（送出由伺服器程式接手，本檔沒測送出）。
沒做：不估工時、不連零件商、不寄任何訊息、不排技師、沒有發票估價單和車輛歷史、沒有登入和同步、不支援跨午夜營業、凌晨跳時不計、指定車位的「不能做」不會自動擋工作。

## 6 七篇貼文和網站的事實
1（logo 亮相，品牌故事素材）：電話響，客人問「什麼時候可以送來？」，老闆得看白板、記得哪台車還在等零件。名字 Liftfree 就是那個問題：哪台升降機什麼時候空出來。不要寫任何客戶故事。

2（免費知識：車在升降機上等零件怎麼算）
- 我們的算法（算術，不是研究結果）：只數營業時間內、別人也用不到那個車位的時數 X；X × 你自己的工時費 = 最多損失的工時收入。只有在你本來有工作可以排進去時才成立，所以是上限。
- 範例必須標明是假設："Example: 9.5 shop hours x a $150 labor rate = $1,425 at most. Use your own rate."（$150 是舉例，不是市場行情。）

3（免費知識：book time 不等於占車位的時間）
- AutoLeap："do not include the time your tech spent finding the problem in the first place."（診斷時間不在工時手冊裡）已開頁確認 https://autoleap.com/blog/automotive-labor-guide/
- Jayda："Book time is a standardized estimate of how long a repair should take"；"Actual time, also called clock time, is the hours a technician spends working on a job" 已開頁確認 https://jayda.ai/oem-labor-times-warranty-time-book-time-and-actual-time-explained/
- 我們的提醒（自己的推論）：排車位要用「車會在車位上多久」，含診斷、午休、過夜、等零件，不是帳單工時。

4（免費知識：公開的車位數字）
- PartsTech："The average shop size among respondents is 6 bays, with 81% of shops having 8 bays or fewer." 和 "On average, shops service 2.2 vehicles per bay per day." 已開頁確認 https://partstech.com/resource/blog/average-shop-size-and-daily-car-count-in-general-auto-repair-shops-2025-partstech-report/
- 完整報告寫調查 752 人、2024 年 10 月（已開頁確認）https://21782758.fs1.hubspotusercontent-na1.net/hubfs/21782758/PDFs/Q125_State%20Of%20Industry%20Report/The%20State%20of%20General%20Auto%20Repair%20Shops%20in%20the%20United%20States_PartsTech%20Report%202025.pdf
- 限制要一起寫：只有美國；PartsTech 是零件訂購平台；平均 6 車位，比我們的客人大；不是車位使用率。
- 預約未到（no-show）：沒有找到可靠的小型修車廠公開資料，不寫。

5（真實製作故事，只能用下面這些）
- 我們另寫了一支每次走 15 分鐘的暴力算法（照規格寫，不抄 App 程式；但同一個 AI 寫的），拿隨機產生的車廠比對：最新版本：最早時間、原因、可空出時數、衝突共 2,800 組函式比對全部一致；畫面文字比對 500 組全部一致。
- 比對抓到的真問題：剛好午夜 00:00:00 那一瞬間，App 會把今天算成昨天。已修。
- 驗收抓到的真問題：零件日過了、老闆還沒按到貨時，車位板說卡住，答案卻把車位排給別人。改成沒按到貨就一直佔住。已修。
- 「frees X shop hours」的定義是刻意的：不含零件到了之後還要做的工時，也不含別人已訂走的時間。
- 第一輪畫面比對有差 15 分鐘的不一致，原因是測試用的時鐘在走，不是 App 錯；這點不可以寫成抓到 bug。

6（產品畫面）：示範車廠 3 車位，主畫面答案加 "Bay 1 is blocked by the Civic until parts land ..."。畫面上是假資料，貼文要標 example。實際時數會隨開啟時間改變。

7（邀請試用）："Early test. Free to use while we test." 不寫未來價格、不寫使用人數。

## 7 常見問題
1. Does it text my customer? No. It writes the message. You copy it and send it from your phone.
2. Does it estimate how long a job takes? No. You type the hours.
3. What if parts have no date, or the date has passed? The bay stays blocked until you tap Parts are here, set a new date, or push the car out.
4. Can two phones share the schedule? Not yet. Your bookings stay in one browser on one device. Backup and restore moves a copy, it does not sync.
5. Will it move my bookings around? No. If two jobs overlap it names both and suggests a time. Nothing moves until you tap.

## 8 限制和免責
- Early test. Check the answer against what is really in your shop before you promise a time.
- 資料只在本機瀏覽器；清除瀏覽資料會一起清掉，請下載備份。
- 時間是店裡時鐘時間；不支援跨午夜營業；最多找 90 天。

## 檢查紀錄
- build.py --app：RESULT PASS。390 和 1440 截圖已看。
- 回歸測試（退回項目）22/22；修之前的版本只過 2 項（第 22 項是第二輪掃描時加的，用當時的中間版本確認會失敗）。
- 行為測試 144/144；其中三項隨新規則改了預期（另一分頁存檔不關對話框、復原只還原自己那一步、全部卡住的原因句）。
- 暴力法比對：函式 2,800 組、畫面 500 組，0 不一致。
- 沒檢查：真手機和 Safari/Firefox（觸控只用 Chromium 模擬）；螢幕閱讀器實聽；意見表單送出（需伺服器）；剪貼簿成功複製；儲存失敗時兩個分頁同時用的情況。
