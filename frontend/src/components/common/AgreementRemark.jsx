/** 3O REQ-652: the stored overflow remark on an Account bill raised beyond 10 % before the agreement. */
export function AgreementRemark({ text, testId }) {
  if (!text) return null;
  return (
    <span
      className="mt-0.5 inline-block rounded-full bg-brick-50 px-2 py-0.5 text-[10px] font-bold text-brick"
      data-testid={testId}
    >
      {text}
    </span>
  );
}
