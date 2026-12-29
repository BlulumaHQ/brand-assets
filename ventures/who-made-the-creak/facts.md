# Who Made the Creak（slug: who-made-the-creak）

查證日期：2026-12-29。引文是讀頁工具回傳的原句（部分頁面是它的快取副本）；發文前建議人工開頁再對一次。

## 1 對手

| 對手 | 價格 | 限制 | 原句 | 抱怨 |
|---|---|---|---|---|
| [Asset Credits & License Generator](https://mtw1man2.itch.io/asset-credits-license-generator-organize-attribution-before-release)（離線 HTML，通用素材） | 特價 $1.66 USD 起（原 $2.49） | 頁面沒寫數量上限 | "This is not legal advice." / "should always review the original license terms for each asset." | 查無（頁面沒有留言） |
| [Jam Credits](https://atombossware.itch.io/jam-credits) | 自由定價 | 不自動存檔 | "Name your own price" / "No autosave." | 查無 |
| [Asset Credit Keeper](https://duanqiaoyanyu.itch.io/asset-credit-keeper)（瀏覽器擴充） | $3.00 USD 起 | 免費版一個專案；要手動安裝 | "$3.00 USD or more" / "US$3 once" | 查無 |
| [freesound-credits](https://lib.rs/crates/freesound-credits)（命令列） | 開源 MIT/Apache | 靠保留原檔名的 Freesound 檔案 | "A simple command line utility to credit Freesound samples in a usable markdown file" | 查無 |

三行結論：
- 學什麼：離線可用、直接輸出 CREDITS.txt / .md、可批次匯入、畫面寫明不是法律建議。
- 避什麼：沒有自動存檔、要安裝擴充或命令列。
- 哪裡不同：只做音效；逐筆列出缺哪一欄；依「遊戲會不會賣或有廣告」標出 NC；免安裝，在瀏覽器裡用。

另有 [Cerulean's Sound Searcher](https://github.com/CeruleanBlueSoftware/ceruleans-sound-searcher)（搜尋結果標題寫它搜 Freesound 並顯示授權與署名）：頁面因讀取服務限流沒讀到，未列入比較。

## 2 查名

定案：**Who Made the Creak**（第一候選）。這是初步查名，不是商標律師檢索。

- 查過（WebSearch，僅美國結果）："Who Made the Creak" app/game/sound、"Who Made the Creak" company、creak sound credits app App Store Google Play Facebook、"Made the Creak" sound credit game Facebook。
- 結果：沒看到同名產品。含 Creak 的有遊戲 [Creaks](https://apps.apple.com/us/app/creaks/id1466040723)（Amanita Design，解謎遊戲）和幾個吱嘎聲音效 App（例如 [Door Creak Sounds](https://play.google.com/store/apps/details?id=apps.infinite.doorcreaksound&hl=en_US)），類別都不是授權/署名整理工具。
- 與 ventures/ 現有資料夾名稱沒有相近者。
- 未查：商標資料庫、網域、社群帳號名稱；其他四個候選名沒查。

## 3 產品做什麼

給一個人做遊戲（game jam、小品）、從 Freesound 這類網站抓音效的開發者。記下每個音效的作者、來源、授權、改過什麼，看出哪幾筆缺資料、哪幾筆賣之前要再看，產出遊戲內名單、CREDITS.txt、CREDITS.md。

規則（完整版在 test/SPEC.md）：
- 專案最多 5 個，每個專案自己的音效最多 300 筆；Sold or ads = Yes / No / Not sure。
- CC BY 4.0/3.0、BY-NC 4.0/3.0、Sampling+ 1.0：缺 title、author、source URL 任一項是 Missing info。I don't know yet 一律未完成。
- BY-NC：Yes 和 Not sure 標 Check before you sell（措辭不同）；No 只留提示。Sampling+ 一律標 Check。
- CC0 不要求署名；預設一起感謝（可關），沒填作者的 CC0 不列並在畫面點名。
- My own 不列；Bought/other 要填授權名稱並回答 needs credit（Yes / No / Not answered，預設未回答＝Missing info），答 Yes 才列。授權名稱寫到 NC / non-commercial 而遊戲要賣，同樣提醒。
- 沒列入名單的一律點名。認不出的授權原文保留並顯示。
- 「會賣嗎」包含廣告、內購、贊助、替公司做。
- 批次貼上支援逗號或 Tab、表頭任意欄序；沒加進去的列留在輸入框。
- 缺資料的不列入名單，畫面上方寫幾筆、哪幾筆。
- 重複：同來源網址或同檔名，只提示不刪。

限制：只整理使用者自己填的內容，不判斷填得對不對，不給法律建議；跟 Freesound、Creative Commons 沒有關係；不連網、不查網址（只有頁尾意見表單會送出）；資料只存在這個瀏覽器。

## 4 貼文和網站可用的事實

署名與授權（官方原句）：
- CC 的 TASL：[Reusing CC-Licensed Content](https://creativecommons.org/reusing-cc-licensed-content/)。"Include a URL or hyperlink of where the work resides." / "You must specify which CC license was applied to the work you are reusing." / "If a title is not provided, there's no need to mention the title."
- "All CC licenses require users to attribute the creator of licensed material."（[CC FAQ](https://creativecommons.org/faq/)）。同頁：4.0 之前的版本要附作品標題，4.0 不強制但建議附（此點是讀頁工具的轉述，不是原句）。
- BY 4.0 改過要註明："indicate if You modified the Licensed Material and retain an indication of any previous modifications"（[BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en)，Section 3）。
- BY 3.0 可商用："for any purpose, even commercially." / "You must give appropriate credit, provide a link to the license, and indicate if changes were made."（[BY 3.0 deed](https://creativecommons.org/licenses/by/3.0/deed.en)）
- NonCommercial 定義："NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation."（[BY-NC 4.0 legal code](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en)）
- BY-NC 3.0："primarily intended for or directed toward commercial advantage or private monetary compensation"（[BY-NC 3.0 legal code](https://creativecommons.org/licenses/by-nc/3.0/legalcode.en)，是被禁止的用途）
- CC0："for any purpose whatsoever, including without limitation commercial, advertising or promotional purposes"（[CC0 legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en)）
- Sampling+ 衍生作品限 "good-faith partial or recombined usage"、"highly transformative"（同一 legal code）；原音原樣散布限非商業（"primarily intended for or directed toward commercial advantage or private monetary compensation" 的用途不行）。
- Sampling+："All advertising and promotional uses are excluded from the above rights."（[Sampling+ 1.0 legal code](https://creativecommons.org/licenses/sampling+/1.0/legalcode)；例外是宣傳自己做出的衍生作品和作者身分。此授權 2011-09-12 已停用）

Freesound（[FAQ](https://freesound.org/help/faq)）：
- CC0："you can't claim you are the author!"
- Attribution："you should always mention the original creators of the sounds when you use them."
- NonCommercial："you can't earn any money with the piece of work you create!"
- 目前 FAQ 講 CC0、BY、BY-NC（連到 4.0）和舊的 Sampling+ 1.0；沒提 3.0。舊音效仍可能是 3.0：論壇有 [CC-BY 3.0 上 Steam 的討論](https://freesound.org/forum/legal-help-and-attribution-questions/41580/?page=1) 和 [BY 3.0/4.0 署名回覆](https://freesound.org/forum/freesound-project/44931/)（"for an ideal attribution of BY 3.0/4.0 material It's recommended to use the TASL approach..."）。這是使用者發言，不是官方規定。
- 使用者的顧慮（論壇原句）："I don't want to open myself up for any chance of a lawsuit, even if it's small,"

產品本身的功能（可直接寫）：
- 一行一個音效批次貼上，先預覽，錯的行寫行號和原因，沒加進去的留在輸入框。
- 認不出的授權文字或沒寫版本，設成 I don't know yet，不猜版本。
- 列出每筆缺哪幾欄；一鍵複製或下載三種名單。
- 匯出/匯入 JSON 備份；可多步復原。
- 目前是早期測試版，測試期間免費。

不要寫：保證合法、可安心販售、唯一、第一個、任何使用者數字或評價。

## 5 沒做、沒測

- 沒讀到（讀頁權限請求逾時，依指示沒重試）：[TASL wiki 頁](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution)、[BY 4.0 deed](https://creativecommons.org/licenses/by/4.0/)、[BY-NC 4.0 deed](https://creativecommons.org/licenses/by-nc/4.0/)、[CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/)。改用上面的 legal code 和 CC 的 Reusing 頁，所以沒有這三個 deed 的原句。
- 沒讀到：Sampling+ deed 的原句（只拿到轉述）、Cerulean 和另一個 itch 工具 Credits Ledger 的頁面。
- 沒處理 BY 4.0 3(a)(3) 作者要求移除署名、CC 各國版本（/3.0/us/ 等會當成認不出）、BY-SA / BY-ND（認不出）、DRM 平台與授權的關係。
- 遊戲內短名單沒有網址和授權連結（畫面提醒要另附 CREDITS 檔）；短名單不合併同作者。
- 沒做：真手機、Safari、Firefox、螢幕閱讀器；意見表單的伺服器端；真的系統剪貼簿（只測了失敗退路和訊息）。測試都在 Chromium。
