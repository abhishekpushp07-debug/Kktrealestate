# Owner deploy note: 12.2.11 → 12.2.12

**Kya badla hai:**
- **Refund ka ek hi niyam:** Cancel booking ka refund ab har report mein ek hi tareeke se gina jaata hai: Universal,
  Cancellations report, CUS-2 / CUS-5, FIN, owner app, Excel / PDF. Agar refund do hisson mein diya gaya (split), to
  dono hisse milkar ek refund hain. Poora diya gaya refund ab kahin bhi "baaki" nahi dikhega.
  - Pehle Universal ek poore diye gaye refund ka ek hissa "baaki" dikha deta tha.
  - Agar ek booking ke do refund abhi tak paid nahi hain, to status sabse naye refund ka dikhega.
- **Koi row chupke se nahi kategi:** Cancellations, Sales leads, Plan assignments aur project structure ab saari rows
  dikhate hain. Pehle 500 / 5000 / 20000 par list kat jaati thi.
  - Outstanding screen par 2000 se zyada bookings hon to upar likha aayega "Showing 2,000 of N rows · the CSV has every
    row". Sabse bada baaki pehle aata hai, aur CSV mein saari rows hain.

**Kya nahi badla:** FIN reports mein koi farak nahi. Baaki koi amount, total ya status nahi badla.

**Kab dikhega:** Publish karne ke baad. **Kya karna hai:** Publish dabaiye. Koi data change ya training nahi chahiye.
Saara abhi ka data test data hai, 15 Jan 2027 ke launch se pehle hata diya jaayega.
