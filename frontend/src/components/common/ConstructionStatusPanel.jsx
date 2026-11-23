import { Link } from "react-router-dom";
import { plural } from "@/lib/format";
import { WhyDisabled } from "@/components/common/WhyDisabled";
import { NativeSelect } from "@/components/common/EliteInputs";
import { Check, Undo2 } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { useConstructionStatus } from "./construction/useConstructionStatus";
import { StageRow } from "./construction/StageRow";
import { ConfirmStagesDialog, UndoStageDialog } from "./construction/StageDialogs";
import { ConstructionPhotos } from "@/components/common/ConstructionPhotos";
import { JourneyPanel } from "@/components/common/JourneyPanel";

export function ConstructionStatusPanel({ blockId, onChanged }) {
  const { can } = useAuth();
  const {
    data,
    journey,
    setJourney,
    target,
    setTarget,
    confirm,
    setConfirm,
    preview,
    notes,
    setNotes,
    showCustomers,
    setShowCustomers,
    busy,
    undoOpen,
    setUndoOpen,
    reason,
    setReason,
    savePlanned,
    openConfirm,
    apply,
    undo,
  } = useConstructionStatus(blockId, onChanged);
  if (!data) return <div className="card p-5 text-sm text-txt-muted">Loading…</div>;
  const canEdit = can("construction.stage.update") || can("construction.update.complete");
  const pending = data.stages.filter((s) => s.status !== "Completed");
  if (!data.stages.length)
    return (
      <div className="card p-5 text-sm" data-testid="cs-no-stage-plan">
        <p className="font-semibold text-ink-950">No stage plan yet</p>
        <p className="mt-1 text-txt-secondary">
          This tower has no construction stages until its stage plan is saved.
        </p>
        <Link
          to={`/masters/stage-plans?project=${data.block?.project_id || ""}&block=${blockId}`}
          className="mt-3 inline-block underline"
          data-testid="cs-create-stage-plan"
        >
          Create stage plan
        </Link>
      </div>
    );
  return (
    <div className="space-y-5" data-testid="construction-status-panel">
      <JourneyPanel
        entityType="block"
        entityId={blockId}
        open={!!journey}
        onOpenChange={(o) => !o && setJourney(null)}
        initialAuditId={journey}
      />
      <div className="card p-5">
        <div className="flex flex-wrap items-center gap-3">
          <div>
            <p className="label-xs">Construction status</p>
            <p className="text-2xl font-bold text-ink-950" data-testid="cs-percent">
              {data.construction_percent}%{" "}
              <span className="text-sm font-normal text-txt-secondary">
                · {data.current_stage ? `current: ${data.current_stage.name}` : "not started"}
                {data.next_stage ? ` · next: ${data.next_stage.name}` : ""}
              </span>
            </p>
          </div>
          {canEdit && (
            <div className="ml-auto flex items-center gap-2">
              <NativeSelect
                className="input !h-10 w-auto"
                value={target}
                onChange={(e) => setTarget(e.target.value)}
                data-testid="cs-stage-select"
              >
                <option value="">Mark stage completed…</option>
                {pending.map((s) => (
                  <option key={s.stage_id} value={s.stage_id}>
                    {s.seq}. {s.name}
                  </option>
                ))}
              </NativeSelect>
              <WhyDisabled reason={!target ? "Pick the stage the tower has reached" : null}>
                <Button
                  className="bg-ink-950 hover:bg-ink-800"
                  disabled={!target}
                  onClick={openConfirm}
                  data-testid="cs-mark-btn"
                >
                  <Check className="mr-1 h-4 w-4" />
                  Update
                </Button>
              </WhyDisabled>
              {(can("construction.stage.undo") || can("construction.update.undo")) &&
                data.current_stage && (
                  <Button
                    variant="outline"
                    onClick={() => setUndoOpen(true)}
                    data-testid="cs-undo-btn"
                  >
                    <Undo2 className="mr-1 h-4 w-4" />
                    Undo last
                  </Button>
                )}
            </div>
          )}
        </div>
        <p className="mt-2 text-xs text-txt-secondary">
          {plural(data.active_bookings, "active booking")} in this tower — completing a stage raises
          the linked plan installments automatically.
        </p>
        <ol className="mt-5 space-y-2" data-testid="cs-timeline">
          {data.stages.map((s) => (
            <StageRow
              key={s.stage_id}
              s={s}
              canEdit={canEdit}
              savePlanned={savePlanned}
              setJourney={setJourney}
            />
          ))}
        </ol>
      </div>
      <ConstructionPhotos
        blockId={blockId}
        projectId={data.block?.project_id}
        milestones={data.stages.map((s) => ({
          seq: s.seq,
          name: s.name,
          status: s.status,
          progress_note: s.progress_note,
        }))}
      />
      <UndoStageDialog {...{ data, undoOpen, setUndoOpen, reason, setReason, undo }} />
      <ConfirmStagesDialog
        {...{
          confirm,
          setConfirm,
          preview,
          notes,
          setNotes,
          showCustomers,
          setShowCustomers,
          busy,
          apply,
        }}
      />
    </div>
  );
}
