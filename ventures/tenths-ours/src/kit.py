import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import kit
kit('tenths-ours','#3A1C10',[
("We have a logo. It's a bowl of noodles, tied like a present.\nBuy nine and the tenth one is on us, so the tenth bowl gets the bow. Look inside the O too. There's a smaller bowl in there.\nDid you see a bowl first, or a gift?",
 "我們有 logo 了，是一碗麵，打了蝴蝶結。\n買九碗，第十碗我們請，所以第十碗打上蝴蝶結。名字裡的 O 也可以看一下，裡面還有一個小碗。\n你第一眼看到的是碗，還是禮物？","#noodleshop #smallrestaurant #logodesign #麵店"),
("\"Buy 9, get 1 free\" is a 10% discount. Here's the math.\nTen bowls leave your counter and nine get paid for. One out of ten is 10%. Buy 5, get 1 would be one out of six, about 16.7%. Worth doing on paper before you print a card.\nWhat number is on your card?",
 "「買 9 送 1」其實就是打 9 折，算給你看。\n端出去十碗，收九碗的錢，十分之一就是 10%。換成「買 5 送 1」是六分之一，大約 16.7%。印卡片之前先在紙上算一次。\n你店裡的卡寫買幾送一？","#smallrestaurant #foodcost #punchcard #餐飲老闆"),
("What does the free bowl cost you? Look at the food, not the menu price.\nExample numbers: a bowl sells for $14.50 and the food in it costs $3.90. Nine paid bowls bring in $130.50. The free one uses $3.90 of food, which is 3.0% of that. Labour, rent and tax are extra.\nDo you know the food cost of your most popular bowl?",
 "請客人一碗，你到底花多少？看食材錢，不是看菜單上的價錢。\n舉例：一碗賣 $14.50，食材 $3.90。九碗收 $130.50，送的那碗食材 $3.90，占 3.0%。人工、房租和稅要另外算。\n你店裡賣最好的那碗，食材多少錢，你算過嗎？","#foodcost #smallrestaurant #noodleshop #餐飲成本"),
("Switching from paper cards? Don't make your regulars start again at zero.\nCount the punches on the old card, write that number next to their name, then keep the card. Someone with seven punches should still be two bowls away from the free one.\nHow many half-full cards do you think are out there?",
 "要把紙本集點卡換掉的話，不要讓熟客從零開始。\n先數舊卡上有幾個洞，把數字寫在名字旁邊，再把卡收回來。已經有七點的人，應該還是只差兩碗。\n你猜外面還有多少張集到一半的卡？","#punchcard #smallrestaurant #regulars #集點卡"),
("You punch the wrong person. Then they use the free bowl. Now what?\nWe hit this while testing our own app. Taking the punch back would leave that customer owing you, and nobody wants that talk at lunch. So the bowl stays free, the app marks it as a treat, and their count never goes below zero.\nWould you do it the same way?",
 "點加錯人，對方又把免費那碗吃掉了，怎麼辦？\n我們測自己的 app 時遇到這件事。把點數扣回來，客人就變成欠你一碗，中午尖峰誰想講這個。所以我們的做法是那碗算請客，點數也不會變負的。\n換成你，也會這樣處理嗎？","#buildinpublic #smallrestaurant #customerservice #餐飲日常"),
("Type two letters, tap a name, add a bowl.\nWhen a card is full, the screen says \"This one's on the house\". Nothing comes off until you press \"Give the free bowl\". Customers don't need an app. The person on this screen is made up.\nWhere would a tablet fit on your counter?",
 "打兩個字，點名字，加一碗。\n集滿的時候，畫面會寫「This one's on the house」，你按下「Give the free bowl」才會扣掉。客人不用下載 app。圖裡的客人是示範資料。\n你的櫃檯放得下一台平板嗎？","#smallrestaurant #loyaltycard #noodleshop #便當店"),
("Run a small noodle or lunch counter? Try this with your next ten regulars.\nIt's free while we test. Everything stays in one browser on one device, so save a backup every week. It doesn't connect to your till.\nWho's on nine at your place?",
 "你開小麵店或便當店嗎？拿接下來十位熟客試試看。\n測試期間免費。資料只存在那一台裝置的瀏覽器裡，記得每週備份一次。它沒有接收銀機。\n你店裡現在誰已經集到第九碗了？","#smallrestaurant #noodleshop #punchcard #小店老闆"),
],[1,2,3,4,5,6,7],"查名日期 2026-12-29：一般搜尋沒看到同名集點產品。Logo（2027-01-02 定稿）：USPTO 有查但沒有逐筆看完；加拿大 CIPO 當天連不上，未查。未查：App Store、Google Play、Facebook 站內搜尋、三個 username、網域。這是初步查名，不是商標律師檢索。",
what_zh="收銀旁的平板打兩個字找到熟客、加一碗，集滿了提醒這碗請客，老闆看得到還欠幾碗。",tagline="Buy nine. The tenth's ours.",tagline_zh="買九碗，第十碗我們請。",category="Software, App Page",
bio="A punch card that stays by the till, for small noodle counters. Early test, free while we test.",
about="Tenth's Ours is a punch card on a tablet by the till, for small noodle and lunch counters. Type a name, add a bowl, and see when one is on the house. Everything stays on one device.\nTenth's Ours 是放在收銀旁的集點工具，給小麵店和便當店用。打名字、加一碗，集滿了會提醒這碗請客。資料只存在那一台裝置。",
logo_story="一碗麵打成蝴蝶結：第十碗是禮物。名字裡的 O 也藏著一個小碗。",style_zh="芥末黃桌面、從正上方看的碗，只有第十碗打蝴蝶結。")
