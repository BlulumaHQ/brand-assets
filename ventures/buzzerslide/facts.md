# Buzzerslide facts

查證日期一律 2026-12-29。「已開頁確認」= 用網頁擷取工具讀到該頁內容（英文原句是工具回傳的引文）；「只看搜尋摘要」另外標。

## 1 名字、一句話、給誰、怎麼用

- 名字：Buzzerslide（slug：buzzerslide）
- 一句話（中）：照你的語速算出，鈴響時你停在第幾張、講到哪一句，要刪幾個字。
- 一句話（英）：See which slide, and which sentence, you will be on when your pitch time runs out.
- 給誰：第一次上創業比賽或 demo day、有 3 或 5 分鐘硬限制的創辦人。
- 怎麼用：貼上講稿分成投影片 → 量自己的語速 → 看答案與刪字數 → 大聲練習並按鍵換頁 → 列印或複製講者小抄。

## 2 對手

| 對手 | 定價 | 抱怨或限制 | 網址 | 確認方式 |
|---|---|---|---|---|
| PowerPoint Rehearse Timings | 該頁沒寫價格 | 頁面提醒：儲存的時間可能讓正式播放自動換頁。它記的是實際練習時間，不是從講稿推算。 | https://support.microsoft.com/en-us/office/8424270a-d865-4aed-a321-1d2dd656381a | 已開頁確認 |
| PowerPoint Speaker Coach | 頁面寫不需訂閱（free preview），要 Microsoft 帳號 | 要麥克風和網路，語音送到 Microsoft Speech Services；只支援英文；報告關掉就消失 | https://support.microsoft.com/en-us/topic/cd7fc941-5c3b-498c-a225-83ef3f64f07b | 已開頁確認 |
| Orai（練口說 app） | 免費下載；月 $12.99、年 $49.99、終身 $99.99 | App Store 評論：操作卡、widget 壞、分析失敗要重錄、分數怎麼算不清楚 | https://apps.apple.com/app/id1203178170 | 已開頁確認 |
| Slide Rehearsal Timer（桌面，讀 PDF） | $19 一次買斷，無試用 | 官網自述限制：不讀講者備忘稿、不算 WPM、不跨電腦同步。使用者抱怨：未查到 | https://flaviocopes.com/apps/slide-rehearsal-timer/ | 已開頁確認 |
| Pitch Mode: Rehearse & Present（iOS） | 免費一份，解鎖 $7.99 | 需 iOS 27；不支援動畫與嵌入影片。評分不足 | https://apps.apple.com/app/id6821425392 | 已開頁確認 |
| 免費字數換時間計算機（例 Teleprompter.com） | 頁面沒列價 | 只給總時間或「可放幾個字」，頁面沒有說會標出停在哪句 | https://www.teleprompter.com/tools/words-to-minutes | 已開頁確認 |

試算表做法的使用者抱怨：未查到。

結論：
- 抄：每張時間目標、按鍵換頁、一次能看到計畫對實際。
- 避開：要麥克風、要帳號、要裝軟體、分數看不懂。
- 不一樣：不用練一次就能從講稿推算停在哪一句、要刪幾個字；不錄音、資料留在裝置。（只能說「我們看過的這幾個沒有看到」，不可以說市面上沒有。）

## 3 查名結果（初步查名，不是商標律師檢索）

定案：**Buzzerslide**（第一個候選，沒查到同名同類產品，後面四個沒有再查到底，僅各做一次搜尋）。

| 查詢字串（WebSearch） | 最接近的結果 | 判斷 |
|---|---|---|
| "Buzzerslide" app presentation | Gamma 的 buzzer 簡報範本 https://gamma.app/templates/buzzer；Gameshow Buzz Button https://apps.apple.com/app/id368599059 | 無同名 |
| "Buzzer Slide" company OR software OR quiz buzzer slide app | 一批搶答器 app（例 https://apps.apple.com/us/app/id6478406658） | buzzer 單字常見於搶答器，類別不同 |
| Buzzslide app OR company slides | Google Slides、Slyde https://apps.apple.com/app/id6762256929 | 沒查到叫 Buzzslide 的簡報產品 |
| buzzer app pitch presentation timer demo day | Pitch Timer https://apps.apple.com/us/app/pitch-timer/id6443775567 | 同類但名字不像 |
| Buzzerslide Facebook OR Google Play | Play 上 Buzz 開頭的開發者帳號 | 沒查到同名 |
| "Cutoff Slide" app presentation timer | 各種簡報計時器 | 未採用（排在後面） |
| "Mid Sentence" app speech presentation company | 多個口說教練 app | 未採用 |
| "Slide Nine" app OR company presentations pitch deck | Pitch https://pitch.com/ 等 | 未採用 |
| "Time's Called" app presentation timer pitch | Pitch Timer、Pitch Time | 未採用 |

