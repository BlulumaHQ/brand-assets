# Only Dana Knows（slug: only-dana-knows）

查證日期：2026-12-29。引文是由網頁讀取工具從打開過的頁面擷取；部分頁面是工具的暫存版本（Homebase 價格頁 2026-12-01、AG5 Capterra 2026-12-09、BDC 流程頁 2026-10-20、MuchSkills Capterra 2026-11-20）。上線文案引用前建議再開一次原頁核對。

## 1 對手

| 對手 | 價格／限制（原句） | 抱怨或弱點（原句） |
|---|---|---|
| AG5（技能矩陣軟體） | 官方部落格 https://www.ag5.com/?p=45623 ："typically starting around €99/month for up to 100 employees and 1,000 skill records"；"AG5 operates on annual contracts"。Capterra 則寫 "Contact vendor for pricing"（兩處說法不同）https://www.capterra.com/p/187991/AG5/ | 使用者評論（同 Capterra 頁）："it takes some time to get new people used to the 'back end' of AG5." |
| MuchSkills | https://muchskills.com/pricing ："Starter is from €7 per user per month for teams of up to 100 people."（年繳） | https://www.capterra.com/p/203859/MuchSkills/ ："maintaining a high-quality and up-to-date skills database still requires ongoing time and effort." |
| Trainual（SOP／訓練） | https://capterra.com/p/175749/Trainual/pricing/ ："Starting at $5.00 per month"（Per User, Per Month）。第三方整理 https://costbench.com/software/learning-management/trainual/ 列有年約最低 $3,000 與一次性導入費 "From $1,000 one-time (non-refundable)."（第三方說法，未向官方核實） | Capterra 同頁："Trainual can be expensive" |
| Homebase（排班） | https://joinhomebase.com/pricing/ ：Basic $0（1 個地點、最多 10 人）；Essentials $30／地點／月。價格頁未提到技能。詞彙頁 https://www.joinhomebase.com/glossary/cross-training 列有 "Identify coverage gaps in your weekly schedule" | https://capterra.com/p/153076/Homebase/pricing/ ："Once you start paying for this app it becomes quite pricey" |
| Excel 技能矩陣範本 | 價格：查無（用自己已有的試算表） | ClickUp 文章（本身是競爭廠商）https://clickup.com/blog/skill-matrix-templates-excel/ ："Excel doesn’t support real-time collaboration"、"it lacks advanced visualization capabilities" |

三行結論：
- 學：三段式熟練度的格子大家看得懂；排班工具把「缺口」放在週表上。
- 避：按人頭月費、年約、導入期長、要專人維護的大型技能資料庫。
- 不同：從「今天誰不在」出發，直接列出沒人會做的事和代班紙，再用寫明的算法建議下一個教誰；不用帳號。（本工具也沒有同步、沒有排班、沒有手機 app。）

## 2 查名結果

定案：**Only Dana Knows**（候選第 1 個）。
- 搜過："Only Dana Knows"（含加長搜尋）、"Only Dana" + company/app/podcast、"Dana knows" + cross-training/SOP software、"Dana" SOP/knowledge app、"Only Dana Knows" App Store/Google Play/Facebook、"Only Dana Knows" company/LLC/trademark/book、"Knows" + skills matrix/cross-training。
- 在這些搜尋結果裡沒有看到同類的同名或近似產品或公司。看到的是：一則 UFC 選手推文裡出現 "Only Dana knows"（指 UFC 的 Dana White，非產品）、danagroups.com 與 Capterra 上名為 "Dana" 的軟體條目（未打開確認內容）。另有印尼電子錢包 DANA（依常識，不同類別，本次未查證）。
- 和 ventures/ 現有資料夾名稱不相近。
- 未查：App Store／Google Play／Facebook 站內搜尋、網域、USPTO／CIPO 商標資料庫。
- 這是初步查名，不是商標律師檢索。

## 3 產品做什麼、給誰、規則和限制

給 3 到 12 人的小店老闆（寵物美容、影印店、烘焙坊）。一件事：誰不在的那天，哪幾件事沒有人會做；下一個該教誰哪一件。

