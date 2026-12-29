# Pleatround — facts

查詢日期 2026-12-29。網頁內容是透過搜尋與讀取工具看到的，部分是工具快取的舊副本，引用前請再點開確認。

## 1 對手

| 名稱 | 網址 | 看到的價格 | 看到的抱怨 |
|---|---|---|---|
| MaintainX（通用維修管理 CMMS） | https://www.capterra.com/p/179296/GetMaintainx/pricing | Essential $25／人／月，Premium $75／人／月，Enterprise 另議；有免費版 | 使用者原句 "There is no option for a shared license or low usage license." |
| UpKeep（CMMS） | https://www.capterra.com/p/145635/UpKeep/reviews/Capterra___1470387/ | Essential $20／人／月起，Premium $55／人／月 | Capterra 彙整：per-user 費用隨人數上升、有當機與錯誤回報（工具轉述，非使用者原句） |
| FilterFresh（iPhone 濾網提醒） | https://apps.apple.com/ca/app/filterfresh/id761966711 | 免費＋內購（列出 monthly $2.99、annual $19.99 等） | 評論原句 "There is no way to back up added filters to drop box and email."（2015）；"The app sends notifications at 5am that wake the whole family every day."（2023） |
| Taskade「HVAC Filter Rounds for Property Managers」範本 | https://www.taskade.com/apps/all/hvac-filter-rounds-for-property-managers-filter-size-per-unit-change-dates-and-the-filters-to-buy-0s2bi4bqabmbk6rs | 複製免費；AI 功能用方案的點數 | not found |
| Filter Smart（掃 QR 記錄換濾網，公寓／多戶） | https://apps.apple.com/us/app/filter-smart/id6746522124 | 免費；需要 Community ID | not found（只有 1 個評分，沒有看到文字評論） |

另看到 ServiceTitan 的免費紙本紀錄範本：https://www.servicetitan.com/templates/hvac/filter-change-log（要填表寄 email 取得）。

三行結論
- 抄：每台設備記尺寸與日期；一次看出這輪要做哪些；可以備份帶走。
- 避：按人頭月費的整套系統；沒有備份；吵人的推播通知。
- 不同：只做「下一輪」：要去哪幾台、每種尺寸帶幾片、扣掉庫存後買幾箱；免帳號，資料留在本機瀏覽器。

## 2 查名結果（name_check）

選定：**Pleatround**（slug `pleatround`），第一個候選就沒有撞名，其他四個候選沒查。

搜尋過：`"Pleatround" filter`、`"Pleatround" app OR company`、`"Pleatround" company`、`Pleatround App Store Google Play Facebook`、`"Pleat Round" air filter company`、`"pleat" filter maintenance app name "round" pleat software`、`Pleat air filter tracking app`、`"Round" maintenance rounds app filter change rounds software name`、`Pleatco filtration company what they make`。

看到最接近的：
- Pleatco（Pentair 旗下，泳池／spa 濾芯製造商）。同樣以 Pleat 開頭、同屬「濾材」大類，但賣的是濾芯，不是排程工具，後半字不同。
- Pleatpack（背包）、Pleat（紗麗與穿搭 app）：類別不同。
- mRounds（Innovapptive 的工廠巡檢 app）：只有 Round 一字相同。
- 沒看到任何叫 Pleatround 的產品、公司或 app。

未查：商標資料庫、網域註冊、各社群帳號是否可註冊；App Store／Google Play／Facebook 只透過網頁搜尋，沒有進各站內搜尋。
這是初步查名，不是商標律師檢索。

## 3 產品做什麼、給誰

給一個人顧 5 到 40 台空調箱或屋頂機的維修人員（教會、學校、小辦公樓）。回答一件事：下一輪換濾網要去哪幾台、每種尺寸帶幾片、扣掉架上庫存後要買幾箱。