「slide」是簡報類通用字，名字整體的辨識度靠 Buzzerslide 合寫。App Store / Google Play / Facebook 站內搜尋：未查（只有網頁搜尋）。網域：未查。與指定的既有名字清單比對：不相同、不相近。

## 4 計算規格

單位：時間一律用「1/語速 秒」的整數單位（下稱 u）。語速 w（每分鐘字數），一個字 = 60u，一秒 = w u。全程整數運算。

### 欄位範圍
時間限制 1 到 7200 秒（輸入 分:秒；不帶冒號的數字只有 1 到 20 當分鐘，大於 20 要求改寫成 分:秒；欄位下方即時顯示換算，如「= 1 minute 30 seconds」）。語速 60 到 400 整數，超過 260 只提醒。換頁停頓 0 到 60 整秒。保留秒數 0 到 7199；大於或等於限制時在該欄顯示錯誤並收起答案，不自動改數字。每張額外秒數 0 到 3600 整秒。每份最多 100 張，每張講稿最多 80,000 字元。

### 切字
1. 不含巢狀方括號的 `[...]`（自己的筆記）整段當空白，不算字。
2. 分隔字元：tab、換行、垂直 tab、換頁、CR、空格、U+0085、U+00A0、U+1680、U+2000 到 U+200B、U+2028、U+2029、U+202F、U+205F、U+3000、U+FEFF、en dash U+2013、em dash U+2014、刪節號 U+2026。
3. 中文字（U+3400–4DBF、4E00–9FFF、F900–FAFF、20000–3FFFF）一個字算一個字，前後不需空格。
4. 其他連續的非分隔、非中文字元是一段；段內三個以上連續句點 `...` 也當分隔（切開後的 `&` 照第 5 條算）。
5. 一段裡至少有一個 Unicode 字母或數字（類別 L 或 N）才算 1 個字；單獨的 `&` 算 1 個字。純標點、純 emoji 不算。
6. 連字號詞、縮寫（e.g.、U.S.、don't）、數字（2026、$4.5M、3.5）各算 1 個字。

### 時間線
每張長度 d = 字數×60 + 額外秒數×w。順序是先講字，再跑額外秒數。第 i 張結束後、第 i+1 張開始前加停頓 p×w（共 N−1 次）。總長 T = Σd + (N−1)×p×w（0 張為 0）。限制 L = 秒數×w；目標 G = (秒數 − 保留)×w。

### 狀態
T > L：超時。T = L：剛好。T < L：有剩。

### 時間到時停在哪（只在超時）
取開始時間 < L 的最後一張（第 i 張），into = L − 開始。講完的字數 k = min(字數, floor(into/60))，講到一半的字不算。
- into > d：在換頁停頓中（「as you leave slide i」）。
- 否則 k = 字數 且 into > 字數×60：在這張的額外秒數中。
- 否則：在講字（k = 0 時寫「before you finish its first word」）。剛好 into = d 仍算這一張。
引用句：這一張裡到第 k 個字為止的最後最多 5 個字，取原文子字串；去掉方括號筆記、空白併成一個、去掉結尾標點 `. , ; : ! ? " ' ” ’ ) ] 。 ， ！ ？ ； ： 、 」 』 ）`；超過 80 個字元只留最後 80；前面還有字或被截短時開頭加「…」。k = 0 不引用。
沒講到的字 = 全部字數 − 前面各張字數 − k。

### 刪字
要刪字數 = T > G 時 ceil((T − G)/60)，否則 0。要刪字數 > 全部字數 = 刪字救不了。要刪字數 > 非 must say 各張字數總和時另外提醒。

