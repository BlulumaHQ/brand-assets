# Small Ferry（slug: small-ferry，num 268）

## 一句話
- 中：給排隊等船、等車、等叫號的人，每天一題單手玩的渡輪裝車小謎題。
- EN: A short daily ferry-loading puzzle for people waiting in line.

## 很窄的客人
排隊等船、等車、等叫號，只有兩三分鐘、只空得出一隻手的人。

## 對手結論
- 抄什麼：每天一題、不用帳號就能玩、結果可以分享（LinkedIn 的益智遊戲就是每天一題，不登入也能玩，登入才有連續紀錄和好友比較）。https://beebom.com/puzzle/all-linkedin-games-explained/
- 避開什麼：關卡之間插廣告、付費去廣告、卡死掉進度。Parking Jam 3D 的評論彙整提到廣告太多、一般關卡重複、當機掉進度，有評論者說付了約 3 美元去廣告。https://justuseapp.com/en/app/1498229533/parking-jam-3d/reviews
- 我們哪裡不一樣：題目是「上船順序決定下船順序」，每題由程式窮舉確認有解，無廣告、無帳號、無內購，可以玩 30 天內的舊題。

## 找到的渡輪類對手
- Ferry Load（App Store，免費，頁面上還沒有評分）。https://apps.apple.com/us/app/id1623455537
- Car Ferry Jam（免費，依顏色分車再上渡輪，描述提到可購買額外區域和碼頭）。https://apps.apple.com/us/app/id6464475256
- Fill the Ferry!（免費，把車裝上船並保持船的平衡）。https://apps.apple.com/us/app/id6738127230

## 查名結果（2026-12-29）
這是初步查名，不是商標律師檢索。

候選名 Small Ferry（第一個候選就沒撞到同類同名，其餘 Sternramp、Deckhand Daily、Backing Aboard、Slack Tide Loading 沒有正式查；Sternramp 只做過一次搜尋）。

查過的字串（WebSearch）：
- "Small Ferry" puzzle game
- "Small Ferry" app OR company ferry game App Store Google Play Facebook
- "Small Ferry" company
- "Small" game puzzle ferry "small ferry" Facebook page game
- ferry loading puzzle game load cars onto ferry
- Sternramp puzzle game app company

結果：搜尋結果裡沒看到叫 Small Ferry 的遊戲、app 或公司。最接近的：
- Mini Ferry（itch.io 原型，紐約渡輪航線經營模擬，不是裝車謎題）https://brpasiliao.itch.io/mini-ferry
- Mini-Ferries（itch.io 原型，航線經營）https://levartar.itch.io/mini-ferries
- Ferry Load、Car Ferry Jam、Fill the Ferry!（網址見上，名字不同）
- Little Ferry Co（澳洲 Perth 的電動渡輪公司，不是遊戲；只看到搜尋摘要）https://roadtrippers.com/au/perth-wa/attractions/little-ferry-company-perth（未核對原文：網址轉到 maps.roadtrippers.com，抓取需要權限、沒有人回應）

未查：App Store 與 Google Play 的站內搜尋（本次網路設定擋掉 itunes.apple.com 和 play.google.com）、Facebook 站內搜尋、商標資料庫、網域。
名字跟 /home/claude/factory/taken.txt 裡的名字沒有重複。

## 產品真的能做的事（跟 app 一致）
- 3 條車道、只有一端有跳板；車長 1、2、3 格；依固定順序決定每台車進哪條。
- 每日一題，用裝置當地日期當種子；同一天、同一版本，每台裝置同一題。
- Easy、Medium、Hard 練習題，題號 1 到 999999。Hard 的卡車只能進第 2 車道。
- 產生器用窮舉解題器確認有解；Medium、Hard 和每日題會讓「塞第一條放得下的車道」失敗。
- Undo、Restart、Hint（告訴你下一台放哪，或要退幾步）。用過 Hint 不會中斷連續天數，分享文字會寫明用過。
- Sail 逐島下船動畫；被擋時停在那個島，標出哪台擋哪台。系統設定減少動態時直接顯示結果。
- 用時、Undo 次數、Restart 次數、Hint 次數、目前與最佳連續天數、解過題數。
- 分享純文字結果（先預覽再複製，不含解法）。
- 過去 30 天補玩（不算連續天數）。
- 畫面上有 car/van/truck 圖例。
- 第一次打開有 3 台車的互動教學，可跳過、可重播，不算進統計。
- 單手點按；鍵盤 1、2、3、U、R、H、S。
- 資料只存在這台裝置；可匯出、匯入備份、清除紀錄。

## 不能做的事
- 沒有帳號、雲端同步、排行榜、好友、推播提醒。
- 換裝置要自己匯出匯入。
- 不保證離線能打開網頁（沒有做離線快取）。
- 只有英文介面。沒有音效。
- 「兩分鐘解完」還沒有找真人計時驗證，對外不要這樣寫。
- 裝置時鐘改了，題目和連續天數就跟著改。

## 設計班可用的事實
產品事實標「我們自己的產品測試」，指本資料夾的 app.html 和 /home/claude/factory/268/test。

### 7 篇貼文
1. 新 logo 亮相：Small Ferry 是每天一題的渡輪裝車謎題。（我們自己的產品測試）
2. 免費有用：先上船的車在最裡面，所以下船晚的要先進去。（我們自己的產品測試：遊戲規則）
3. 免費有用：同一個島下船的車排在一起，不會互相擋。（我們自己的產品測試：遊戲規則）
4. 免費有用：動手前先看完整條隊伍，長卡車要先留位置。（我們自己的產品測試：整條隊伍看得到）
5. 真實製作故事：每一題上線前由解題器窮舉確認有解；連續 400 天的每日題全部有解、沒有相鄰兩天相同。（我們自己的產品測試）
6. 產品畫面：Sail 被擋時，畫面標出 STUCK 和 BLOCKS 兩台車。（我們自己的產品測試）
7. 邀請試用：今天的題目免費玩，不用帳號，歡迎回報哪裡看不懂。（我們自己的產品測試）

### 網站痛點
- 排隊只有幾分鐘，有手機遊戲在關卡之間放廣告（例：Parking Jam 3D）。出處：https://justuseapp.com/en/app/1498229533/parking-jam-3d/reviews（單一遊戲的評論，不要寫成全部遊戲）。

### 跟現有做法的差別
- 一天一題，解完就結束；無廣告、無帳號；點三條車道就能玩；卡住可以問 Hint。（我們自己的產品測試）

### 常見問題
1. Do I need an account? No.（我們自己的產品測試）
2. Is every puzzle solvable? Yes. A solver checks every way of loading before a puzzle is shown.（我們自己的產品測試）
3. Is today's puzzle the same for everyone? Yes, for the same local date and the same version of the page.（我們自己的產品測試）
4. What happens if I miss a day? You can play the last 30 days, but catch-up does not count toward the streak.（我們自己的產品測試）
5. Where are my results kept? In this browser on this device. You can export a backup.（我們自己的產品測試）

## 出處核對 2026-12-29
- 核對：掛網址的事實 9 條（以一行或一列計；用 WebFetch 讀原頁，工具回的是網頁摘要與短引文，部分是快取副本）。
- 改了：1 句。網站痛點「很多手機遊戲」改「有手機遊戲（例：Parking Jam 3D）」，單一遊戲的評論撐不起「很多」。
- 未核對：1 句：Little Ferry Co（roadtrippers 轉址後抓取權限沒有人回應）。
