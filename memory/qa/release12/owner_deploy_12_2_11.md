# Owner deploy note: 12.2.10 → 12.2.11

**Kya badla hai:** Kai reports aur lists (Outstanding, Advances, Cancellations, Upcoming dues, Agreement desk, Sales team,
Construction progress, project setup, Universal ke options, customer timeline, waghairah) mein jab do rows barabar hon,
ab unka kram (order) hamesha ek jaisa rahega. Pehle yeh database ke padhne ke kram par chalta tha.
- Home par "Overdue" list ab sach mein sabse bade 8 baaki bill dikhati hai. Pehle sabse bada baaki, phir purani due date,
  phir bill number. Jab do bill ka baaki bilkul barabar ho, tabhi list mein kaunsa bill aaye yeh badal sakta hai.
- Tower template ke preview mein payment plans ab template ke apne kram mein dikhte hain.

**Kya nahi badla:** Koi amount, total, band, due, overdue, receipt ya status nahi badla. Finance reports aur Universal
reports mein amount ka farak 0 hai.

**Faisle:** PSPL1 band kiya gaya: aapke faisle ke mutabik jaisa hai waisa (90+). Saara abhi ka data test data hai, 15 Jan
2027 ke launch se pehle hata diya jaayega.

**Kab dikhega:** Publish karne ke baad. **Kya karna hai:** Publish dabaiye. Koi data change ya training nahi chahiye.
