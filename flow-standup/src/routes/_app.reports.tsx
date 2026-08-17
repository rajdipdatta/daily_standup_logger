import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { useCurrentUser } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { format, parseISO, subDays, eachDayOfInterval, startOfWeek, addDays, isSameDay, differenceInCalendarDays } from "date-fns";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Project } from "@/lib/schema";
import { toast } from "sonner";

export const Route = createFileRoute("/_app/reports")({
  head: () => ({ meta: [{ title: "Reports — Standup Logger" }] }),
  component: ReportsPage,
});

function ReportsPage() {
  const user = useCurrentUser();
  const [projects, setProjects] = useState<Project[]>([]);
  const [dailyData, setDailyData] = useState<{ date: string; Submitted: number; Expected: number }[]>([]);
  const [blockerData, setBlockerData] = useState<{ name: string; Blockers: number }[]>([]);
  const [weekly, setWeekly] = useState<{ week: string; project: string; submitted: number; missing: number; blockers: number }[]>([]);
  const [loading, setLoading] = useState(true);
  const [complianceRate, setComplianceRate] = useState(0);
  const [totalExpected, setTotalExpected] = useState(0);
  const [totalSubmitted, setTotalSubmitted] = useState(0);

  const [projectFilter, setProjectFilter] = useState("all");
  const [days, setDays] = useState(14);
  const start = subDays(new Date(), days - 1);
  const end = new Date();

  if (!user) return null;
  const myProjects = projects.filter((p) => !p.isArchived && p.pmUserId === user.id);
  const activeProjects =
    projectFilter === "all" ? myProjects : myProjects.filter((p) => p.id === projectFilter);

  useEffect(() => {
    const loadProjects = async () => {
      try {
        const [active, archived] = await Promise.all([
          apiClient.listProjects({ page: 1, limit: 100, isArchived: false }),
          apiClient.listProjects({ page: 1, limit: 100, isArchived: true }),
        ]);
        setProjects([...(active.data as Project[]), ...(archived.data as Project[])]);
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to load projects";
        toast.error(message);
      }
    };

    void loadProjects();
  }, []);

  useEffect(() => {
    const loadReports = async () => {
      try {
        setLoading(true);
        const startDate = format(start, "yyyy-MM-dd");
        const endDate = format(end, "yyyy-MM-dd");
        const selectedProjectId = projectFilter === "all" ? undefined : projectFilter;

        const [compliance, blockers, weeklySummary] = await Promise.all([
          apiClient.getComplianceReport({ startDate, endDate, projectId: selectedProjectId }) as Promise<{ complianceRate: number; dailyData: { date: string; submittedCount: number; expectedCount: number }[] }>,
          apiClient.getBlockerFrequencyReport({ startDate, endDate, projectId: selectedProjectId }) as Promise<{ items: { developerName: string; blockerCount: number }[] }>,
          apiClient.getWeeklySummaryReport({ startDate, endDate, projectId: selectedProjectId }) as Promise<{ items: { weekStartDate: string; projectName: string; submittedCount: number; missingCount: number; blockerCount: number }[] }>,
        ]);

        const daily = compliance.dailyData.map((d) => ({
          date: format(parseISO(`${d.date}T00:00:00`), "MMM d"),
          Submitted: d.submittedCount,
          Expected: d.expectedCount,
        }));
        setDailyData(daily);
        setComplianceRate(Math.round(compliance.complianceRate));
        setTotalSubmitted(daily.reduce((a, d) => a + d.Submitted, 0));
        setTotalExpected(daily.reduce((a, d) => a + d.Expected, 0));

        setBlockerData(
          blockers.items.map((i) => ({
            name: i.developerName,
            Blockers: i.blockerCount,
          })),
        );

        setWeekly(
          weeklySummary.items.map((i) => ({
            week: format(parseISO(`${i.weekStartDate}T00:00:00`), "MMM d"),
            project: i.projectName,
            submitted: i.submittedCount,
            missing: i.missingCount,
            blockers: i.blockerCount,
          })),
        );
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to load report data";
        toast.error(message);
      } finally {
        setLoading(false);
      }
    };

    void loadReports();
  }, [projectFilter, days]);

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <PageHeader title="Reports" description="Compliance, blockers, and weekly summaries" />

      <div className="flex flex-col md:flex-row gap-3 mb-6">
        <Select value={projectFilter} onValueChange={setProjectFilter}>
          <SelectTrigger className="w-full md:w-56">
            <SelectValue />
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
        <Select value={String(days)} onValueChange={(v) => setDays(Number(v))}>
          <SelectTrigger className="w-full md:w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="7">Last 7 days</SelectItem>
            <SelectItem value="14">Last 14 days</SelectItem>
            <SelectItem value="30">Last 30 days</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {loading && <p className="mb-4 text-sm text-muted-foreground">Loading report data...</p>}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Compliance rate</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold">{complianceRate}%</p>
            <p className="text-xs text-muted-foreground mt-1">
              {totalSubmitted} of {totalExpected} expected
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Blockers flagged</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold">{blockerData.reduce((a, b) => a + b.Blockers, 0)}</p>
            <p className="text-xs text-muted-foreground mt-1">Across all selected projects</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Period</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-base font-medium">
              {format(start, "MMM d")} – {format(end, "MMM d")}
            </p>
            <p className="text-xs text-muted-foreground mt-1">{differenceInCalendarDays(end, start) + 1} days</p>
          </CardContent>
        </Card>
      </div>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Daily compliance</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={dailyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="date" stroke="var(--muted-foreground)" fontSize={12} />
              <YAxis stroke="var(--muted-foreground)" fontSize={12} />
              <Tooltip />
              <Bar dataKey="Submitted" fill="var(--primary)" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Expected" fill="var(--muted)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Blocker frequency by developer</CardTitle>
        </CardHeader>
        <CardContent>
          {blockerData.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-8">No blockers logged in this period.</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={blockerData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="name" stroke="var(--muted-foreground)" fontSize={12} />
                <YAxis stroke="var(--muted-foreground)" fontSize={12} />
                <Tooltip />
                <Bar dataKey="Blockers" fill="var(--destructive)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Weekly project summary</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Week</TableHead>
                <TableHead>Project</TableHead>
                <TableHead className="text-right">Submitted</TableHead>
                <TableHead className="text-right">Missing</TableHead>
                <TableHead className="text-right">Blockers</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {weekly.map((r, i) => (
                <TableRow key={i}>
                  <TableCell className="font-medium">{r.week}</TableCell>
                  <TableCell>{r.project}</TableCell>
                  <TableCell className="text-right">{r.submitted}</TableCell>
                  <TableCell className="text-right">{r.missing}</TableCell>
                  <TableCell className="text-right">{r.blockers}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
