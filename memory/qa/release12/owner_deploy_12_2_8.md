# Owner deploy note: 12.2.7 → 12.2.8

**Kya badla hai (staff ke liye):** Reports ki Excel "Data" sheet aur detail list mein rows ab hamesha ek hi order mein aati
hain (booking number ke hisaab se). Pehle same report do baar kholne par kabhi-kabhi rows upar-neeche ho jaati thi.
- Ye FIN-1, FIN-3, FIN-5, CUS-1, CUS-2 aur CUS-5 par laagu hai.
- **Koi bhi amount, total, due, overdue ya band nahi badla.** Sirf rows ka order fix hua hai. 12.2.7 aur 12.2.8 ka
  pura FIN comparison kiya: 0 farak.

**Kya nahi badla:** FIN-3 kaunsa bill khula dikhata hai, ye abhi wahi hai (12.2.7 jaisa). Ledger ke saath iska milaan
(ORD2) aapke faisle ke liye ruka hua hai, kyunki usse Paid / Partly paid status badal sakte hain.

**Kab dikhega:** Publish karne ke baad. Tab tak live app 12.2.7 par chalta rahega.

**Kya karna hai:** Publish dabaiye. Koi data change, migration ya staff training nahi chahiye.