### 顯示進位
總長（finish）無條件進位到秒；剩餘 = floor((L−T)/w) 秒（0 秒寫「under a second」）；超時 = ceil((T−L)/w) 秒。所以 finish + 剩餘 = 限制、finish − 超時 = 限制。每張開始時間 = floor(開始/w)。每張顯示長度 = 下一張的顯示開始 − 本張顯示開始（最後一張 = finish − 本張開始），含換頁停頓，所以各張長度加起來等於 finish。主表、拿掉某張清單、練習的 planned 都用這個長度。沒講到的字為 0 時不寫。

### 拿掉某張
只列非 must say 且長度 > 0 的張，依長度由長到短，同長則較前面的先。拿掉後 = T − d − p×w（只有 1 張時為 0），顯示無條件進位；≤ G 算放得下。只是排序，不替使用者決定。

### 語速量測
碼表（Date.now 時間戳，毫秒），不錄音、不用麥克風。WPM = 字數×60000/毫秒，四捨五入。文字少於 30 字不收；低於 60 或高於 400 不收並說明原因；261 到 400 收下但提醒。量到一半重新整理會說明已取消。

### 練習
每按一次記一個時間戳。每張實際 = 相鄰時間戳相差（含換頁停頓與額外秒數）。計畫 = 主表的顯示長度。下一張 900 毫秒內的重複按不算；「Previous slide」拿掉最後一個時間戳；丟棄和 Esc 先問。整場走完時可算實際語速 = 全部字數×60000/(總毫秒 − (Σ額外 + Σ停頓)×1000)，四捨五入，前提是整份講稿念完、停頓照計畫；超出 60–400 或字數 < 30 不提供套用。每份保留最近 5 次。進行中的練習存在 localStorage，重新整理後可接回；存不進去時用記憶體繼續（重新整理就沒了，畫面會說）。

### 貼稿
空行分張；開頭是「# 」到「###### 」的行也開始新的一張。只有標題、沒有內文的段落，標題併到下一段；下一段也有自己的標題或沒有下一段時，略過並在預覽列出。有 --- 行時只用 --- 分（單獨標題段一樣併到下一段）。目前簡報含示範投影片（或沒有簡報）時，預設建立新簡報：名稱必填、沒有日期、沿用目前的限制、停頓、保留秒數。

### 復原與連點
復原最多 20 步，每步只還原自己那一件，重新整理後清單歸零。新增類的復原遇到內容已改就保留不刪。匯入的復原會保留匯入後新增或改過的簡報。移除類按鈕按過後，同一位置的點擊要等指標移開超過 28px 或 1.2 秒才接受；鍵盤同類動作 1.2 秒內不重複。

### 活動日期
只顯示還有幾天，用本地日期的年月日相減，只接受 2000 到 2100 年。

## 5 產品真實功能

- 多份簡報：名稱、活動日期（可空）、時間限制、語速、換頁停頓、保留秒數、投影片（標題、講稿、額外秒數、must say），可上下移動、刪除。
- 多層復原（最多 20 步），「Undo last change」按鈕固定在 Your data 區。
- 主答案一句話（超時、剛好、有剩），附要刪幾個字；刪字救不了時直接說。
- 時間條與鈴響位置、停在哪張的講稿（鈴響後的字劃掉）、每張開始時間、長度、字數。
- 非 must say 的張由長到短，各附拿掉後的結束時間。
- 量語速（104 字自寫英文短文，或自己的某一張）。
- 練習模式（大字計時、空白鍵換頁、重新整理可接回、最近 5 次、套用實際語速）。
- 貼整份講稿分頁、先預覽再加入。
- 講者小抄（複製、列印）。
- 匯出／匯入備份（匯入前驗證、確認、可復原）。
- 示範資料（虛構的花店冷藏庫警報案例），可一鍵清除。

沒有做：不錄音、不分析語調或贅字、不讀 pptx/PDF、不顯示投影片畫面、沒有帳號或跨裝置同步、不支援動畫點擊計算、日文假名與韓文沒有特別規則、手機螢幕不休眠功能沒有做、離線安裝沒有做。

## 6 貼文與網站用的事實

### 貼文 1（新 logo，只給品牌故事素材）
Buzzer（比賽的鈴）加 slide（投影片）。問題很具體：鈴響的那一刻你在哪一張。不提 logo 設計理由（還沒有 logo）。

