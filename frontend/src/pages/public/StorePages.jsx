import { BASE_PATH } from "@/lib/api";

// STP (REQ-1479…1485): the public privacy and account-deletion pages. Plain text, no API call, no company data.
// Every sentence is true of today's code: the claims table is memory/qa/phaseSTP/claims.md.
const UPDATED = "12 December 2026";

const PRIVACY = [
  [
    "Who runs it",
    [
      "BillPe ERP is the business software your company uses for its real-estate projects, on the website and in the owner app on a phone.",
      "Each company has its own account. The company's Owner decides who has a login and what each person may see.",
    ],
  ],
  [
    "What is kept",
    [
      "Staff logins: name, email or phone, role and rights. Passwords and PINs are kept only as bcrypt hashes, never as text.",
      "The company's own records: projects, towers, flats, customers, bookings, bills, payments, documents and the files staff upload.",
      "PAN and Aadhaar numbers and bank account numbers are encrypted in the database (Fernet encryption).",
      "A history of changes and sign-ins: what was done, by whom, when and from which IP address. Sign-ins also note the browser or app used.",
      "For a phone linked to the owner app: the device's name and a link key, kept on the server only as a hash.",
    ],
  ],
  [
    "On the phone",
    [
      [
        "The owner app keeps its link key in the phone's secure storage.",
        "Report answers are kept only in memory, never written to the phone.",
        "Only display settings, such as light or dark, are saved in the phone's ordinary storage.",
      ],
      "When the company is locked, the app wipes those answers. When the phone is unlinked, it also deletes its link key.",
      "The owner app has no analytics or crash-reporting service.",
    ],
  ],
  [
    "Who sees it",
    [
      [
        "Only the company's own users, each by the rights the Owner gives them.",
        "Every record belongs to one company, and the ERP shows it only to that company's users.",
      ],
      [
        "The service runs on its hosting platform (Emergent).",
        "Uploaded pictures and documents are kept in private storage with Supabase or with the hosting platform.",
        "Each night a backup copy is made with the hosting platform and, when Supabase storage is on, a second copy with Supabase.",
        "Emails the ERP sends go out through the hosting platform's email service.",
      ],
      [
        "The website loads the hosting platform's own script (emergent-main.js) on every page.",
        "The hosting platform's analytics (PostHog, sent to ap.emergent.sh) do not run on the sign-in pages, on any page of the ERP, or on these two pages.",
        "They may start only on a purely public page listed for them, and today no page is listed.",
      ],
    ],
  ],
  [
    "How long",
    [
      [
        "The company's records stay until the company changes or removes them.",
        "The ERP never deletes an entry from the history of changes, and has no way to edit one.",
      ],
      [
        "Report books built for download (the Universal and Powerful books) are deleted after 24 hours.",
        "A browser sign-in ends after 7 days without use (the default setting).",
      ],
      [
        "Backup copies with the hosting platform are removed after 30 days.",
        "Copies with Supabase are removed oldest first when room is needed, always keeping at least the two newest checked copies.",
      ],
    ],
  ],
  [
    "Your choices",
    [
      "Ask your company's Owner to change what you can see, to correct your details, or to turn your login off (see Account deletion).",
      "The Owner can unlink any phone from the owner app at once, and any phone can unlink itself.",
    ],
  ],
];

const DELETION = [
  [
    "How to ask",
    [
      [
        "Your login belongs to your company's account, so your company's Owner turns it off: " +
          'Settings → Users → your name → Access switched off (it then reads "Disabled — cannot sign in").',
      ],
      "Ask the Owner, or a person the Owner allows to manage users, to do this for you.",
    ],
  ],
  [
    "What happens at once",
    [
      "You can no longer sign in, with a password or a PIN.",
      "Every session you had open on any browser ends.",
      "A phone you linked to the owner app stops working.",
    ],
  ],
  [
    "What is kept",
    [
      "The login is deactivated, not erased. Your name stays on the records and the history you took part in, because the company's books must stay complete.",
      "The Owner can turn the login back on later.",
    ],
  ],
];

function Section({ title, lines }) {
  return (
    <section className="mt-8">
      <h2 className="text-base md:text-lg font-semibold text-ink-950">{title}</h2>
      <ul className="mt-2 space-y-2 text-sm md:text-base leading-relaxed text-txt-secondary list-disc pl-5">
        {lines.map((l) => {
          const t = [].concat(l).join(" "); // a long line is kept as its sentences (160-char source rule)
          return <li key={t}>{t}</li>;
        })}
      </ul>
    </section>
  );
}

export default function StorePage({ page }) {
  const privacy = page === "privacy";
  const parts = privacy ? PRIVACY : DELETION;
  return (
    <main className="min-h-screen bg-white px-5 py-10 md:py-16" data-testid={`store-page-${page}`}>
      <article className="mx-auto max-w-2xl">
        <p className="text-xs uppercase tracking-widest text-txt-muted">BillPe ERP</p>
        <h1
          className="mt-2 text-3xl md:text-4xl font-semibold text-ink-950"
          data-testid="store-page-title"
        >
          {privacy ? "Privacy" : "Account deletion"}
        </h1>
        <p className="mt-2 text-sm text-txt-muted" data-testid="store-page-updated">
          Last updated {UPDATED}
        </p>
        {parts.map(([t, l]) => (
          <Section key={t} title={t} lines={l} />
        ))}
        <p className="mt-10 text-sm text-txt-secondary" data-testid="store-page-contact">
          Questions about your login or your records go to your company's Owner, who runs your
          company's account.
        </p>
        <nav className="mt-6 flex gap-4 text-sm">
          <a
            className="underline text-txt-secondary"
            href={`${BASE_PATH}/${privacy ? "account-deletion" : "privacy"}`}
            data-testid="store-page-other"
          >
            {privacy ? "Account deletion" : "Privacy"}
          </a>
          <a
            className="underline text-txt-secondary"
            href={`${BASE_PATH}/login`}
            data-testid="store-page-login"
          >
            Sign in
          </a>
        </nav>
      </article>
    </main>
  );
}