- 人：最多 15 人，名字 1–30 字（不分大小寫不重複），每週固定上班日。
- 工作：最多 60 件，名稱 1–60 字（也不准重名），需要的星期幾、"Stops the day"／"Can wait"、選填步驟（2000 字）與放東西的位置（120 字）。
- 格子：Can't yet／Learning／Can do alone，只有最後一種算會。
- Who's out：按日期和勾選的人，列出沒人能做、只剩一人能做（寫名字）、兩人以上（只給數量）。
- Teach next：某需要日當班且會獨立做的人少於 2 就是缺口。分數＝能補到的缺口日數 ×（Stops the day 3／Can wait 1）。同分：Learning 優先、「能補到的日子裡目前零人」的日數多者優先、工作順序、人順序。前 5，每件工作一次。只看每週班表，不看上面選的日期。
- Only one person knows：全店只有一人能獨立做的工作。
- 代班紙（列印）、匯出／匯入 JSON、多步復原（最多 50 步）。
- 示範資料：改一格能力只讓那一格算使用者的；直接編輯並儲存人或工作，那個人或工作才算使用者的。清除時示範的人、工作、格子都刪（提示寫明，可復原）。
- 表單草稿在復原、清除示範、匯入、另一分頁存檔後保留。
- 新增沒有上班日的人會先詢問。
- 資料只在這個瀏覽器；請勿在步驟裡放密碼、門禁碼。

## 4 貼文和網站可用的事實

產品本身的功能：
1. 選一天、勾不在的人，列出當天沒人能獨立做的工作。
2. 列出只剩一個人能做的工作和是誰。
3. 「Learning」不算會。
4. Teach next 的算法寫在畫面上，每筆附數字理由。
5. 代班紙印出步驟和東西放哪；沒寫步驟會印 "No steps written yet"。
6. 填的人和工作資料只留在瀏覽器，可匯出 JSON（頁面下方的意見表單除外，會送出所填內容）。
7. 測試期免費（畫面寫 "Early test. Free to use while we test."）。

有出處：
- SCORE Minnesota https://www.score.org/mn/minnesota/articles/how-cover-employees-when-theyre-gone/ ："at least one other person (preferably two or three) should know the ins and outs of Bob’s daily work routine."
- SCORE https://www.score.org/articles/how-build-your-bench-employees/ ："You can feel confident that you have employees ready to handle any situation, no matter who is out sick or on vacation."（講的是交叉訓練的好處）
- BDC https://www.bdc.ca/en/articles-tools/business-strategy-planning/manage-growth/gearing-up-growth-simple-steps-set-up-business-processes ："Review your business to identify areas where it is too reliant on you, an employee, a supplier or a customer."
- BDC 同頁："As a business expands, it becomes increasingly difficult to manage using informal and unwritten rules kept in your head."
- BDC 營運持續計畫 https://www.bdc.ca/en/articles-tools/business-strategy-planning/manage-business/business-continuity-8-steps-building-plan ："Develop training and cross-training plans."
- SBA https://www.sba.gov/business-guide/manage-your-business/prepare-emergencies ："Identify and document critical business functions and processes"（講的是災害復原）
- 威斯康辛大學推廣部（對象是農場）https://farms.extension.wisc.edu/planning-for-a-labor-disruption ："Identify employees responsible and employees that are backups for each task."

不要寫：客人數、節省時間、任何效果數字、「唯一」「第一個」。「兩人以上」是本產品的門檻，不是上面機構的標準。

## 5 沒做、沒測
- 沒做：帳號、雲端同步、多店、排班、請假申請、通知、一次多天、技能到期／證照。
- 勾選「誰不在」不儲存，重新整理就清掉（只存在記憶體，每個日期各自記）。
- 沒測：真人使用者、實體印表機、iOS Safari、Firefox、實體手機、螢幕報讀軟體。列印只用 Chromium 產 PDF 驗過（Letter）。
- 意見表單的送出要靠正式網站的伺服器，本機未測。
- 未查：見第 2 節。
