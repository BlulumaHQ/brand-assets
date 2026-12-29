# Binder Day（slug: binder-day）事實檔

## 一句話
- 中：給小型托育中心園長：哪位員工的哪張證在下次檢查日前會過期，最晚哪一天要開始重辦。
- EN: For child care directors: see whose staff papers will run out before inspection day, and the last day to start renewing.

## 很窄的客人
北美小型幼兒園或托育中心的園長，4 到 20 位員工，現在用文件夾和試算表記急救證、無犯罪紀錄查核、證照的日期。（這是我們設定的目標客人，不是訪談結果。）

## 對手（查於 2026-12-29）
| 對手 | 事實 | 出處 |
|---|---|---|
| TotReady Staff Credential Tracker | 免費；輸入員工和到期日，列出逾期和快到期（60 天內）；頁面說輸入內容不會保存 | https://totready.com/tools/staff-credential-tracker |
| DailyConnect | 托育管理系統，可記員工證照並在快到期時通知；說明頁沒寫提醒何時、怎麼寄 | https://support.dailyconnect.com/en/support/solutions/articles/48001254061-how-to-track-staff-certifications |
| brightwheel | 托育管理系統；Capterra 列價格為另行報價；評論抱怨含費用、額外手續費（整套系統的評論，不是針對證照功能） | https://www.capterra.com/p/144060/brightwheel/pricing/ |
| Procare | 價格需詢問；Software Advice 整理的抱怨含報表難自訂、介面混亂、交易費高（整套系統） | https://www.softwareadvice.com/child-care/procare-profile/ |
| Expiration Reminder | 通用到期提醒軟體；Capterra 列 Basic 每月 49 美元起；抱怨含設定花時間、載入慢、提醒預設難改 | https://www.capterra.com/p/172196/Expiration-Reminder/ |
| ChildPlus（Procare 旗下） | 只看到搜尋摘要（使用手冊與 NHSA 評論頁）；證照功能與價格未查 | https://thejunction.nhsa.org/organization/childplus-software （未核對原文：網站讀取失敗 client_error） |
| 試算表／州政府紙本清單 | Massachusetts EEC 提供員工檔案檢查表（2021-03-16 版）；其他州未查 | https://www.mass.gov/doc/staff-records-checklist/download |
| ExpiryEdge 的比較文 | 同業寫的排名（自己排第一，且稱未實際付費試用他牌），只當參考 | https://expiryedge.com/blogs/best-childcare-staff-compliance-software/ |

三行結論：
- 抄什麼：TotReady 的「最急的排最前面」、免註冊就能用。
- 避開什麼：整套托育管理系統的範圍和報價流程；要設定很久的通用提醒軟體。
- 我們哪裡不一樣：用「辦理要幾週」倒推最晚開始日，對著下一次檢查日數有幾張趕不上；資料存在本機、可匯出備份。（我們沒有逐一試用對手，不能說對手都做不到。）

## 查名（2026-12-29）
這是初步查名，不是商標律師檢索。
1. **Papers Due：不用。** 查了「"Papers Due" app staff certification expiry tracker」「"Papers Due" company OR app childcare」「"Papers Due" software tracker」「paperdue.com PaperDue company」「PaperDue app document expiry reminder」。最接近：PaperDue（研究會議截稿日追蹤與提醒 App，https://paperdue.vercel.app/ ），名稱幾乎相同且同屬期限提醒，保守換下一個。
2. **Binder Day：採用。** 查了「"Binder Day" app OR company childcare compliance binder」「"Binder Day" app」「"BinderDay" OR "Binder Day" software company Facebook」「"Binder Day" Google Play OR Facebook」「Binder app staff certification expiry compliance binder childcare software」「"Binder" compliance software daycare staff files app」。沒看到叫 Binder Day 的產品或公司。最接近：多個叫 Binder 的 App（日記筆記 https://apps.apple.com/us/app/binder-journal-notes/id6759610184 、社群 https://play.google.com/store/apps/details?id=com.bindercommunity.app 、卡冊 https://www.binderdex.com/ ），都不是員工證照追蹤。GitHub 有個 binder-day-info 專案（只看到搜尋摘要，內容未查）。App Store、Google Play、Facebook 只透過網頁搜尋查，未在各商店內直接搜尋。網域、商標資料庫：未查。
3. Lapseboard、Thirty Days Out、Currently Good：Binder Day 通過就停了。Lapseboard 只查過一次（最接近 Lapsewise），另兩個未查。
- taken.txt 裡沒有相同或很像的名字。

