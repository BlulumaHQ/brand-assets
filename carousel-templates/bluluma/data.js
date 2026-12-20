const pos=['82% 50%','50% 45%','92% 50%','38% 50%','60% 40%','45% 50%','88% 50%','0% 50%','40% 50%','38% 50%','42% 50%','82% 50%','62% 50%'];
// "|" = allowed break point (zh)
const zh=[
 {k:'cover',label:'小老闆必看｜先收藏再看',h:'老闆最該|先交給 AI 的|<em>10 件事</em>',s:'你每天花最多時間的事，|AI 其實早就會做了'},
 {k:'why',label:'為什麼是這 10 件？',h:'不是請人，|是先把重複的事<em>交出去</em>',b:'小公司最缺的|不是點子，|是時間。|這 10 件事|每天都在重複、|規則固定、|做錯也好改，|最適合先交給 AI。',cats:['跟客人有關的','跟錢有關的','跟你自己有關的'],cl:'分三類'},
 {n:'01',label:'最快見效',h:'詢價秒回',s:'晚上 11 點的詢價，|早上才回就晚了',b:'AI 先回覆、|先問清楚|需求和預算，|你早上只看|整理好的重點。',f:'把客人最常問的 |10 個問題|寫下來。'},
 {n:'02',label:'少放鳥',h:'預約與提醒',s:'客人自己選時間，|前一天自動提醒',b:'電話、IG、|WhatsApp 來的預約，|全部進|同一個行事曆。',f:'列出你現在|從哪幾個地方|收預約。'},
 {n:'03',label:'省最多時間',h:'報價單',s:'勾選項目、填尺寸，|報價自動算好',b:'排版、稅、利潤|一次算好，|你看過就能寄出。',f:'找出過去 5 張報價單，|圈出每次都一樣的|項目。'},
 {n:'04',label:'不用自己開口',h:'追款',s:'到期前提醒，|逾期禮貌催',b:'最難開口的事|交給系統，|你只處理|真的有問題的|那幾筆。',f:'列出現在|還沒收到的帳。'},
 {n:'05',label:'被看見',h:'Google |評論回覆',s:'每一則評論|都有人回',b:'好評自動道謝，|負評先穩住情緒，|再交給你決定。',f:'打開你的 Google 商家，|數數幾則|還沒回。'},
 {n:'06',label:'不用每天想',h:'社群貼文',s:'一次排好一個月，|中英雙語',b:'題目、文案、圖片|一起做好，|你只按核准。',f:'寫下客人最常問你的 5 件事，|那就是題目。'},
 {n:'07',label:'最便宜的生意',h:'老客人回訪',s:'上次來過的客人，|記得你比新客人容易',b:'到了該回來的時間，|系統自動寄|問候和小優惠。',f:'把客人名單|整理成|一張表。'},
 {n:'08',label:'報稅不崩潰',h:'收據與記帳',s:'收據拍照，|自動分類',b:'每月自動對帳，|年底交給會計師的資料|已經整理好。',f:'開一個|專用資料夾，|只放收據。'},
 {n:'09',label:'只看要看的',h:'信箱分類',s:'廣告、通知|自動歸檔',b:'打開信箱|只剩真的要你回的信。',f:'數數今天的信|有幾封|其實不用看。'},
 {n:'10',label:'一眼看懂',h:'老闆週報',s:'營收、新客、待辦，|一頁看完',b:'每週一早上|自動寄到你手機，|不用再開|五個後台。',f:'決定你每週|最想知道的 |3 個數字。'},
 {k:'cta',label:'最後一頁｜領取方式',h:'留言|<em>「自動化」</em>',s:'我私訊你這份清單：',list:['10 件事各自用什麼工具，|免費還是要錢','每一件的第一步，|照著做就能開始','3 分鐘測驗：|你的公司最該先|自動化哪一件','回我你的行業，|我幫你看先做哪件|最划算'],end:'留言「自動化」領清單'}];
const en=[
 {k:'cover',label:'For small business owners. Save this one.',h:'10 things to hand to <em>AI first</em>',s:'The work that eats most of your day is work AI can already do'},
 {k:'why',label:'Why these 10?',h:'Before you hire, hand off the <em>repeat work</em>',b:'Small companies run short on time, not ideas. These 10 jobs repeat daily, follow clear rules and are easy to fix if something goes wrong.',cats:['Your customers','Your money','You'],cl:'Three groups'},
 {n:'01',label:'Fastest win',h:'Instant replies to inquiries',s:'An 11 pm inquiry shouldn’t wait until morning',b:'AI replies first and asks what they need and their budget. You wake up to a short summary.',f:'Write down the 10 questions customers ask most.'},
 {n:'02',label:'Fewer no-shows',h:'Bookings and reminders',s:'Customers pick a time and get a reminder the day before',b:'Phone, Instagram and WhatsApp bookings all land in one calendar.',f:'List every place you take bookings today.'},
 {n:'03',label:'Biggest time saver',h:'Quotes',s:'Tick the items, enter the size, and the quote adds itself up',b:'Layout, tax and margin are worked out together, ready for you to check and send.',f:'Pull your last 5 quotes and circle what never changes.'},
 {n:'04',label:'Skip the awkward call',h:'Payment follow-ups',s:'A reminder before it’s&nbsp;due, a polite nudge after',b:'The system does the asking. You only step in when something is really wrong.',f:'List the invoices still unpaid.'},
 {n:'05',label:'Get seen',h:'Google review replies',s:'Every review gets an answer',b:'Good reviews get a thank-you. Bad ones get a calm draft, and you decide what to send.',f:'Open your Google profile and count the reviews with no reply.'},
 {n:'06',label:'No more daily blank page',h:'Social posts',s:'A month planned in one sitting,<br>in English and Chinese',b:'Topics, captions and images come ready. You approve them.',f:'Write down 5 things customers always ask. Those are your topics.'},
 {n:'07',label:'Easiest sale you’ll make',h:'Bringing past customers back',s:'They already know you',b:'When it’s time for another visit, a hello and a small offer go out to people who agreed to hear from you.',f:'Put your customer list in one spreadsheet.'},
 {n:'08',label:'Calmer tax season',h:'Receipts and bookkeeping',s:'Snap the receipt and it files itself',b:'Books are matched monthly, so your accountant gets clean records at year end.',f:'Open one folder just for receipts.'},
 {n:'09',label:'Only what matters',h:'Inbox sorting',s:'Promos and notifications file themselves',b:'What’s left is the mail that needs you.',f:'Count how many of today’s emails you didn’t need to read.'},
 {n:'10',label:'One look',h:'Weekly owner report',s:'Sales, new customers and to-dos on one page',b:'It reaches your phone every Monday morning. No more opening five dashboards.',f:'Pick the 3 numbers you most want to see each week.'},
 {k:'cta',label:'Last page: get the list',h:'Comment <em>“automate”</em>',s:'I’ll DM you the full list',list:['Which tools for each job, free or paid','The first step for all 10','A 3-minute quiz on where to start','Tell me your industry and I’ll suggest your first&nbsp;one'],end:'Comment “automate” to get the list'}];
module.exports={zh,en,pos};
