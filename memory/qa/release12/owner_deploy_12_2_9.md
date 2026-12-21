# Owner deploy note: 12.2.8 → 12.2.9

**Kya badla hai:** FIN-3 ab ledger jaisa hi dikhayega kaunsa bill khula hai; total, band, overdue sab wahi.
- Jab ek hi din due wale kai bill hon, FIN-3 ab wahi bill khula dikhata hai jo ledger dikhata hai. 10 bookings mein
  sirf bill ka label badla, paisa wahi.
- Paid / Partly paid status mein koi badlav nahi. Jo paisa aa chuka hai woh usi bill par rehta hai jahan pehle tha.
  Naya bill purane receipt ka paisa nahi lega. Naya receipt pehle wahi bill bharega jiski due pehle hai, pehle jaisa hi.
- Ek saath bane bills ka order ab hamesha bill number se tay hota hai, database ke order se nahi.
- Agar live data mein kabhi kisi booking ka status is wajah se sudhrega, to uski Activity mein ek entry aayegi: "Bill
  status realigned (no money moved)". Preview copy par aisi 0 entry aayi.

**Kya nahi badla:** Koi total, band, due, overdue, 90+, receipt ya void ka niyam nahi badla. Do bookings (BK-2526-3868,
BK-2526-3874) ka ₹1,11,422 abhi bhi 90+ mein dikhta hai. Wo aapke faisle ke liye ruka hai (PSPL1).

**Kab dikhega:** Publish karne ke baad.

**Kya karna hai:** Publish dabaiye. Koi data change ya training nahi chahiye.
