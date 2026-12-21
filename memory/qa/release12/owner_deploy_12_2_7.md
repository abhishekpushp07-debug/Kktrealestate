# Owner deploy note: 12.2.6 → 12.2.7

**Kya badla hai (staff ke liye):** kuch naya dikhega nahi. Sirf andar ka sudhaar hai.
- **Reports ki list ka order ab pakka hai.** Jab do rows ki value barabar hoti hai (jaise do receipts ki same rakam, ya same din), to pehle har baar unka order badal sakta tha. Ab drill-down list, Excel ki "Data" sheet aur Collections (FIN-2) ki lists har baar ek hi order mein aati hain. Jin rows ki value alag hai, unka order bilkul pehle jaisa hai.
- **Error log saaf.** Jab koi report galat filter par mana karti hai (jaise 92 din se lambi date range), to server ab extra "Future exception was never retrieved" line nahi likhta. Screen par message bilkul pehle jaisa hi aata hai.

**Aapko kuch karna hai?** Nahi.

**Paisa:** koi change nahi. 396 money answers aur 23 Universal presets 12.2.6 jaise hi hain (0 differences). Sirf barabar-value wali rows ka order fix hua hai.

**Deploy kaise karein:** hamesha ki tarah Publish karein ("Replace Published Website", existing database rakhein). Phir billpe.com kholein; health page par version **12.2.7** dikhna chahiye. Owner app (phone) mein kuch install nahi karna.

**Kuch galat lage to:** orchestrator ko batayein. Humne check kiya hai ki 12.2.6 ka code 12.2.7 ke data par theek chalta hai, lekin Publish screen se wapas jaana possible nahi hai.
