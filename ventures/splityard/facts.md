# Splityard（slug: splityard）facts

## 一句話
- 中：把 2 到 5 家木料行不同單位的報價換成同一個算法，加上運費，看全跟一家買還是拆開買比較省。
- EN: Put lumber yard quotes priced per piece, LF, BF, MBF or bundle on the same footing, add delivery, and see whether to buy from one yard or split the order.

## 很窄的客人
1 到 3 人的露台和圍籬工班老闆（北美、英制），手上有 2 到 5 張木料行報價，單位不一樣，要決定這一單跟誰買。

## 對手（查閱日期 2026-12-29）
- 抄什麼：把報價行對回同一份材料清單再比（Field Materials 的做法）；比完能直接輸出清單（Contractor+ 有匯出材料清單）。
- 避開什麼：月費高、要 demo 或問價才能用、功能多到要學。
- 我們哪裡不一樣：不抓零售價、不做估價系統；只處理你手上那幾張報價的單位換算、運費、拆單，打開就能用。

出處
- Contractor+：搜零售商價格比價，最多選三家（Lowe's、Build.com、Ace、Menards），頁面顯示「0/25 searches used」，寫明建免費 Contractor+ 帳號可拿到更多搜尋（25 次看來是未建帳號時的上限，頁面沒明說）；頁面沒提單位換算。https://contractorplus.app/resources/material-price-comparison
- Buildxact：月費 Foundation $199、Pro $399、Master $599；有評論者嫌價格偏高。https://www.capterra.com/p/173135/buildXACT/pricing/ ；彙整提到價格偏高、偶爾變慢、學習曲線 https://www.getapp.com/construction-software/a/buildxact/reviews/
- Kojo：價格要問廠商；4 則評論中有人說進階功能難學、按尺寸搜尋會跳出多種尺寸。https://www.capterra.com/p/253456/Kojo/pricing/
- Field Materials：用 AI 做 bid leveling、把廠商報價行對到 RFQ 材料；該頁沒列價格，要申請 demo；對象是各類營造商。https://fieldmaterials.com/platform/quotes
- FieldCalc（文章自家推廣的換算 app，只讀了這篇文章）：提到 BF 和 LF 混淆會算錯錢。https://builtbyfieldlab-site.pages.dev/blog/board-feet-vs-linear-feet-explained/

## 查名（2026-12-29）
這是初步查名，不是商標律師檢索。
- 第一個候選 Splityard 通過，後面的 Stickfair、Yard Three、Boardfair、Twoyard 沒有逐一查。
- 查了（WebSearch）："Splityard" app OR company lumber／"Splityard"／"Split Yard" lumber company／Splityard app Google Play OR Facebook／SplitYard Facebook page／"Split Lumber" company OR app name／split lumber order app compare yards deck builder／"yard" app lumber quote compare／"Yard" lumber pricing app for framers／"Stickfair" OR "Split yard" lumber app "Splityard" trademark。
- 結果：沒看到叫 Splityard 的公司或 app。最接近的是分帳類 app（Splitty、Splity、Split Facil，類別不同），以及商標頁上的 SPLITWOOD、TIMBERSPLIT、SPLITMASTER 等（只看到搜尋摘要標題；不同名）。
- splityard.com 在 BrandBucket 掛售，$3,355 或月付 $322。https://www.brandbucket.com/names/splityard
- 未查：直接在 App Store、Google Play、Facebook 站內搜尋（只透過 WebSearch）；USPTO、CIPO 商標資料庫。
- 跟 factory/taken.txt 比對：沒有重複（Splityard 是本組指定候選）。

## 板呎算法出處
- NIST PS 20-25 American Softwood Lumber Standard（2025 年 1 月）2.2 節 Board measure：板呎用標稱尺寸相乘（標稱厚(in) × 標稱寬換成呎 × 長(ft)），等於 厚 × 寬(in) × 長(ft) ÷ 12。透過網頁摘要工具讀取，未逐字核對原 PDF。https://www.nist.gov/document/ps-20-25-final
- University of Wisconsin Extension：公式 厚 × 寬 × 長 ÷ 12，用標稱尺寸；刨光後的實際尺寸比標稱小。https://forestry.extension.wisc.edu/files/2023/05/fem_042.pdf
- 5/4 = 1.25。

