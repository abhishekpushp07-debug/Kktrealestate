# Owner deploy note: 12.2.12 → 12.3.0

**Kya naya hai:** Settings mein **Launch reset** card. Sirf company ke Owner ko dikhta hai. Isse 15 Jan 2027 ke launch
se pehle saara test data ek baar mein hat jaata hai. Poora tareeka `memory/qa/release12/launch_reset_guide.md` mein hai.
- Pehle dry run hota hai: kya hatega aur kya rahega, ginti ke saath. Isme kuch nahi badalta.
- Switch ON (default): projects, towers, flats, rates, plans, staff aur phone links rehte hain. Bookings, customers,
  payments, bills aur reports ka data hat jaata hai.
- Switch OFF: projects, towers aur flats bhi hat jaate hain. Staff, roles, masters aur phone links rehte hain.
- Kuch bhi hatne se pehle poora backup banta hai aur check hota hai. Backup fail hua to kuch nahi hatega.
- Chalane ke liye teen cheezein chahiye: likha hua phrase, aapka PIN, aur button 3 second tak dabaye rakhna.
- Reset chalte waqt staff ka sign-in aur owner app dono "Launch reset in progress" dikhate hain. Khatam hote hi sab
  normal ho jaata hai. Number phir 0001 se shuru hote hain.
- Doosri companies ka data bilkul nahi chhua jaata.

**Kya nahi badla:** Jab tak aap reset nahi chalate, koi amount, report ya screen nahi badli. FIN, Universal aur
routes mein 0 farak hai.

**Kya karna hai:** Publish dabaiye. Reset **sirf** launch se pehle, guide padhkar, ek baar chalaiye.
