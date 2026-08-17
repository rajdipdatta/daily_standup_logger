import { useEffect, useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { apiClient } from "@/lib/api-client";
import type { Project, Standup } from "@/lib/schema";
import { toast } from "sonner";
import { AlertTriangle } from "lucide-react";

const MAX = 2000;

export function StandupFormModal({
  open,
  onOpenChange,
  existing,
  assignedProjects,
  preselectedProjectId,
  disabledProjectIds = [],
  userId,
  onSubmitted,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  existing: Standup | null;
  assignedProjects: Project[];
  preselectedProjectId?: string;
  disabledProjectIds?: string[];
  userId: string;
  onSubmitted?: () => void;
}) {
  const [projectId, setProjectId] = useState("");
  const [completed, setCompleted] = useState("");
  const [working, setWorking] = useState("");
  const [blockers, setBlockers] = useState("");
  const [hasBlocker, setHasBlocker] = useState(false);
  const [confirmedBlocker, setConfirmedBlocker] = useState(true);
  const [errors, setErrors] = useState<string[]>([]);

  useEffect(() => {
    if (open) {
      if (existing) {
        setProjectId(existing.projectId);
        setCompleted(existing.completedYesterday);
        setWorking(existing.workingToday);
        setBlockers(existing.blockers ?? "");
        setHasBlocker(existing.hasBlocker);
      } else {
        const availableProjectIds = assignedProjects
          .map((p) => p.id)
          .filter((id) => !disabledProjectIds.includes(id));
        const defaultProjectId =
          preselectedProjectId && availableProjectIds.includes(preselectedProjectId)
            ? preselectedProjectId
            : (availableProjectIds[0] ?? "");
        setProjectId(defaultProjectId);
        setCompleted("");
        setWorking("");
        setBlockers("");
        setHasBlocker(false);
      }
      setErrors([]);
      setConfirmedBlocker(true);
    }
  }, [open, existing, assignedProjects, preselectedProjectId, disabledProjectIds]);

  const validate = () => {
    const e: string[] = [];
    if (!projectId) e.push("Please select a project");
    if (!completed.trim()) e.push("Please describe what you completed yesterday");
    if (!working.trim()) e.push("Please describe what you're working on today");
    if (completed.length > MAX) e.push("Completed Yesterday exceeds 2,000 characters");
    if (working.length > MAX) e.push("Working On Today exceeds 2,000 characters");
    if (blockers.length > MAX) e.push("Blockers exceeds 2,000 characters");
    if (hasBlocker && !blockers.trim()) e.push("Please describe the blocker before flagging");
    setErrors(e);
    return e.length === 0;
  };

  const submit = async () => {
    if (!validate()) return;
    if (existing) {
      await apiClient.updateStandup(existing.id, {
        completedYesterday: completed,
        workingToday: working,
        blockers,
        hasBlocker,
      });
      toast.success("Standup updated");
    } else {
      await apiClient.createStandup({
        projectIds: [projectId],
        completedYesterday: completed,
        workingToday: working,
        blockers,
        hasBlocker,
      });
      toast.success("Standup submitted");
    }
    onSubmitted?.();
    onOpenChange(false);
  };

  const availableProjects = assignedProjects.filter((p) => !disabledProjectIds.includes(p.id));

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{existing ? "Edit Standup" : "Log Today's Standup"}</DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          <div className="space-y-2">
            <Label>Project</Label>
            {assignedProjects.length === 0 ? (
              <p className="text-sm text-muted-foreground">You are not assigned to any projects.</p>
            ) : (
              <Select value={projectId} onValueChange={setProjectId} disabled={!!existing || availableProjects.length === 0}>
                <SelectTrigger>
                  <SelectValue placeholder="Select a project" />
                </SelectTrigger>
                <SelectContent>
                  {assignedProjects.map((p) => (
                    <SelectItem key={p.id} value={p.id} disabled={disabledProjectIds.includes(p.id)}>
                      {p.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
            {!existing && availableProjects.length === 0 && assignedProjects.length > 0 && (
              <p className="text-xs text-muted-foreground">You have already logged standup for all assigned projects today.</p>
            )}
          </div>

          <TextareaField
            label="Completed Yesterday"
            value={completed}
            onChange={setCompleted}
            placeholder="What did you finish?"
          />
          <TextareaField
            label="Working On Today"
            value={working}
            onChange={setWorking}
            placeholder="What's on deck?"
          />
          <TextareaField
            label="Blockers"
            value={blockers}
            onChange={setBlockers}
            placeholder="Anything in your way?"
          />

          <div className="flex items-start justify-between rounded-md border p-3">
            <div>
              <p className="font-medium text-sm">Flag as blocker</p>
              <p className="text-xs text-muted-foreground">Your PM will be notified immediately.</p>
            </div>
            <Switch
              checked={hasBlocker}
              onCheckedChange={(v) => {
                setHasBlocker(v);
                if (v) setConfirmedBlocker(false);
              }}
            />
          </div>

          {hasBlocker && !confirmedBlocker && (
            <div className="rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/20 p-3 text-sm flex gap-3">
              <AlertTriangle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
              <div className="flex-1">
                <p className="font-medium">Confirm blocker</p>
                <p className="text-xs text-muted-foreground mb-2">
                  This will alert your Project Manager. Continue?
                </p>
                <div className="flex gap-2">
                  <Button size="sm" onClick={() => setConfirmedBlocker(true)}>
                    Yes, flag it
                  </Button>
                  <Button size="sm" variant="ghost" onClick={() => setHasBlocker(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            </div>
          )}

          {errors.length > 0 && (
            <ul className="rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive list-disc pl-6 space-y-1">
              {errors.map((e) => (
                <li key={e}>{e}</li>
              ))}
            </ul>
          )}
        </div>

        <DialogFooter>
          <Button variant="ghost" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button onClick={() => void submit()}>{existing ? "Save Changes" : "Submit Standup"}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function TextareaField({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
}) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <Label>{label}</Label>
        <span className={`text-xs ${value.length > MAX ? "text-destructive" : "text-muted-foreground"}`}>
          {value.length}/{MAX}
        </span>
      </div>
      <Textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        rows={3}
      />
    </div>
  );
}
