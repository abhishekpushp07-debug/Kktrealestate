# Launch reset: Owner guide (billpe.com, 15 Jan 2027 launch se pehle)

**Yeh kya karta hai:** Aapki company ka saara test data hata deta hai: customers, leads, bookings, bills, receipts,
refunds, messages, documents. Aap fresh launch kar sakte hain. Doosri companies ko kabhi nahi chhuta.

**Kaun chala sakta hai:** Sirf company ka Owner. Super Admin, staff ya owner app se yeh button dikhta hi nahi; koi
koshish kare to 403.

## Kadam (5 minute)
1. billpe.com par Owner ke roop mein sign in karein → **Settings** → neeche **Launch reset** card.
2. **Dry run** card mein hi dikh jaata hai (kuch nahi badalta):
   - "Will be deleted": kitne customers, bookings, receipts waghairah jaayenge.
   - "Will be kept": projects, towers, flats, plans, staff logins, phone links.
3. **"Keep my setup"** switch:
   - **ON (default, recommended):** projects, towers, flats, payment plans, rate cards, parking, website rehte hain. Saare
     flats wapas **Available** ho jaate hain.
   - **OFF:** projects aur setup bhi chale jaate hain. Sirf company profile, logo, letterhead, roles, staff aur phone
     links rehte hain. Master lists (payment modes, flat types, templates) bhi rehte hain.
4. Box mein likhiye: **RESET <company code> FOR LAUNCH** (card par exact phrase likha hai), apna **PIN** daaliye, phir
   laal button ko **3 second dabaaye rakhiye**.
5. Pehle **poora backup** banta hai. Backup fail ho to kuch bhi delete nahi hota; message dikhega, thodi der baad
   dobara try karein.
6. Backup ke baad company **lock** ho jaati hai. Staff aur owner app ko "Launch reset in progress — back in a few
   minutes" dikhega. Progress bar chalti hai.
7. **Done:** backup id, integrity OK aur samay dikhega. Staff phir se sign in kar sakte hain. Numbering 1 se shuru
   hogi (isi FY ka format). Company history mein ek "Launch reset" entry banti hai.

## Agar beech mein ruk jaaye
Server restart ya internet jaane par company locked rehti hai. Launch reset card khol kar wahi phrase + PIN + 3 second
hold dobara karein: reset wahin se poora ho jaata hai. Naya backup nahi banta; pehla backup hi asli "pehle ka" data hai.

## Dhyan rakhein
- 10 minute mein dobara chalane par mana kar deta hai ("wait N min").
- **Wapas laana:** backup id note kar lijiye. Galti hone par support ko yeh id bataiye; pura data usi backup se wapas
  aata hai. Storage ki files hata'i nahi jaatin, isliye backup restore hamesha kaam karega.
- Company ki activity history (audit) rehti hai. Woh kabhi delete nahi hoti, design se.
- Sabse achha samay: staff ko pehle bata dein, launch se ek din pehle, kaam ke ghanton ke baad.

## Reset ke baad aap kya dekhenge (12.3.1)
- **Done ke saath "Summary PDF":** letterhead par ek page. Usme likha hota hai:
  - reset kisne chalaya aur kab (shuru aur khatam);
  - switch ON tha ya OFF;
  - kya hata, kitna;
  - kya raha, kitna;
  - backup id.
  Isse print karke file mein rakh lijiye. Global history mein "Launch reset" wali line kholne par bhi yahi PDF milti hai.
- **Activity / Global history / Audit Trail report:** ab ye seedha reset ke baad se dikhte hain. Upar ek chip aati
  hai: "Since launch reset on <date> · Show older". **Show older** dabane par purani (test) history bhi dikh jaati hai,
  bilkul pehle jaisi. Koi purani entry badli ya hati nahi hai. Jis company ne reset nahi chalaya, wahan kuch nahi
  badla.
- **Home par "Ready for launch" card:** Owner aur Admins ko dikhta hai. Har line asli data se tick hoti hai:
  - company logo;
  - project, tower aur flat (sirf switch OFF wale reset ke baad);
  - rates;
  - payment plan;
  - staff ka PIN (kitne staff ka PIN abhi baaki hai, woh bhi dikhta hai);
  - pehli booking;
  - pehli receipt.
  Har line par click karke seedha us screen par pahunchte hain. Sab tick ho jaane par card khud chala jaata hai. ✕
  dabakar pehle bhi band kar sakte hain.