## 產品真的能做的事（跟 app 一致；我們自己的產品測試）
- 存多個 job（名稱、日期），最多 30 個（滿了會提示）；每個 job 最多 60 行材料。
- 材料行：名稱、標稱尺寸（5/4x6、2x4、2x6、2x8、2x10、2x12、4x4、6x6、1x6 或自訂）、長度(ft)、支數。
- 2 到 5 家 yard：名稱、報價日、有效期（可空）、固定運費。
- 每行報價可選 each、per LF、per BF、per MBF、per bundle；bundle 只算整捆，顯示多出幾支；空白就是沒報。
- 第一屏給答案：最省的買法、含運費總額（未稅）、比最便宜的單一家省多少、每家買哪幾行。
- 可填「多跑一家至少要省多少」（預設 $0）。第一家以外每多一家至少要省這個數；同價選家數少的，再看 yard 順序。
- 沒有任何一家報價的行會點名，總額標 incomplete；缺行的 yard 不能當單一家選項，並列出缺什麼。
- 每行每家換成 per piece、per LF、per BF；最低的用文字標 LOWEST。
- 過期報價照算並標明。
- 每家一段純文字訂單（含工作名稱、job date）：先預覽再複製。列印版第一頁有工作名稱、job date、列印日期，有示範價時印「example prices, not market prices」；含答案、比較表、採購單。
- 頁首寫明給誰：For small deck and fence crews comparing lumber yard quotes.
- JSON 匯出、匯入（匯入前驗證並說明會取代什麼）。
- 存檔或備份裡單一欄位太長或格式怪時，只截短、清空或標錯，畫面列出是哪些，原始資料可下載；整份讀不回來時也可以下載原始資料。
- 資料只存在這台裝置的瀏覽器。

## 不能做的事
- 不比木料等級和含水率，請先確認報的是同一等級。
- 不算稅。
- 不處理免運門檻、最低訂購、分段運費（運費只有一個固定金額；要試免運就自己填 0）。
- 不提供任何市價；示範數字是編的範例（example prices, not market prices）。
- 不做 takeoff、cut list。不處理 plywood 等板材和五金。
- 不讀 PDF 或照片報價，要自己打。
- 沒有帳號、不跨裝置同步、不寄訂單。

## 示範資料（我們自己編的範例價，不是市價）
12 x 16 露台，8 行，3 家：A 每支、B 每千板呎、C 每英尺加一行整捆。拆三家 $1,828.25；最便宜單一家 Yard B $2,034.18；省 $205.93（含運費、未稅）。

## 設計班素材
### 7 篇貼文
1. 新 logo 亮相。事實：Splityard 是給小型露台和圍籬工班比木料報價的早期測試工具。（我們自己的產品）
2. 免費有用：板呎怎麼算。2x8x12 ft = 2 × 8 × 12 ÷ 12 = 16 BF，用標稱尺寸。https://forestry.extension.wisc.edu/files/2023/05/fem_042.pdf ；https://www.nist.gov/document/ps-20-25-final
3. 免費有用：MBF 報價換成每支。$860/MBF 的 2x8x12（16 BF）= $13.76 一支。（算術；價格是範例）
4. 免費有用：比價前先看三件事：同等級同含水率、運費、整捆會多出幾支。示範裡 40 支 decking，24 支一捆要買 2 捆，多 8 支。（我們自己的產品測試）
5. 真實製作故事：名稱打很長（80 個不斷行字元）時，手機版整頁被撐到 1,529px 寬；測試抓到後改成文字可斷行。（我們自己的產品測試）
6. 產品畫面：示範露台，拆三家 $1,828.25 對單一家 $2,034.18，省 $205.93，標明 example prices。（我們自己的產品測試）
7. 邀請試用：拿手上的兩張報價打進去看看；早期測試期間免費，頁面下方可留意見。（我們自己的產品）

### 網站
- 痛點：三張報價，一張每支、一張每千板呎、一張每英尺，不能直接比，運費又各算各的。（情境描述；單位混淆會算錯見 FieldCalc 文章）
- 跟現有做法的差別：手算或試算表要自己寫換算和拆單組合；這裡填完就列出所有 yard 組合中最省的一種，含各家運費。（我們自己的產品測試）
- 常見問題
  1. 板呎用實際尺寸還是標稱尺寸？標稱尺寸（PS 20 2.2 節）。
  2. 會不會叫我為了幾塊錢跑三家？可以填多跑一家至少要省多少。
  3. 有一家沒報某一行怎麼辦？那家不列為單一家選項，並寫出缺哪行；拆買仍可用它報過的行。
  4. 有含稅嗎？沒有，畫面寫 before tax。
  5. 我的資料在哪裡？只在這台裝置的瀏覽器；可匯出 JSON 備份。

## 出處核對 2026-12-29
- 核對：掛網址的事實 9 條（以一行或一列計；用 WebFetch 讀原頁，工具回的是網頁摘要與短引文，部分是快取副本）。
- 改了：1 句。Contractor+「免費版限 25 次搜尋」改成頁面實際寫法（建免費帳號可拿到更多）。
- 未核對：無。
- 備註：NIST 2.2 節寫的是標稱厚(in) × 標稱寬(ft) × 長(ft)，與本檔一致。
