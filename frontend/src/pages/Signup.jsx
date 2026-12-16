import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { KktLogo } from "@/components/elite";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/context/AuthContext";
import api from "@/lib/api";
import { SignupForm } from "@/components/signup/SignupForm";
import { CodeStep } from "@/components/signup/CodeStep";

export default function Signup() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const [meta, setMeta] = useState(null);
  const [sent, setSent] = useState(null);
  useEffect(() => {
    api
      .get("/signup/meta")
      .then((r) => setMeta(r.data))
      .catch(() => setMeta({ enabled: false }));
  }, []);
  const created = (d) => {
    signIn(d);
    navigate("/dashboard?welcome=1", { replace: true });
  };
  return (
    <div className="v2 flex min-h-screen justify-center p-6 md:p-12" data-testid="signup-page">
      <div className="w-full min-w-0 max-w-[440px]">
        <KktLogo className="h-[64px]" testId="signup-logo" />
        <h2 className="mt-3 text-[30px] font-extrabold tracking-[-0.02em] text-ink-950">
          {sent ? "check your email." : "create your company."}
        </h2>
        <p className="e-sub">
          {sent ? `Enter the code sent to ${sent.masked_email}` : "you will be its Owner"}
        </p>
        {meta && !meta.enabled && (
          <p className="mt-8 text-sm text-txt-secondary" data-testid="signup-off">
            New companies cannot be created here.
          </p>
        )}
        {meta?.enabled && !sent && <SignupForm states={meta.states} onSent={setSent} />}
        {meta?.enabled && sent && (
          <CodeStep sent={sent} onCreated={created} onRestart={() => setSent(null)} />
        )}
        <Button asChild variant="ghost" className="mt-6" data-testid="signup-back-to-login">
          <Link to="/login">Back to sign in</Link>
        </Button>
      </div>
    </div>
  );
}
