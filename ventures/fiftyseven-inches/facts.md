# Fiftyseven Inches（259）

查證日期：2026-12-29。
引文說明：網頁是透過擷取工具讀的（工具會摘要，有些頁面是它存的舊版本）；這個工作環境擋掉了直接下載，所以**引文沒有逐字比對過原頁**。貼文要放引號引文之前，請先開原頁核對一次。

## 1 對手

| 名稱 | 網址 | 價格 | 看到的抱怨或限制 |
|---|---|---|---|
| Hang-a-Pic（iOS） | https://apps.apple.com/us/app/hang-a-pic/id380232763 | US$4.99 | 商店說明寫可算最多 5 個不同寬度的框，只算水平間距、不算高度。以下是個別使用者評論的摘要，未逐字核對，不代表普遍情況，也沒有實機驗證，不可當引文使用：spencerhar（2025-03-16）抱怨不能指定自己要的掛法（例如一張框用兩個掛鉤）讓它計算間距；WileyRd756（2011）認為混合尺寸的選項不該放在這個 app 裡；TechDad18（2018）希望有格狀排法。 |
| HangItUp!（iOS） | https://apps.apple.com/ca/app/hangitup/id6755324227 | 免費；Pro 內購 2.99（加拿大區頁面顯示 $2.99） | 最多 5 張（"Calculate exact hanging points for up to 5 pictures on any wall."）；多面牆和儲存專案在 Pro。使用者評論：not found |
| UseCalcPro picture hanging calculator | https://usecalcpro.com/construction/picture-hanging-calculator | 頁面沒有標價（免費使用） | 只有一組框寬、框高和數量，看起來假設每張一樣大。使用者抱怨：not found |
| Toolstash picture hanging calculator | https://toolstash.com/calculators/picture-hanging-calculator | 網頁沒有標價 | 英寸、最多 4 排、每張可填尺寸。使用者抱怨：not found |
| Museum Height | https://museum-height.pages.dev/faq | not found | 預設 57 吋中心線。使用者抱怨：not found |

三行結論：
- 抄什麼：57 吋中心線當預設、以捲尺可以直接照做的數字呈現、可以印出或帶走。
- 避開什麼：只算左右不算高度、假設每張一樣大（UseCalcPro 看起來如此）。兩個掛點這點只有 Hang-a-Pic 的一則評論提到，不能拿來當對手缺點宣傳。
- 我們哪裡不同：一排大小混合的框，每一根釘子直接給「離左端多遠、離地多高」，支援兩個掛點、保留不掛的區域、勾選已標記的釘子、備份。這不代表市面上沒有別的工具做得到，我們只看了上面這幾個。

## 2 查名結果（name_check，2026-12-29）

**這是初步查名，不是商標律師檢索。**

1. **Wiredrop：淘汰。** 搜過："Wiredrop" app OR company、"Wiredrop" picture hanging frames、"Wire Drop" company hanging systems OR art OR gallery、Wiredrop Google Play OR Facebook OR company、"wire drop" picture frame measurement calculator app、"drop" picture hanging app。App Store 有同名的 WireDrop（USB 傳檔工具，不同類別，https://apps.apple.com/pl/app/wiredrop/id6480213232）；更關鍵的是同一類已有叫「Wire Drop Calculator」的掛畫工具頁（https://momaa.org/wire-drop-calculator-precise-art-hanging-adjustment-tool/），"wire drop" 是這行的量測用語。判定同類撞名（偏保守）。
2. **Fiftyseven Inches：採用。** 搜過："Fiftyseven Inches" picture hanging OR app OR company、"Fiftyseven Inches" company OR app OR gallery、"Fifty Seven Inches" app OR Facebook OR Google Play OR art hanging service、"57 Inches" app OR company picture hanging art brand、"57 inches" art installation company "Fifty-Seven Inches"、fiftyseven picture hanging app、"inches" picture hanging app name。沒看到同名的產品或公司。最接近：FiftySeven（設計公司，不同類別，https://www.designrush.com/agency/profile/fiftyseven）、Museum Height（同類，但名字不同，概念同樣來自 57 吋）。
3. Nailrow、Evenhang、Stretcherbar：未查（第一個乾淨的名字就採用）。

未查：商標資料庫（USPTO、CIPO）、網域是否可註冊、社群帳號是否可用、App Store / Google Play / Facebook 站內搜尋（只做了一般網路搜尋）。
名字的弱點：「57 吋」是掛畫界通用的說法，名字偏描述性，要註冊商標可能不容易。

slug：`fiftyseven-inches`

## 3 產品做什麼、給誰、核心規則和限制

給誰：每個月在咖啡店、圖書館、社區中心換牆上展覽的那個人。一面牆、一排大小不一的框。

做什麼：輸入牆寬和每張框的尺寸、掛點，得到每根釘子「離牆左端多遠、離地多高」，附按比例的圖、可勾選的清單、複製文字、列印。