## 產品真的能做的
- 文件種類可新增、改、刪：名稱、有效 N 個月／N 年／不會過期、重辦幾週、是否每人都要。預設 4 種示範設定並標「example setting」。
- 員工：名字、職稱、到職日（可空）、在職／已離職（保留紀錄、可恢復、可永久刪除）。
- 每人每種：狀態（On file／Missing／Not needed）、發證日、到期日（自動或手動，手動有標示、可還原）、放在哪、開始重辦日。
- 到期日＝發證日＋有效期，目標月沒有那天就取月底；到期當天仍有效。
- 最晚開始日＝到期日−週數×7，週末移到週五（不考慮國定假日）。
- 主答案：檢查日當天有幾張不行、其中幾張現在開始也趕不上；清單分 Start now／Renewal in progress／Coming up（30/60/90 天）／Fine；大標下直接寫最急的那一位、哪張、哪天前開始。
- 已開始重辦的證件另列一組，不再叫人開始：寫開始日、照填的週數估的到手日、比最晚開始日早或晚幾天、估計趕不趕得上檢查日（估計日已過而沒登錄新證，不算趕得上）。矩陣、人員卡、列印、提醒訊息同一套說法。
- 員工×文件矩陣（手機、窄螢幕和超過 5 種文件時改成每人一張卡）。
- 拿到新證輸入發證日，舊的留歷史；比現有發證日更舊的要再按一次確認。
- 改文件有效期時，存之前寫明會重算幾筆、幾筆變成過期。
- 單人提醒訊息：預覽後複製，不寄送。
- 列印檢查日總表（表頭重複）和個人清單；CSV 匯出（防公式注入）；CSV 匯入員工名單（先預覽；欄名 name、job title、start date，也認得本工具匯出的檔；沒讀的欄會列出；標示已離職的跳過）；JSON 備份匯出匯入。
- 最後一步可以 Undo（提示條顯示 12 秒，焦點在上面時不消失）；檢查日連續打字算一步。

## 不能做的
- 不判斷任何法規、不說誰合不合格；只照使用者填的日期和週數。
- 不自動寄信或推播，要自己打開頁面看。
- 不存證件影本、查核結果、身分證號。
- 沒有帳號、沒有跨裝置同步；清掉瀏覽器資料就沒了（要靠備份）。
- 不算國定假日、不追訓練時數。

## 法規類事實（只供文案背景；各地不同，請查自己的主管機關）
- 美國聯邦 CCDF 規定（45 CFR 98.43(d)(2)）：適用範圍內的托育提供者，現職員工背景查核每 5 年至少提出一次。各州另有規定。https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-98/subpart-E/section-98.43
- Ontario（O. Reg. 137/15 s.62）：vulnerable sector check 每第 5 個週年當天或之前要新的（適用於仍接觸兒童者）；沒有做查核的年度要交 offence declaration。s.58(2)：主管和計入人力比的員工要有有效的 standard first aid（含嬰幼兒 CPR），有例外與最多 3 個月的緩衝。https://www.ontario.ca/laws/regulation/150137
- British Columbia（Child Care Licensing Regulation 332/2007 Schedule C）：急救證自發證起最長 3 年到期，續證課程要在到期前完成。https://www.bclaws.gov.bc.ca/civix/document/id/crbc/crbc/332_2007
- 以上是透過網頁擷取工具的摘要讀到的，發布前建議人工點開核對原文。
- 注意：產品示範的「CPR 2 年、查核 5 年、辦理 4/8/12/2 週」是示範值，不是任何地方的規定。

## 設計班可用的 7 篇貼文主題
1. 新 logo 亮相：Binder Day，給托育中心園長的員工證件日期本。（我們自己的產品）
2. 免費有用：倒推開始日＝到期日減掉辦理週數；例：到期 Mar 14, 2027、辦 4 週，算出 Feb 14 是週日，所以 Feb 12（週五）前開始。（我們自己的產品測試）
3. 免費有用：月底怎麼算要先講好，例：Jan 31 加 1 個月，在本工具是 Feb 28。建議拿到新證當天就抄下紙上印的到期日，和自動算的不同就用紙上的。（我們自己的產品測試）
4. 免費有用：各地週期不同的實例：BC 急救證最長 3 年（出處見上 BC）；Ontario 查核每 5 年（出處見上 Ontario）。附註「查你所在地的規定」。
5. 真實製作故事：測試時發現，日期填錯被擋下後馬上改好再按 Save，防連點鎖把第二次當成連點吃掉了；改成「內容一樣才算連點」。（我們自己的產品測試）
6. 產品畫面：示範中心「5 papers will not be good on inspection day」「2 of the others would arrive too late even if started today」「1 of them is already being renewed; 0 expected in time」，標明是虛構資料。（我們自己的產品測試）
7. 邀請試用：免費早期測試，資料留在你的瀏覽器，歡迎告訴我們缺什麼。

## 網站素材
- 痛點：日期散在文件夾和試算表裡；光看到期日不知道最晚哪天要動手。（我們的假設，未訪談）
- 跟現有做法的差別：試算表要自己寫公式倒推和分組；這裡填日期就排好順序、列印得出檢查日總表。不需要換掉現在的托育管理系統。
- 常見問題：
  1. 這會告訴我符不符合規定嗎？不會。它只照你填的日期和週數提醒，規定請查你的主管機關。
  2. 資料存在哪？只在這台裝置的這個瀏覽器；請定期匯出備份。
  3. 要上傳證件或查核結果嗎？不用，也不要打身分證號；只記日期和放在哪。
  4. 會自動寄提醒給員工嗎？不會。它產生一段文字，你看過再自己複製寄出。
  5. 要付費嗎？目前早期測試期間免費使用。
  （以上依我們自己的產品）

## 出處核對 2026-12-29
- 核對：掛網址的事實 13 條（以一行或一列計；用 WebFetch 讀原頁，工具回的是網頁摘要與短引文，部分是快取副本）。
- 改了：1 句。「多州提供」改成只寫讀到的 Massachusetts。
- 未核對：1 句：ChildPlus（NHSA 頁面讀取失敗）。
- 備註：eCFR、Ontario s.58(2)/s.62、BC Schedule C 三條法規與原文摘要相符。
