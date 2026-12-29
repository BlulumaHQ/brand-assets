import json
U='https://madeforafew.com/?utm_source=facebook&utm_medium=organic&utm_campaign=post-%d'
end='Link in the first comment'; ze='連結放在第一則留言'
P=[('wall.jpg',f"""New logo, first post, and no idea if anyone will tear one off.
We're Made for a Few. You tell us the annoying part of your job or your hobby. Every week we pick one and build a small tool for it.
The letters are cut like paper, and the m is three strips of a flyer. The photo is a mockup, the pole is not ours.
Be honest: do you see the strips, or just a very stubborn m?
{end}

新 logo，第一篇貼文，會不會有人來撕一條，我們也不知道。
我們是 Made for a Few。你跟我們說工作或興趣裡最煩的那一段，我們每週挑一個，做成一個小工具。
字是用剪紙的方式畫的，m 就是傳單底下的三條撕條。照片是示意圖，電線桿不是我們的。
老實說，你看得出撕條嗎，還是只看到一個很固執的 m？
{ze}

#madeforafew #smalltools #newlogo #撕一條帶走""",True),
('post-2.jpg',f"""Somewhere in your house there is a piece of paper doing the job of an app.
A feeding chart on the fridge. Who paid for what on the cabin trip. The date you last changed the filter, written on the filter.
Tell us yours in one line: what it's for, and where it goes wrong. We pick one a week and try to build it.
What's on your paper?
{end}

你家一定有一張紙，在做一個 app 該做的事。
冰箱上的餵狗表。上次出去玩誰先付了什麼。濾網哪天換的，直接寫在濾網上。
用一句話跟我們說：那張紙記什麼、常常在哪裡出錯。我們每週挑一個來做做看。
你那張紙上寫了什麼？
{ze}

#madeforafew #smalltools #paperlist #冰箱上的那張紙""",True),
('post-3.jpg',f"""You are in a thrift store holding a bowl. You love it. You may also already own it, twice.
We made a small list for your phone that answers one question: do I have this one, and is it missing a lid? It's called Lidless. It's an early test and free to use while we test.
What have you bought twice by accident?
{end}

你在二手店拿起一個碗，超喜歡。問題是家裡可能已經有了，還有兩個。
我們做了一個放在手機上的小清單，只回答一件事：這個我有沒有、缺不缺蓋子。它叫 Lidless，還在早期測試，測試期間免費。
你有沒有不小心買過兩次的東西？
{ze}

#madeforafew #thrifting #vintagekitchen #又買到一樣的""",True),
('post-4.jpg',f"""Status report from the notice board: zero sign-ups. We counted twice.
That's fine. We'd rather show you the real number than a nice one. If a tool helps nobody, we'll say so and take it down.
Which would you try first: one that tells you which bathroom quote is really cheaper, or one that makes sure somebody drained the cabin pipes?
{end}

公佈欄最新戰況：報名人數零。我們數了兩次。
沒關係，與其寫一個好看的數字，不如給你看真的。哪個工具沒人用，我們會直接說，然後拿下來。
你會先試哪一個：幫你看三張浴室報價哪張真的便宜，還是確認小木屋的水管有人放水了？
{ze}

#madeforafew #buildinpublic #smalltools #數了兩次還是零""",False)]
d=dict(what_zh='共用粉專：大家說煩事，我們每週挑一個做成小工具。',tagline='Tell us the annoying part.',tagline_zh='跟我們說最煩的那一段。',category='Software, Product/Service, App Page',
bio='Tell us the annoying part. Every week we pick one and build a small tool for it.',
about="Made for a Few builds small tools for very specific people. Tell us the annoying part of your job or hobby. Every week we pick one and build a small tool for it. Early tests, free to use while we test. A Bluluma Design project in Vancouver, Canada.\n\nMade for a Few 專門替很小的一群人做小工具。跟我們說你工作或興趣裡最煩的那一段，我們每週挑一個來做。都是早期測試，測試期間免費。Bluluma Design（加拿大溫哥華）的專案。",
usernames=['madeforafew','madeforafewtools','madeforafewapps'],avatar='avatar.png',cover='cover.jpg',cover_check='cover-check.jpg',
logos=[dict(label='主要 logo',file='logo.svg'),dict(label='直排',file='logo-stacked.svg'),dict(label='單色',file='logo-mono.svg'),dict(label='深色底',file='logo-white.svg',bg='#1C1E3A')],
logo_story='字是一塊塊剪紙，m 是傳單底下的三條撕條，中間那條正要被拉走。',style_zh='社區公佈欄：影印店的粉紅傳單、撕條、膠帶、軟木板。',
logo_review='另外設計的圖示盲評四輪沒過（最好 6.8，門檻約 7.3），所以不用；評審每輪都說字標最強，定案用字標，大頭貼用同一個 m。這個最後版本沒有再盲評。',
wall='wall.jpg',brand='brand.png',
name_check='查名日期 2026-12-29。兩次網路搜尋沒看到同名的品牌或 App；madeforafew.com 當天可註冊。未查：商標、Facebook 粉專名稱和使用者名稱。這是初步查名，不是商標律師檢索。\n第 4 篇寫「報名人數零」，發文當天要先查真的數字，不是零就改。\n貼文連結用 madeforafew.com，網址接好之前不要發。\n有 AI 照片的貼文：第 1、2、3 篇，發佈時要開 AI 標示；封面沒有照片。',
posts=[dict(img=i,text=t,first_comment=U%(n+1),**({'ai_photo':True} if ai else {})) for n,(i,t,ai) in enumerate(P)])
json.dump(d,open('kit.json','w'),ensure_ascii=False,indent=1); print(len(d['bio']),len(json.dumps(d,ensure_ascii=False)))
