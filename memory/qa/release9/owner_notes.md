# Release 9: owner ke liye notes (seedhi baat)

## KKT ke liye kya naya hai
1. **FIN-2 "Cheques in hand" ab sahi.** Period ke aakhri din tak jo bhi cheque / DD clear ya bounce nahi hua, woh "in hand" mein dikhega, chahe cheque purani date ka ho. Pehle sirf period ke andar ki date wale cheque gine jaate the.
2. **Numbers mein gap nahi.** Customer code, Lead number, Refund, Waiver aur Service request: ab koi save fail ya refuse ho, to number barbaad nahi hota. Purane number waise hi rahenge, kuch bhi renumber nahi hua.
3. **Universal book ab P5 right ke saath hi khulega.** Universal book mein P5 ke chapter hote hain. Isliye ab woh sirf unhe dikhega jinke paas **P5 report right** (Cash vs Account) bhi hai.
   - Admin, Project Admin aur Accounts (shipped roles) ke liye kuch nahi badla.
   - Agar kisi custom role ko "Customer status" mila hai par P5 nahi, to Universal book uske menu se hat jaayega. Customer status pehle jaisa khulega.
   - Access screen par Universal line ke neeche likha aayega: "P5 report right bhi chahiye".
4. **Owner app (server side), naye reports:** SAL-1, Universal book, Cash day, History aur CUS-1. Figures website jaise hi hain.
   - Universal book aur Cash day phone par sirf P5 right walon ko milenge.
   - Phone app mein figure tap karke rows (drill) abhi nahi hain. Woh baad mein aayega.
   - Phone app khud abhi bana nahi hai.
5. **Doosri companies** (BillPe par) ko inme se kuch naya nahi dikhta: na owner app, na SitePe. Unke liye "P5" ki jagah "Cash" likha aata hai.
6. **Peeche ka kaam:** dev backup ab ek private jagah par bhi rakha jaata hai, aur kuch test aur tool fix hue hain.

## Aapko kya karna hai
- Abhi kuch nahi. Hamari independent preview testing pehle hogi. Uske baad hi aapko batayenge.
