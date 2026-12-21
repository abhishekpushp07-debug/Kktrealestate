# Owner deploy note: 12.2.9 → 12.2.10

**Kya badla hai:** FIN-5 (aane wala paisa) ki "Billed" list mein, jab ek hi din due wale kai bill hon, ab wahi bill khula
dikhega jo ledger aur FIN-3 dikhate hain. 5 bookings mein sirf bill ka naam badla.
- Har mahine ka total, har booking ka total aur saare amounts wahi hain.
- CUS-1 mein customer ki pehli booking ab hamesha booking number se tay hoti hai. Aaj ke data mein kisi customer par
  farak nahi.

**Kya nahi badla:** Koi total, band, due, overdue, receipt ya status nahi badla. PSPL1 (₹1,11,422) abhi bhi aapke faisle
ke liye ruka hai.

**Kab dikhega:** Publish karne ke baad. **Kya karna hai:** Publish dabaiye. Koi data change ya training nahi chahiye.
