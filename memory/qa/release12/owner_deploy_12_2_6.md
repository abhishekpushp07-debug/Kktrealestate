# Owner deploy note: 12.2.5 → 12.2.6

**Kya badla hai (staff ke liye):** chhote sudhaar, koi naya button nahi.
- **Sidebar band (collapsed) karne par** ab upar ek saaf, padhne layak ruby **"KKT"** nishaan dikhta hai (pehle bahut chhota logo tha). Khula sidebar aur login page ka logo waise hi hain.
- **Login page par Day / Night badalne par** ab "Theme not saved — will retry" wala message nahi aata. Sign in se pehle chuna hua theme isi phone / computer par yaad rehta hai (reload ke baad bhi). Sign in ke baad theme pehle ki tarah aapke account mein save hota hai.
- **Collections report (FIN-2):** jab do payment modes bilkul barabar paisa laate hain, to "… brought the most" ab hamesha ek hi mode batata hai: jis mode mein zyada receipts hain wo, aur receipts bhi barabar hon to modes ki fixed list ka pehla (Cash, Cheque, NEFT / RTGS, UPI, DD, Loan). Website aur owner app dono mein same. Koi rakam nahi badli.
- **Owner app → Cash day book:** sirf "To" (ya sirf "From") date chunne par ab wahi ek din khulta hai. Pehle sirf pichhli "To" date chunne par "Some filters no longer exist — reset?" aa jaata tha. 92 din se lambi range abhi bhi mana hai (website ka hi niyam).

**Aapko kuch karna hai?** Nahi. Logo files apne aap aa jaati hain; PDF letterhead wala logo 12.2.5 jaisa hi rahega.

**Ek baar kya chalega:** kuch naya nahi. Publish ke baad pehli start par hamesha wale version-bump steps chalenge, jo 0 changes karte hain.

**Paisa:** koi change nahi. 396 money answers aur 23 Universal presets 12.2.5 jaise hi hain (0 differences).

**Deploy kaise karein:** hamesha ki tarah Publish ("Replace Published Website", existing database rakhein). Phir billpe.com kholein; health page par version **12.2.6** dikhna chahiye. Owner app (phone) ke liye kuch alag install nahi karna; Cash day book wala sudhaar server se aata hai.

**Kuch galat lage to:** orchestrator ko batayein. 12.2.5 ka code 12.2.6 ke data par theek chalta hai (ye humne check kiya hai), lekin Publish screen se wapas jaana possible nahi hai.