### 貼文 2 知識：簡報語速
- VirtualSpeech：「Presentations: between 100-150 wpm for a comfortable pace」https://virtualspeech.com/blog/average-speaking-rate-words-per- （已開頁確認；同頁另寫 "roughly 120 to 160 wpm for most presentations"，兩個範圍要一起講或只引一個並具名）
- 墨爾本大學學生學習資源：目標「approximately 150 – 160 words per minute」https://students.unimelb.edu.au/academic-skills/resources/communicating-in-class/presentations/speaking-clearly （已開頁確認）
- YC：「We advise founders to speak unnaturally slowly, especially if they talk fast habitually.」https://www.ycombinator.com/blog/guide-to-demo-day-pitches/ （已開頁確認）

### 貼文 3 知識：真實的時間規定
- Diamond Challenge 2026-27（德拉瓦大學）：「Pitches are strictly limited to 5:00 minutes utilizing a pitch deck recommended to be no more than 15 slides.」問答 3 分鐘。https://horn.udel.edu/hubfs/2027%20Diamond%20Challenge/26-27%20Diamond%20Challenge%20Rules.pdf （已開頁確認；適用高中生賽事，發文前看一次參賽資格寫法）
- 曼尼托巴大學 NVC 規則：「All times are strictly enforced—once the buzzer sounds, teams and judges must immediately stop speaking.」該賽簡報 15 分鐘。https://umanitoba.ca/asper/sites/asper/files/2026-03/nvc-official-rule-document.pdf （已開頁確認）
- TechCrunch Startup Battlefield：Top 20 各 pitch 6 分鐘加問答（擷取工具回的是改寫，不是原句）。https://techcrunch.com/startup-battlefield/about/ （已開頁確認，非逐字）
- 提醒：每個比賽不同，以主辦單位當年規則為準。

### 貼文 4 知識：練習時量什麼
- 墨爾本大學：「Identify a section of your talk which is about 150 words long, and make sure it takes you at least a minute to deliver it.」（同上網址，已開頁確認）
- PowerPoint 的 Rehearse Timings 會記每張花多久和總時間。https://support.microsoft.com/en-us/powerpoint/training/rehearse-and-time-the-delivery-of-a-presentation （已開頁確認）
- YC：「Practice in front of people who will give you honest, unvarnished feedback.」（YC 網址同上，已開頁確認）

### 貼文 5 製作故事（只寫真的發生的）
- 我們另外用 Python 照規格寫一份獨立計算，跟頁面比 3,028 組簡報案例與 4,000 組隨機文字。
- 第一次比對，4,000 組文字有 6 組不一樣：三個點後面接的「&」被漏數。修掉後 4,000 組全部一致。
- 時間全部用整數單位算（1 個字 = 60 單位），避免小數誤差讓「剛好講完」判錯。這是設計決定，不是抓到的 bug。

### 貼文 6 產品畫面
示範資料的實際輸出（虛構案例，要標 example）：3:00 限制、130 wpm、405 字 → 「The buzzer goes on slide 8 of 10, right after “…became our first two customers”.」會在 3:36 結束，超時 0:36，74 字沒講到，要刪 89 個字（保留 5 秒）。截圖檔：_check/app-390.png、_check/app-1440.png。

### 貼文 7 邀請試用
Early test，測試期間免費。請大家回報缺什麼。不寫未來價格、不寫使用人數。

## 7 常見問題

1. Does it record me? No. The speed test is only a stopwatch. The microphone is never used.
2. Where is my script stored? In this browser on this device. It is not uploaded. Download a backup to move it. (The feedback form sends only what you type into it.)
3. How accurate is it? It is arithmetic on your word count and speed. Nerves, laughs and clicker trouble change real timing, so practise out loud and keep some spare seconds.
4. Can I use Chinese? Yes, each character counts as one word. Measure your speed on your own Chinese slide.
5. Why is a number only one word? We cannot know how you will say it. Write it the way you say it for a closer result.

## 8 限制與免責句

- Buzzerslide gives an estimate, not a guarantee. Check your event's own timing rules.
- 清除瀏覽器資料會刪掉內容；私密瀏覽可能存不住。
- 時間限制要寫成 分:秒；只打 1 到 20 會當分鐘。
- 練習模式的切換以按鍵時間為準；手機鎖屏後回來時間仍照時間戳計算。
- 未測：Safari、Firefox、實體 iPhone/Android、螢幕閱讀器、實際紙本列印。
