# On Behalf Of — 計算與規則（num 280）

## 資料
accounts{id,seq,company,category,last4,phone,charging,amountCents(int|null),cycle(month|year),status(new|them|us|closed),notes,demo,ex[]}
calls{id,seq,aid,kind(call|sent),at,who,caseNo,said,asked[],sent[],next(them|us|closed|none|noanswer),follow,demo,ex}
certs{id,seq,to,date,count,back(bool),returned,demo,ex}；certTotal(int|null)
日期可以是絕對值 "YYYY-MM-DD[THH:MM]"，示範資料用 "@-3[THH:MM]"（相對今天）。一律用當地日期；天數差用 UTC(y,m,d)/86400000。

## 排序 rank(state, today)
按 (at, seq) 由舊到新走 kind=call 的紀錄算 follow：有填 follow → 用它；沒填且 next 是 them/us/closed → 清掉；沒填且 next 是 none（No change）或 noanswer → 保留原本的。
「沒接通」只看使用者選的 No answer（next=noanswer），不從欄位有沒有填去猜；選了 No answer 而有填文字，仍是沒接通，文字照樣顯示、匯出、列印。No change 是有講到話的通話，算最近一次通話。上次跟誰講 = 最新一通不是沒接通的 call；最新的 call 是沒接通時另寫 Tried <日期>, no answer。
queue 只含未關閉者：
1 follow < today：tier 1，按 follow 由舊到新，再按 seq。
2 follow == today：tier 2，按 seq。
3 沒有未來的 follow、status=new、charging 且 cycle=month：tier 3，amountCents 由大到小（沒填當 0，畫面寫明），再按 seq。
4 其他 status=new 且沒有未來 follow：tier 4，按 seq（每年扣款的算在這裡）。
5 status=us 且沒有 follow：tier 5（固定排在最後），按 seq。
不在 queue：closed → closed 清單；new 且 follow 在未來 → Call later；us（有未來 follow）→ waiting-us；them → waiting-them。
清單下方「How the order works」用白話寫同一套規則。
waiting 清單：有 follow 的在前按 follow、seq；沒有的按 seq。

## 文件 docs(aid)
鍵：cert, authority, photoid, form，或 "c:" + 自訂文字（去頭尾、連續空白併一個、轉小寫）。
所有紀錄按 (at, seq) 由舊到新走一遍：在 asked → 狀態 outstanding；在 sent → 狀態 sent（同一筆兩者都有算 sent）。
最新提到它的那一筆決定。outstanding = 「我們還沒送的」；asked(顯示「他們要什麼」) = 曾被 asked 過的全部。
案號 = 最新一筆有填案號的 call。上次跟誰講見上（who 空就寫 name not noted）。

## 金額 money
只算 charging 且未關閉。month 和 year 分開合計，不換算。amountCents 沒填當 0 並顯示筆數。
stopped = charging 且 closed（列出名字與金額，不加總進合計）。整數 cents。
金額輸入：可有 $ 和逗號，最多兩位小數，0 到 1,000,000.00；不收負數、文字、1e9。

## 正本 certs
outBack = Σcount(back 且未還)；outKept = Σcount(!back 且未還)；returned = Σcount(已還)；
inHand = certTotal - outBack - outKept（certTotal 空 → 顯示 not entered，不能寄出）。
擋：新寄出 count > inHand；改總數 < outBack+outKept；取消歸還/復原刪除後超過手上數量。
匯入資料超過總數時不拒收，畫面寫明超出幾份，inHand 顯示 0。
count 1–999 整數；certTotal 0–999 整數。歸還日 >= 寄出日且 <= 今天；寄出日 <= 今天。

## 週末
follow 是週六/週日 → 標 falls on a weekend，按鈕移到週一（六 +2、日 +1）。

## 狀態
記一通電話的 next：them→Waiting on them；us→Waiting on us；closed→Closed；none、noanswer→不變。
只有當這通是該帳戶最新一通時才改狀態（補登舊電話不蓋掉現況）。
已關閉帳戶補紀錄：預設 none；選 them/us 且這通是最新一通 → 先說明（含是否重新計入每月／每年合計），勾「Yes, reopen this account」才存。noanswer 在已關閉帳戶可收，不會重開。

## 空白紀錄
選 them、us 或 none，而人名、案號、內容、文件、追蹤日全空 → 不存，提示改選 No answer 或補內容。noanswer、closed 是明確選擇，可直接存。

## 舊資料（存檔與備份沒有 na:1）
那時沒接通是記成 none。讀取或匯入時：kind=call、next=none 且 who、caseNo、said、asked、sent 全空 → 轉成 noanswer；只要有任何一項就保留 none（算通話），文字不改。轉完寫 na:1，之後不再轉（新版只填追蹤日的 No change 不會被改判）。

## 刪帳戶
先確認，寫明會刪幾筆紀錄（含 Mark as sent）與草稿；正本紀錄保留；之後仍可 Undo。

## 正本復原
Not back after all 之後按 Undo，回到原本的寄回日。

## 敏感數字 sensitive(text, field)
先把全形數字轉半形；分隔符 = 空白類、- ‐-― − . _ /。
A 關鍵字：SSN / social security / social insurance / SIN number|no|# 後面接 9 碼（任意分隔）→ 擋（所有欄位）。
B SSN 形 3-2-4（有分隔）→ 擋（所有欄位）。
C SIN 形 3-3-3（有分隔、不是更長數字串的一段、Luhn 過）→ 擋（所有欄位）。
D 連續剛好 9 碼 → 擋（案號欄除外；訊息叫人改放案號欄）。
E 卡號：先拿掉 yyyy-mm-dd 日期、+ 開頭且 10–15 碼的國際電話、北美電話形 (1-)NXX-NXX-XXXX；剩下的數字串，任取相鄰整組（每組至少 3 碼，或單一組）合起來 13–19 碼、首碼 2–6、Luhn 過 → 算卡號；
  一般欄位另外：分組剛好 4-4-4-4（首碼 2–6）、4-6-5（34/37 開頭）、4-6-4（30/36/38 開頭）就算不過 Luhn 也擋（打錯一碼也擋）。案號欄只看 Luhn。
  一般欄位：擋。案號欄：提醒，勾「This is a case number」才存。
F account/acct/a/c/card（可不帶 number）或 member/membership/customer/client（要帶 number|no|#），中間可有 is、was、:、#、=、-，後面接 7 碼以上 → 擋（案號欄、電話欄除外；yyyy-mm-dd 日期不算）。
  例外：沒寫 number/no/# 且號碼是「有分隔的電話寫法」→ 放（account: 800-555-0100）。字樣要在號碼前面緊接，call 604-555-0142 about the account 不擋。
末 4 欄：空白或 1–4 個數字，其他一律擋。
草稿自動儲存時，命中的數字用 • 蓋掉再存；匯入的檔案命中的也蓋掉並告知筆數。案號欄已確認的（caseOk）不蓋。

## CSV
每格用雙引號、內部引號加倍；開頭（含前導空白）是 = + - @（含全形 ＝＋－＠）Tab CR 者前面加 '。

## 邊界
年份 2000–2100。通話時間不能在未來（容許 2 分鐘）。follow 不能早於通話日期。文字欄不限長度。