核心規則（白話）
- 每台設備：名稱、位置、備註；一種或多種濾網（寬×高×厚，英吋，可小數；等級文字如 MERV 8 可不填；片數）；週期（月或天）；上次更換日（可填「不知道」，算現在到期，另外列出）。
- 下次到期＝上次更換＋週期；加月份遇到沒有的日子就用月底（1/31 加一個月是 2 月最後一天）。
- 「這一輪」＝指定日期（預設今天起 14 天）以前到期的全部。
- 16×20 和 20×16 算同一種；厚度分開；等級分開（忽略前後空白和大小寫；"MERV8" 和 "MERV 8" 視為不同）。
- 要買＝max(0, 需要 − 架上)；有填每箱片數就進位成整箱，沒填就算單片；顯示這輪之後剩幾片。
- 按「Mark changed」：記錄日期、從架上扣片數（不會扣到負數，會告訴你少了幾片）、留歷史、可復原。
- 刪除有歷史紀錄的設備會先在頁面上確認；最近刪除的 10 台可在「Recently deleted」還原。
- 備註會印在巡檢單和複製文字上。
- 架上數量只有你自己填了才算你的（換濾網扣數、只改每箱片數都不算）；沒填顯示「on hand not entered」，按 0 計。
- 改「Last changed」使它和本輪的標記不同：該標記從歷史移除、扣掉的片數放回架上（之後手動填過或清掉的數量不動），畫面會說明。一輪結束後，只有把日期改得更早才會移除原標記。
- 只要「下次到期 ≤ 指定日期」，設備就會在要去清單和訂購清單。唯一例外：它在目前這一輪已標記更換、指定日期還是這一輪開始時的日期、而且這一輪還沒結束。此時畫面、複製文字、列印都會寫一行「changed …, due again …, before your round date」和尺寸片數，不會默默消失。到期日當天（含）一定回到清單。
- 一輪在第一次標記換濾網時開始，指定日期固定在當時的日期。結束條件：該日期過了；全部做完後換日；使用者改了指定日期；按「Start a new count」。
- 進行中的一輪，指定日期不會每天往後移；一輪結束後回到「今天起 14 天」。
- 補登比目前紀錄更舊的日期：只進歷史，不改上次更換日、不動庫存。同一天不能重複登記。未來日期不接受。
- 可列印巡檢單（有勾選格）和訂購清單，或複製成文字；可匯出／匯入備份。

限制：週期是使用者自己決定的，請查設備手冊。只用英吋。不量壓差、不管濾網狀況、不提醒、不下單、不比價。

## 4 可用在貼文和網站的事實

- ENERGY STAR（住家情境的建議）https://www.energystar.gov/saveathome/heating-cooling/maintenance-checklist ："Inspect, clean, or change air filters once a month in your central air conditioner, furnace, and/or heat pump."
- 同上："A dirty filter can increase energy costs and damage your equipment, leading to early failure."
- Smart Church Solutions https://www.smartchurchsolutions.com/resources/blog/the-basics-of-changing-hvac-filters/ ："The answer depends on a few key factors, but for most churches, you should plan on every 2-3 months with a few caveats:"（這是該公司的看法，不是標準）
- 同上："The filter size is printed on the frame (e.g., 16x25x1)."
- 同上："Mark your calendar or use a facility management tool like eSPACE to track when filters need to be changed next."
- 「16×20 和 20×16 會合併成同一行」：產品本身的功能。
- 「扣掉架上庫存後，告訴你要買幾箱」：產品本身的功能。
- 「換完一台，訂購清單只算還沒換的」：產品本身的功能。
- 「資料只存在這台裝置的這個瀏覽器，免帳號；表單欄位另外送出」：產品本身的功能。
- 「範例資料的架上數量不會套用到你自己新增設備用到的尺寸；你沒親自填過的數量，清除範例時一起清空」：產品本身的功能。
- 「標記換好的設備，如果在你指定的日期前又會到期，清單會另外寫出它的下次到期日、尺寸和片數」：產品本身的功能。
- 「早期版本把剛換過的設備藏太久，兩週後已經到期卻顯示沒東西要買；審查時抓到，已改並加測試」：我們在測試時真的發現。

不要寫：使用者人數、省了多少錢或時間、任何客戶或評價。都沒有。

## 5 沒做的事和限制
- 沒有真人使用者試用；沒有在實體手機、Safari、Firefox 測過（只用 Chromium，390／360／1440 寬）。
- 列印只用瀏覽器模擬看過，沒有實際印紙。
- 螢幕閱讀器未測。
- 沒有公制尺寸、沒有多人同步、沒有提醒通知。
- 兩個分頁：會讀取對方的新資料再寫入；另一分頁改動後，原本的 Undo 會撤掉。
- Undo 提示列只能復原最後一個動作；較早的換濾網紀錄用該設備的「Undo last change」。用它復原範例設備時，若之後沒有改過，會回到範例狀態（Clear 會一起清掉）。
- 改指定日期會結束進行中的一輪（即使改回原日期也不會恢復），已換但在新日期前又到期的設備會回到清單。在日期欄逐段打字時，中途出現的有效日期也算改日期。
- 事後手動改過的庫存數，復原換濾網時不會加回（畫面會說明）。
- 剪貼簿不可用時改顯示文字框讓使用者自己複製。
- 回饋表單的送出由伺服器接上，本機沒測。

## 6 建議文案
- title：Pleatround: filter round list for rooftop units
- description：See which units are due, how many filters of each size to carry, and how many cartons to buy after what is on your shelf. Free while we test.
- what_zh：列出下一輪要換濾網的設備、各尺寸要帶幾片、扣掉庫存後要買幾箱。
- Facebook category：Software, Product/service
- bio：Filter rounds for small buildings: units to visit, filters to carry, cartons to buy.
- usernames（是否可註冊：未查）：pleatround, pleatroundapp, getpleatround