規則（白話）：
- 對齊方式三選一：框中心在某高度（預設 57 吋／145 公分）、上緣對齊、下緣對齊。
- 間距二選一：「平均」＝每個空隙和兩端一樣寬；「固定」＝空隙固定、整排置中。
- 掛點：一個（正中）或兩個（對稱，填兩點距離）。「drop」＝框上緣到釘子實際托住位置的距離；鋼絲要先拉緊再量。
- 可設左右「保留不掛」的寬度，置中和平均都在剩下的牆面上算。
- 內部用精確數字算，只在顯示時四捨五入：吋到 1/16，公分到 0.1。換單位不改存下來的尺寸。
- 每一個顯示的數字（單項或合計）都是精確值只四捨五入一次，所以相等的東西顯示相同。檢查列用精確值比對並寫「adds up to the wall exactly」；畫面上四捨五入後的數字加起來可能差一點點，這時會註明：量每根釘子一律從左端量，不要累加空隙。
- 打字中的數值只做預覽，離開欄位、按 Enter、做下一個動作、切走或關閉頁面時才儲存；不能讀的輸入不會存。
- 預設掛高 57 in／145 cm 會跟著單位走，直到使用者自己輸入高度。切換時因為 57 in 是 144.78 cm，釘子會移幾公釐，勾選會清掉。
- 刪牆要先在頁面上確認；最近 5 筆刪掉的牆（或被匯入取代的資料）和最近 5 張刪掉的框可在「Recently deleted」還原。
- 日期欄是文字欄（YYYY-MM-DD），沒有跳出式月曆。
- 放不下會說超出多少、不給釘位；框底低於地面、兩掛點不小於框寬、drop 大於框高都會擋下。
- 某根釘子儲存後的位置改變時，它的勾才清掉，清掉後不會自己回來。版面暫時排不下（例如牆太窄、沒有釘位）時不清。
- 資料只存在這台裝置的這個瀏覽器；有匯出和匯入備份。（頁底的意見表單例外：按送出才會傳給我們。）

限制：只算位置。不知道你的牆是什麼材質、掛鉤承重、框多重。只排一排。一面牆最多 40 張框，最多 30 面牆。

## 4 貼文和網站可用的事實

1. Purdue 大學 Rueff Galleries 的掛畫指南用 58 吋當中心高度："American museums standard for hanging artwork is 58 inches on center." https://cla.purdue.edu/RueffGalleries/Forms/HangingGuide.pdf
2. 同一份指南的釘高公式："1/2 h + 58 – d = Nail height"。 https://cla.purdue.edu/RueffGalleries/Forms/HangingGuide.pdf
3. 鋼絲要拉緊量："Wire needs to be pulled tight when measuring as it would be when hanging on the wall." https://cla.purdue.edu/RueffGalleries/Forms/HangingGuide.pdf
4. AUArts 的掛畫指南給的是範圍："The rule of thumb most art galleries follow for hanging artwork is between 57 - 60 inches on center." https://auarts.ca/sites/default/files/2021-10/Gallery%20Standard%20Hanging.pdf
5. Apartment Therapy 的 57 吋說法："hang anything you like, any size you like, but hang it at 57″ on center." https://www.apartmenttherapy.com/how-to-hang-artwork-properly-57-inches-from-the-floor-6174
6. 產品本身的功能：大小混合的一排框，每根釘子給離左端距離和離地高度；兩掛點的框給兩根釘。
7. 產品本身的功能：放不下時直接說超出多少，不給一份錯的釘位。
8. 產品本身的功能：清單可勾、可複製成文字、可列印；釘子要移位時勾會自動消失。
9. 我們在測試時真的發現：每個數字各自四捨五入後，畫面上的部分加起來常常和牆寬差一點點（隨機產生的 2110 面可排的牆中有 1326 面至少有一處），所以頁面會提醒每根釘子從左端量。這些是隨機測試資料，不是真實使用者的牆。

注意：來源對高度說法不一（57、58、57–60 吋），貼文不要寫「57 吋是唯一標準」。

## 5 沒做的事和限制

- 沒有真人試用，沒有在實體牆上照清單掛過。
- 只在 Chromium（桌面模擬手機）測過；沒測真的 iPhone / Android、Safari、Firefox。列印只看過列印版面的模擬畫面，沒有真的印出來。
- 意見表單沒有送出測試（由伺服器接線）。
- 不做多排格狀、樓梯牆、斜牆、重量或五金建議。
- 「Undo」只有一層（最近一個刪除、勾選、清除範例或匯入）；重新整理後消失。匯入之後若又改了東西，匯入的 Undo 會失效。「Recently deleted」保留最近 5 筆牆（含匯入取代的資料）和最近 5 張單框。
- 打了字沒離開欄位就關頁或切走：可讀且該欄沒有錯誤的值會存；讀不懂或會出錯的不存。瀏覽器若直接被系統強制結束，可能來不及存。
- 很長的牆（例如 1000 吋、25 張）在手機上圖會很扁很小；數字清單不受影響。
- 「新增框」表單裡打錯字時，上方既有框的結果照常顯示（那張框還沒加進去）。
- 示範資料是虛構的（框名、尺寸），只用來展示。

## 6 建議文案

- title：Fiftyseven Inches: nail positions for a row of frames
- description：Enter your wall and frame sizes. Get how far from the left and how high from the floor every nail goes. Inches or cm, one or two hanging points.
- what_zh：幫每月換展的人算出一排大小不同的框，每根釘子要釘在哪裡。
- Facebook category：App page; Art; Community Service
- bio：Where each nail goes for a row of frames: from the left end and up from the floor. Early test.
- usernames：fiftyseveninches、57inches.app、fiftyseven.inches（可用性未查）
