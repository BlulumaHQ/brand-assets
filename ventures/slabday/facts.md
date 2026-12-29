# Slabday（編號 254）事實檔
查證日期：2026-12-29。網頁內容是用搜尋與網頁讀取工具取得，引文是該工具回傳的原句；發佈前要引用任何一句，請先開原頁再核對一次（部分頁面是工具的暫存版本）。

## 1 對手

| 對手 | 網址 | 價格（看到的） | 看到的抱怨／限制 |
|---|---|---|---|
| Buildertrend | https://www.capterra.com/p/70092/Buildertrend/pricing/ | 單一 Custom Plan，需索取報價 | 評論："The price was too high for me."；"Also way too expensive." |
| Houzz Pro | https://www.capterra.com/p/199689/Houzz-Pro/pricing/ 、 https://www.capterra.com/p/199689/Houzz-Pro/reviews/ | Free $0；Pro $399／月；另有 Custom | 評論："I find that the price is a bit high, especially for a small business."；也有人抱怨綁約、客服、難學 |
| Projul | https://www.projul.com/industries/kitchen-remodelers | "Projul starts at $2,388 per year" | 抱怨：查無。頁面有 "Purchase Orders" 和依到貨日排工項，沒看到倒推「最晚下單日」的說明 |
| PLOT | https://www.getplot.com/tools/procurement | 查無（要約 demo） | 抱怨：查無。對象是總包的專案工程師與 PM（"for GCs — Not Manufacturers"） |
| Taskade「Material Order Deadlines for Remodelers」 | https://www.taskade.com/app/material-order-deadlines-for-remodelers-qix43lfow6pgydks | 範本頁標 "Clone app · Free"（Taskade 本身的收費未查） | 抱怨：查無。最接近本產品：用安裝日和交期算 order-by date |

另看過 TeamGantt 的教學文 https://teamgantt.com/blog/material-lead-time-tracking ："ROJ Date – Lead Time = Order Date."（價格查無）。

三行結論
- 學：用安裝日和交期倒推下單日（Taskade 範本、TeamGantt 都這樣做）；開始日改了，後面日期跟著改。
- 避：一個人的公司要付整套管理軟體的月費或年費、要上很久才會用。
- 不同：只做下單日一件事；枱面這種「要現場量了才能訂」的東西另外算，直接寫出哪幾個工作日沒枱面可做。（沒有逐一試用對手，不能說「只有我們有」。）

## 2 查名結果（name_check）
選定：**Slabday**（候選第一個）。這是初步查名，不是商標律師檢索。

搜尋過："Slabday" kitchen countertop app；"Slabday" company OR app；"Slabday" app store OR google play OR facebook；"Slab Day" kitchen OR countertop OR granite facebook；"Slabday" software OR LLC OR "Slab Day" LLC countertops；"slab day" construction app scheduling；"Slab Day" app iOS remodel countertops install day；slabday.com；SlabOS OR Slabwise countertop software scheduling app；"day" kitchen order date planner app remodeler "slab"。

結果：這些搜尋裡沒看到叫 Slabday 或 Slab Day 的產品或公司。

最接近的（都是 Slab 開頭，名字不同）：
- SlabOS：石材／石英枱面加工廠軟體（含排班），https://www.capterra.ca/software/1102817/SlabOS 。同屬枱面領域，是最需要注意的一個；它賣給加工廠，不是給廚房改裝師傅排下單日。
- SlabWare、Slabwise：石材／枱面業相關軟體與網站。
- Slabstack：混凝土、骨材、瀝青供應商的業務平台，https://apps.apple.com/us/app/slabstack/id6746656983 。

注意："slab day" 在工地口語可能指灌混凝土板那天（這是一般常識推測，搜尋沒有查到佐證）。

未查：網域（slabday.com、slabday.app 在本工作環境被網路設定擋下，連不上，不代表可不可以註冊）、商標資料庫、Facebook／Instagram 帳號名稱是否可用、App Store 與 Google Play 站內搜尋（只用網路搜尋看過）。

## 3 產品做什麼、給誰
給一個人做廚房改裝、同時跑 1 到 3 個工地的師傅。輸入開工日和每樣要訂的東西，它列出「這週要下單的」和每個工地的日期表。開工日一改，先看預覽，再套用，可以復原。

