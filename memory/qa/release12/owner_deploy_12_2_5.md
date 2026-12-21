# Owner deploy note: 12.2.4 → 12.2.5

**Kya badla hai (staff ke liye):** kuch bhi naya button ya screen nahi. 12.2.5 ek **security release** hai: server aur website ki purani libraries update ki gayi hain, aur server ab bahut bade ya ajeeb requests ko pehle hi mana kar deta hai. Plus **naya ruby KKT logo** website par (login, sidebar, member card).

**Naya logo (Day + Night):** login page, sidebar aur Elite member card par naya ruby "KKT" logo dikhega, din (Day) aur raat (Night) dono theme mein. Purana logo apne aap hat jaata hai, kuch karna nahi hai.

**PDF par logo (aapko ek baar karna hai):** receipts, bill letters aur baaki PDFs par logo "Company & letterhead" se aata hai, wo apne aap nahi badalta.
1. Ye file download karein: **https://billpe.com/brand/kkt_logo_ruby_master.png** (Publish ke baad khulegi).
2. Kholiye **https://billpe.com/masters/company** (Masters → Company & letterhead).
3. "Logo" mein ye file upload karein aur **Save** karein.
4. Ek receipt PDF khol kar dekh lein ki naya logo aa gaya.

**Ek baar kya chalega:** kuch naya nahi. Publish ke baad pehli start par hamesha wale version-bump steps chalenge, jo 0 changes karte hain.

**Paisa:** koi change nahi. 396 money answers aur 23 Universal presets 12.2.4 jaise hi hain (0 differences).

**Deploy kaise karein:** hamesha ki tarah Publish ("Replace Published Website", existing database rakhein). Phir billpe.com kholein; health page par version **12.2.5** dikhna chahiye.

**Kuch galat lage to:** orchestrator ko batayein. Publish screen se 12.2.4 par wapas jaana possible nahi hai (12.2.4 ka code 12.2.5 ke data par theek chalta hai, ye humne check kiya hai).
