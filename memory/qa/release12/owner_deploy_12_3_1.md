# Owner deploy note: 12.3.0 → 12.3.1

**Kya naya hai:** Launch reset ke baad pehla din saaf dikhe, iske liye teen cheezein.
1. **Activity reset ke baad se:** Global history, Audit aur Audit Trail report ab seedha launch reset ke baad ki
   entries dikhate hain. Upar likha aata hai "Since launch reset on <date> · Show older". Show older dabane par purani
   test history bhi dikhti hai. Koi entry badli ya hati nahi hai. Jis company ne reset nahi chalaya, wahan sab pehle
   jaisa hai.
2. **Home par "Ready for launch" card:** sirf Owner aur Admins ko dikhta hai. Har line asli data se tick hoti hai:
   logo, project/tower/flat (switch OFF ke baad), rates, payment plan, staff PIN (kitno ka PIN baaki hai), pehli
   booking aur pehli receipt. Line par click karte hi woh screen khulti hai. Sab ho jaane par ya ✕ dabane par card
   chala jaata hai.
3. **Summary PDF:** Launch reset ke Done mein, aur history mein "Launch reset" line kholne par. Letterhead par ek page:
   kisne chalaya, kab, switch, kya hata, kya raha, aur backup id.

Sign-in ke turant baad cards dikhne lagte hain, page reload karne ki zaroorat nahi.

**Kya nahi badla:** paise ka koi hisaab, koi report total ya koi rule nahi badla. FIN aur Universal mein 0 farak hai.
Purani history ki ek bhi entry nahi badli.

**Kya karna hai:** Publish dabaiye. Guide `memory/qa/release12/launch_reset_guide.md` mein "Reset ke baad aap kya
dekhenge" wala hissa naya hai.
