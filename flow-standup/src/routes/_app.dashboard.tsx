import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { useCurrentUser } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import type { Project, Standup } from "@/lib/schema";
import { PageHeader, EmptyState } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { StandupFormModal } from "@/components/standup/standup-form-modal";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { format, isSameDay, parseISO, differenceInCalendarDays } from "date-fns";
import { Flame, Plus, Pencil, CheckCircle2, AlertTriangle, FileText } from "lucide-react";
import { toast } from "sonner";

export const Route = createFileRoute("/_app/dashboard")({
  head: () => ({ meta: [{ title: "My Dashboard — Standup Logger" }] }),
  component: DashboardPage,
});

function DashboardPage() {
  const user = useCurrentUser();
  const [standups, setStandups] = useState<Standup[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<string | null>(null);
  const [projectFilter, setProjectFilter] = useState<string>("all");

  if (!user) return null;

  const loadDashboardData = async () => {
    try {
      setLoading(true);

      const [activeProjects, archivedProjects] = await Promise.all([
        apiClient.listProjects({ page: 1, limit: 100, isArchived: false }),
        apiClient.listProjects({ page: 1, limit: 100, isArchived: true }),
      ]);
      setProjects([...(activeProjects.data as Project[]), ...(archivedProjects.data as Project[])]);

      let page = 1;
      const limit = 100;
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
      const message = err instanceof Error ? err.message : "Failed to load dashboard data";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadDashboardData();
  }, []);

  const mine = standups.filter((s) => s.userId === user.id);
  const today = new Date();
  const todays = mine.find((s) => isSameDay(parseISO(s.submittedAt), today));
  const todaysStandups = mine.filter((s) => isSameDay(parseISO(s.submittedAt), today));
  const assignedProjects = projects.filter((p) => !p.isArchived && p.members.includes(user.id));
  const submittedTodayProjectIds = new Set(todaysStandups.map((s) => s.projectId));
  const missingTodayProjects = assignedProjects.filter((p) => !submittedTodayProjectIds.has(p.id));

  const streak = useMemo(() => {
    let count = 0;
    const sorted = [...mine].sort((a, b) => +parseISO(b.submittedAt) - +parseISO(a.submittedAt));
    const dayKey = (d: Date) => format(d, "yyyy-MM-dd");
    const submittedDays = new Set(sorted.map((s) => dayKey(parseISO(s.submittedAt))));
    const cursor = new Date();
    while (submittedDays.has(dayKey(cursor))) {
      count++;
      cursor.setDate(cursor.getDate() - 1);
    }
    return count;
  }, [mine]);

  const filtered = mine
    .filter((s) => (projectFilter === "all" ? true : s.projectId === projectFilter))
    .sort((a, b) => +parseISO(b.submittedAt) - +parseISO(a.submittedAt));

  const editing = editTarget ? mine.find((s) => s.id === editTarget) : null;
  const canEditStandup = (s: Standup) => parseISO(s.editWindowExpiresAt) > new Date();

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <PageHeader
        title={`Good ${greeting()}, ${user.fullName.split(" ")[0]}`}
        description={format(today, "EEEE, MMMM d, yyyy")}
      />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">Today&apos;s Standup</CardTitle>
          </CardHeader>
          <CardContent>
            {todays ? (
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 rounded-full bg-primary/10 grid place-items-center">
                    <CheckCircle2 className="h-5 w-5 text-primary" />
                  </div>
                  <div>
                    <p className="font-medium">Submitted</p>
                    <p className="text-sm text-muted-foreground">
                      at {format(parseISO(todays.submittedAt), "h:mm a")}
                    </p>
                  </div>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  {todays.isLate && <Badge variant="destructive">Late</Badge>}
                  {missingTodayProjects.length > 0 && (
                    <Button
                      onClick={() => {
                        setEditTarget(null);
                        setModalOpen(true);
                      }}
                    >
                      <Plus className="h-4 w-4 mr-2" /> Log Standup
                    </Button>
                  )}
                </div>
              </div>
            ) : (
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 rounded-full bg-amber-500/10 grid place-items-center">
                    <AlertTriangle className="h-5 w-5 text-amber-600" />
                  </div>
                  <div>
                    <p className="font-medium">Not submitted yet</p>
                    <p className="text-sm text-muted-foreground">
                      Reminder went out at 9:30 AM. Take 2 minutes to log it.
                    </p>
                  </div>
                </div>
                <Button
                  onClick={() => {
                    setEditTarget(null);
                    setModalOpen(true);
                  }}
                >
                  <Plus className="h-4 w-4 mr-2" /> Log Standup
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Streak</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-3">
              <Flame className="h-10 w-10 text-orange-500" />
              <div>
                <p className="text-3xl font-bold">{streak}</p>
                <p className="text-sm text-muted-foreground">
                  consecutive day{streak === 1 ? "" : "s"}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {loading && <p className="mb-4 text-sm text-muted-foreground">Loading dashboard data...</p>}

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
        <h2 className="text-lg font-semibold">History</h2>
        <Select value={projectFilter} onValueChange={setProjectFilter}>
          <SelectTrigger className="w-full sm:w-56">
            <SelectValue placeholder="All projects" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All projects</SelectItem>
            {assignedProjects.map((p) => (
              <SelectItem key={p.id} value={p.id}>
                {p.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {filtered.length === 0 ? (
        <EmptyState
          icon={<FileText className="h-8 w-8 mx-auto" />}
          title="No standups yet"
          description="Log your first one today!"
        />
      ) : (
        <div className="space-y-3">
          {filtered.map((s) => {
            const project = projects.find((p) => p.id === s.projectId);
            return (
              <Card key={s.id}>
                <CardContent className="pt-6">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{project?.name ?? "Unknown"}</Badge>
                      {s.isLate && <Badge variant="destructive">Late</Badge>}
                      <span className="text-sm text-muted-foreground">
                        {format(parseISO(s.submittedAt), "MMM d, yyyy · h:mm a")}
                      </span>
                    </div>
                    {s.hasBlocker && (
                      <Badge variant={s.blockerResolved ? "secondary" : "destructive"}>
                        {s.blockerResolved ? "Blocker resolved" : s.blockerAcknowledged ? "Blocker acknowledged" : "Blocker"}
                      </Badge>
                    )}
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                    <Field label="Completed yesterday" value={s.completedYesterday} />
                    <Field label="Working on today" value={s.workingToday} />
                    <Field label="Blockers" value={s.blockers || "—"} />
                  </div>
                  {s.notes && s.notes.length > 0 && (
                    <div className="mt-4 pt-4 border-t">
                      <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-3">
                        PM Feedback ({s.notes.length})
                      </p>
                      <div className="space-y-2">
                        {s.notes.map((note) => (
                          <div
                            key={note.id}
                            className="rounded p-3 bg-blue-50 dark:bg-blue-950/20 border border-blue-200 dark:border-blue-800"
                          >
                            <div className="flex items-start justify-between gap-2 mb-1">
                              <p className="text-xs font-medium text-blue-900 dark:text-blue-100">
                                {note.authorName || "PM"}
                              </p>
                              <p className="text-xs text-muted-foreground">
                                {format(parseISO(note.createdAt), "MMM d, h:mm a")}
                              </p>
                            </div>
                            <p className="text-sm whitespace-pre-wrap text-blue-900 dark:text-blue-50">
                              {note.content}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {s.hasBlocker && !s.blockerResolved && (
                    <div className="mt-4 flex justify-end gap-2">
                      {canEditStandup(s) ? (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setEditTarget(s.id);
                            setModalOpen(true);
                          }}
                        >
                          <Pencil className="h-4 w-4 mr-2" /> Edit Standup
                        </Button>
                      ) : (
                        <Badge variant="secondary">Edit window closed</Badge>
                      )}
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={async () => {
                          await apiClient.resolveStandupBlocker(s.id);
                          await loadDashboardData();
                          toast.success("Blocker marked as resolved");
                        }}
                      >
                        Mark resolved
                      </Button>
                    </div>
                  )}
                  {!s.hasBlocker && (
                    <div className="mt-4 flex justify-end gap-2">
                      {canEditStandup(s) ? (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setEditTarget(s.id);
                            setModalOpen(true);
                          }}
                        >
                          <Pencil className="h-4 w-4 mr-2" /> Edit Standup
                        </Button>
                      ) : (
                        <Badge variant="secondary">Edit window closed</Badge>
                      )}
                    </div>
                  )}
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}

      <StandupFormModal
        open={modalOpen}
        onOpenChange={setModalOpen}
        existing={editing ?? null}
        assignedProjects={assignedProjects}
        preselectedProjectId={missingTodayProjects[0]?.id}
        disabledProjectIds={Array.from(submittedTodayProjectIds)}
        userId={user.id}
        onSubmitted={() => void loadDashboardData()}
      />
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

function greeting() {
  const h = new Date().getHours();
  if (h < 12) return "morning";
  if (h < 18) return "afternoon";
  return "evening";
}
