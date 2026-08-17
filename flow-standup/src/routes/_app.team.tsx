import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { useCurrentUser } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import { PageHeader, EmptyState } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { format, parseISO, isSameDay, addDays, subDays } from "date-fns";
import { ChevronLeft, ChevronRight, Download, AlertCircle, MessageSquarePlus, CheckCircle2 } from "lucide-react";
import { toast } from "sonner";
import type { Project, Standup, User } from "@/lib/schema";

export const Route = createFileRoute("/_app/team")({
  head: () => ({ meta: [{ title: "Team Standups — Standup Logger" }] }),
  component: TeamPage,
});

function TeamPage() {
  const user = useCurrentUser();
  const [projects, setProjects] = useState<Project[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [standups, setStandups] = useState<Standup[]>([]);
  const [loading, setLoading] = useState(true);

  const [date, setDate] = useState(new Date());
  const [projectFilter, setProjectFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState<"all" | "submitted" | "missing">("all");
  const [exportOpen, setExportOpen] = useState(false);
  const [noteTarget, setNoteTarget] = useState<string | null>(null);

  if (!user) return null;

  const loadTeamData = async () => {
    try {
      setLoading(true);
      const [activeProjects, archivedProjects] = await Promise.all([
        apiClient.listProjects({ page: 1, limit: 100, isArchived: false }),
        apiClient.listProjects({ page: 1, limit: 100, isArchived: true }),
      ]);
      const allProjects = [
        ...((activeProjects.data as Project[]) ?? []),
        ...((archivedProjects.data as Project[]) ?? []),
      ];
      setProjects(allProjects);

      let page = 1;
      const limit = 100;
      const allUsers: User[] = [];
      while (true) {
        const result = await apiClient.listUsers({ page, limit });
        const chunk = (result.data as User[]) ?? [];
        allUsers.push(...chunk);
        if (chunk.length < limit) break;
        page += 1;
      }
      setUsers(allUsers);

      page = 1;
      const allStandups: Standup[] = [];
      while (true) {
        const result = await apiClient.listStandups({ page, limit });
        const chunk = (result.data as Standup[]) ?? [];
        allStandups.push(...chunk);
        if (chunk.length < limit) break;
        page += 1;
      }
      setStandups(allStandups);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load team data";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadTeamData();
  }, []);

  const myProjects = projects.filter((p) => !p.isArchived && p.pmUserId === user.id);
  const activeProjects =
    projectFilter === "all" ? myProjects : myProjects.filter((p) => p.id === projectFilter);

  const groups = useMemo(() => {
    return activeProjects.map((p) => {
      const projectStandups = standups.filter(
        (s) => s.projectId === p.id && isSameDay(parseISO(s.submittedAt), date),
      );
      const submittedUserIds = new Set(projectStandups.map((s) => s.userId));
      const members = p.members
        .map((id) => users.find((u) => u.id === id))
        .filter((u): u is NonNullable<typeof u> => !!u);
      const missing = members.filter((m) => !submittedUserIds.has(m.id));
      return { project: p, standups: projectStandups, missing, members };
    });
  }, [activeProjects, standups, users, date]);

  const allMissing = groups.flatMap((g) =>
    g.missing.map((m) => ({ user: m, project: g.project })),
  );

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <PageHeader
        title="Team Standups"
        description="Daily consolidated view across your projects"
        actions={
          <Button onClick={() => setExportOpen(true)}>
            <Download className="h-4 w-4 mr-2" /> Export
          </Button>
        }
      />

      <Card className="mb-4">
        <CardContent className="pt-6 flex flex-col md:flex-row md:items-center gap-3">
          <div className="flex items-center gap-2">
            <Button variant="outline" size="icon" onClick={() => setDate((d) => subDays(d, 1))}>
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <div className="px-3 py-1.5 rounded-md bg-muted font-medium text-sm min-w-44 text-center">
              {format(date, "EEEE, MMM d")}
            </div>
            <Button variant="outline" size="icon" onClick={() => setDate((d) => addDays(d, 1))}>
              <ChevronRight className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setDate(new Date())}>
              Today
            </Button>
          </div>
          <div className="flex flex-1 gap-2 md:justify-end">
            <Select value={projectFilter} onValueChange={setProjectFilter}>
              <SelectTrigger className="w-44">
                <SelectValue placeholder="All projects" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All projects</SelectItem>
                {myProjects.map((p) => (
                  <SelectItem key={p.id} value={p.id}>
                    {p.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={statusFilter} onValueChange={(v) => setStatusFilter(v as typeof statusFilter)}>
              <SelectTrigger className="w-36">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All status</SelectItem>
                <SelectItem value="submitted">Submitted</SelectItem>
                <SelectItem value="missing">Missing</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {loading && <p className="mb-4 text-sm text-muted-foreground">Loading team data...</p>}

      {allMissing.length > 0 && (
        <Card className="mb-4 border-amber-500/30 bg-amber-50/50 dark:bg-amber-950/10">
          <CardContent className="pt-6">
            <div className="flex items-start gap-3">
              <AlertCircle className="h-5 w-5 text-amber-600 mt-0.5" />
              <div>
                <p className="font-medium">{allMissing.length} missing submission{allMissing.length === 1 ? "" : "s"}</p>
                <p className="text-sm text-muted-foreground mt-1">
                  {allMissing.map((m) => `${m.user.fullName} (${m.project.name})`).join(", ")}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {groups.length === 0 && (
        <EmptyState title="No projects" description="You don't manage any projects yet." />
      )}

      <div className="space-y-4">
        {groups.map((g) => {
          const filteredSt = statusFilter === "missing" ? [] : g.standups;
          const showRows = statusFilter !== "missing";
          return (
            <Card key={g.project.id}>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle className="text-base">{g.project.name}</CardTitle>
                <Badge variant="outline">
                  {g.standups.length} / {g.members.length} submitted
                </Badge>
              </CardHeader>
              <CardContent className="space-y-3">
                {showRows && filteredSt.length === 0 && (
                  <p className="text-sm text-muted-foreground italic">No submissions for this date.</p>
                )}
                {showRows &&
                  filteredSt.map((s) => {
                    const dev = users.find((u) => u.id === s.userId);
                    return (
                      <div
                        key={s.id}
                        className={`rounded-md border p-4 ${
                          s.hasBlocker && !s.blockerResolved
                            ? "border-destructive/40 bg-destructive/5"
                            : "border-border"
                        }`}
                      >
                        <div className="flex items-center justify-between mb-3">
                          <div className="flex items-center gap-2">
                            <Avatar className="h-7 w-7">
                              <AvatarFallback className="text-xs">
                                {dev?.fullName
                                  .split(" ")
                                  .map((p) => p[0])
                                  .slice(0, 2)
                                  .join("")}
                              </AvatarFallback>
                            </Avatar>
                            <div>
                              <p className="text-sm font-medium">{dev?.fullName}</p>
                              <p className="text-xs text-muted-foreground">
                                {format(parseISO(s.submittedAt), "h:mm a")}
                              </p>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            {s.isLate && <Badge variant="destructive">Late</Badge>}
                            {s.hasBlocker && (
                              <Badge variant={s.blockerResolved ? "secondary" : "destructive"}>
                                {s.blockerResolved
                                  ? "Resolved"
                                  : s.blockerAcknowledged
                                    ? "Acknowledged"
                                    : "Blocker"}
                              </Badge>
                            )}
                          </div>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-sm">
                          <Field label="Completed" value={s.completedYesterday} />
                          <Field label="Today" value={s.workingToday} />
                          <Field label="Blockers" value={s.blockers || "—"} />
                        </div>
                        {s.notes && s.notes.length > 0 && (
                          <div className="mt-4 pt-3 border-t">
                            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-2">
                              PM Notes ({s.notes.length})
                            </p>
                            <div className="space-y-2">
                              {s.notes.map((note) => (
                                <div
                                  key={note.id}
                                  className="rounded p-2 bg-slate-50 dark:bg-slate-900/30 border border-slate-200 dark:border-slate-700"
                                >
                                  <div className="flex items-start justify-between gap-2 mb-1">
                                    <p className="text-xs font-medium text-muted-foreground">
                                      {note.authorName || "Unknown PM"}
                                    </p>
                                    <p className="text-xs text-muted-foreground">
                                      {format(parseISO(note.createdAt), "MMM d, h:mm a")}
                                    </p>
                                  </div>
                                  <p className="text-sm whitespace-pre-wrap">{note.content}</p>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                        <div className="mt-3 flex flex-wrap gap-2 justify-end">
                          {s.hasBlocker && !s.blockerAcknowledged && (
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={async () => {
                                await apiClient.acknowledgeStandupBlocker(s.id);
                                await loadTeamData();
                                toast.success("Blocker acknowledged");
                              }}
                            >
                              <CheckCircle2 className="h-4 w-4 mr-1" /> Acknowledge
                            </Button>
                          )}
                          <Button size="sm" variant="ghost" onClick={() => setNoteTarget(s.id)}>
                            <MessageSquarePlus className="h-4 w-4 mr-1" /> Add note
                          </Button>
                        </div>
                      </div>
                    );
                  })}
                {statusFilter !== "submitted" && g.missing.length > 0 && (
                  <div className="rounded-md border border-dashed p-3 text-sm text-muted-foreground">
                    Missing: {g.missing.map((m) => m.fullName).join(", ")}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>

      <PMNoteDialog
        open={!!noteTarget}
        onOpenChange={(o) => !o && setNoteTarget(null)}
        onSubmit={async (content) => {
          if (noteTarget) {
            try {
              const newNote = await apiClient.addPmNote(noteTarget, content) as import("@/lib/schema").PMNote;
              // Optimistically update local standup state so the note appears immediately
              setStandups((prev) =>
                prev.map((s) =>
                  s.id === noteTarget
                    ? { ...s, notes: [...(s.notes ?? []), newNote] }
                    : s,
                ),
              );
              toast.success("Note added");
              setNoteTarget(null);
            } catch (err) {
              const msg = err instanceof Error ? err.message : "Failed to add note";
              toast.error(msg);
            }
          }
        }}
      />
      <ExportDialog open={exportOpen} onOpenChange={setExportOpen} projects={myProjects} />
    </div>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{label}</p>
      <p className="mt-1 whitespace-pre-wrap">{value}</p>
    </div>
  );
}

function PMNoteDialog({
  open,
  onOpenChange,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  onSubmit: (content: string) => void;
}) {
  const [content, setContent] = useState("");
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Add Private PM Note</DialogTitle>
        </DialogHeader>
        <div className="space-y-2 py-2">
          <Label>Note</Label>
          <Textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Visible only to PMs"
            rows={4}
          />
        </div>
        <DialogFooter>
          <Button variant="ghost" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            onClick={() => {
              if (content.trim()) {
                onSubmit(content);
                setContent("");
              }
            }}
          >
            Save note
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function ExportDialog({
  open,
  onOpenChange,
  projects,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  projects: { id: string; name: string }[];
}) {
  const [format, setFormat] = useState<"csv" | "pdf">("csv");
  const [start, setStart] = useState(format_dt(subDays(new Date(), 7)));
  const [end, setEnd] = useState(format_dt(new Date()));
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Export Team Standups</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-2">
          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-2">
              <Label>Start date</Label>
              <Input type="date" value={start} onChange={(e) => setStart(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>End date</Label>
              <Input type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
            </div>
          </div>
          <div className="space-y-2">
            <Label>Projects</Label>
            <p className="text-xs text-muted-foreground">
              {projects.map((p) => p.name).join(", ") || "All"}
            </p>
          </div>
          <div className="space-y-2">
            <Label>Format</Label>
            <div className="flex gap-2">
              {(["csv", "pdf"] as const).map((f) => (
                <Button
                  key={f}
                  size="sm"
                  variant={format === f ? "default" : "outline"}
                  onClick={() => setFormat(f)}
                >
                  {f.toUpperCase()}
                </Button>
              ))}
            </div>
          </div>
        </div>
        <DialogFooter>
          <Button variant="ghost" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            onClick={() => {
              toast.success(`Export started — ${format.toUpperCase()} will download shortly`);
              onOpenChange(false);
            }}
          >
            Export
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function format_dt(d: Date) {
  return format(d, "yyyy-MM-dd");
}