核心規則（白話）
- 工作日是週一到週五；第 1 天就是開工日；開工日選週末會被擋下。
- 一般品項：需要日往前扣緩衝天數（預設 3 個日曆天）再扣交期，落在週末就往前挪到週五，這天是最晚下單日。
- 過了最晚下單日還沒訂：顯示晚幾天、今天訂哪天到、比需要日晚幾天。
- 已下單：有供應商承諾日就用承諾日，沒有就用下單日加交期。壓到緩衝內標「tight」，超過需要日標「late」。過了預計日還沒標到貨，會要求去問供應商，並最早當作今天到。
- 現場丈量品項（枱面）：丈量日加交期是可用日；比需要日晚，就寫出哪個工作日到哪個工作日沒得做，並建議改排哪個工作日。
- 丈量日過了還沒記錄：寫出原訂的工作日和日期，並以今天（週末則下一個工作日）當丈量日，旁邊的工作日編號依那個日期算。
- 範例工地一旦被使用者改過或加了東西，裡面的日期就固定，不再跟著今天移動。只刪掉範例裡的品項不算改過，日期仍會跟著今天移動。
- 匯入備份和表單用同一套檢查（例如到貨日早於下單日會被拒絕）。已存資料讀不出來時匯入，會先把原文另存一份，可在設定區下載。
- 「最早可行開工日」只看還沒到貨的一般品項；現場丈量品項不靠改開工日解決。

限制
- 不算任何國定假日。
- 交期是使用者的供應商說的，產品不提供、不查證任何交期。
- 資料只存在這台裝置的這個瀏覽器；沒有帳號、沒有同步、沒有提醒通知（要自己打開看）。
- 復原只在頁面沒關掉時有效（最多 30 步）。

## 4 貼文和網站可以用的事實
| 事實 | 來源 |
|---|---|
| 枱面要等櫃子裝好才能量／做 | https://www.mrhandyman.com/dallas/about-us/ask-a-pro/countertop-installation-101/ ："It's important that all your cabinets and appliances are permanently installed first." |
| 打版之後通常最多要再等兩週（該公司達拉斯分店的說法，不是所有地方） | 同上："Once the templating is done, you'll usually have to wait up to two weeks for the countertop to be made and installed." |
| 櫃子位置一點差異就會讓量到的尺寸不對 | https://www.housedigest.com/1523249/wait-order-countertops-until-install-cabinets-kitchen-remodel ："Even slight differences in the placement and layout will cause the measurements taken to be off" |
| 有改裝業者把下單日直接寫進工期表 | https://www.jlconline.com/remodeling/keeping-schedules-on-track/ ："If I have a special-order door, for example, I put the order date on the schedule," |
| 有屋主貼文說量完後最快還要 2 到 3 週（單一論壇貼文，不能當通例） | https://www.houzz.com/discussions/2528307/how-long-a-wait-is-too-long-for-countertops ："She tells me \"best case\" is that counters will be ready to install in 2-3 weeks after that!" |
| 開工日改了，可以先看每樣東西的新舊日期再套用 | 產品本身的功能 |
| 列出所有工地這週要下單或丈量的東西 | 產品本身的功能 |
| 寫出沒有枱面可做的工作日 | 產品本身的功能 |
| 資料只留在自己的瀏覽器，可匯出備份 | 產品本身的功能 |
| 交期用「日曆天」時，丈量日落在星期幾會改變要等幾個工作日（例如丈量後 3 天：週二量、週五好；週五量、下週一好） | 產品本身的功能（日期規則） |

檢查日期規則時發現的（不是使用者測試；內部用）：最晚下單日的週末規則有一個邊角情況，週末打開時可能顯示「晚 1 天」，但供應商如果當天收單，緩衝其實還在；畫面上有註明。

不可以寫：客戶人數、省多少錢或時間、任何評價、「第一個」「唯一」。

## 5 沒做的事和限制
- 沒有真實師傅試用過。
- 沒有國定假日、通知、行事曆匯出、多裝置同步、照片或訂單附件。
- 只在 Chromium 測過；iPhone Safari、Android 實機、實體印表機未測。
- 意見回饋表單的送出由伺服器接，本機沒測送出。
- 沒做 logo、封面、貼文、網站（本次只要 app.html 和 facts.md）。
- 對手沒有註冊試用，價格和抱怨只來自上面列的網頁。

## 6 建議文案
- title：Slabday: order-by dates for kitchen remodel jobs
- description：Work back from the start date to the last day to order each item, and see the days a job waits on the counter. Free early test.
- what_zh：幫一人廚房改裝師傅倒推每樣東西最晚哪天要下單，開工日一改全部重算。
- Facebook category：Software；Product/Service
- bio：Order-by dates for kitchen jobs. Move the start date and see what changes. Free early test.
- usernames（可用性未查）：slabday、slabdayapp、getslabday
