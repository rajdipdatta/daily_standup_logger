import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { apiClient } from "@/lib/api-client";
import { PageHeader, EmptyState } from "@/components/layout/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { format, parseISO } from "date-fns";

export const Route = createFileRoute("/_app/admin/audit-log")({
  head: () => ({ meta: [{ title: "Audit Log — Admin — Standup Logger" }] }),
  component: AuditPage,
});

function AuditPage() {
  const parseMetadata = (summary?: string): Record<string, unknown> | undefined => {
    if (!summary) return undefined;
    try {
      return JSON.parse(summary) as Record<string, unknown>;
    } catch {
      return { raw: summary };
    }
  };

  const [logs, setLogs] = useState<
    { id: string; actorUserId: string; action: string; entityType: string; entityId: string; metadata?: Record<string, unknown>; occurredAt: string }[]
  >([]);
  const [users, setUsers] = useState<{ id: string; fullName: string; roles: string[] }[]>([]);
  const [actor, setActor] = useState("all");
  const [entity, setEntity] = useState("all");
  const [search, setSearch] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [logsResult, usersResult] = await Promise.all([
          apiClient.listAuditLogs({ page: 1, limit: 100 }),
          apiClient.listUsers({ page: 1, limit: 100 }),
        ]);

        setLogs(
          ((logsResult.items ?? []) as {
            id: string;
            actorUserId: string;
            action: string;
            entityType: string;
            entityId: string;
            metadata?: Record<string, unknown>;
            metadataSummary?: string;
            createdAt?: string;
            occurredAt?: string;
          }[]).map((l) => ({
            id: l.id,
            actorUserId: l.actorUserId,
            action: l.action,
            entityType: l.entityType,
            entityId: l.entityId,
            metadata: l.metadata ?? parseMetadata(l.metadataSummary),
            occurredAt: l.occurredAt ?? l.createdAt ?? new Date().toISOString(),
          })),
        );

        setUsers((usersResult.data as { id: string; fullName: string; roles: string[] }[]) ?? []);
      } catch {
        setLogs([]);
        setUsers([]);
      }
    };

    void load();
  }, []);

  const filtered = useMemo(() => {
    return logs.filter((l) => {
      if (actor !== "all" && l.actorUserId !== actor) return false;
      if (entity !== "all" && l.entityType !== entity) return false;
      if (search && !l.action.toLowerCase().includes(search.toLowerCase())) return false;
      return true;
    });
  }, [logs, actor, entity, search]);

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <PageHeader title="Audit Log" description="Immutable record of admin actions" />

      <Card className="mb-4">
        <CardContent className="pt-6 flex flex-col md:flex-row gap-3">
          <Input
            placeholder="Search action"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="flex-1"
          />
          <Select value={actor} onValueChange={setActor}>
            <SelectTrigger className="md:w-48">
              <SelectValue placeholder="Actor" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All actors</SelectItem>
              {users
                .filter((u) => u.roles.includes("admin"))
                .map((u) => (
                  <SelectItem key={u.id} value={u.id}>
                    {u.fullName}
                  </SelectItem>
                ))}
            </SelectContent>
          </Select>
          <Select value={entity} onValueChange={setEntity}>
            <SelectTrigger className="md:w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All entities</SelectItem>
              <SelectItem value="user">user</SelectItem>
              <SelectItem value="project">project</SelectItem>
              <SelectItem value="settings">settings</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-0">
          {filtered.length === 0 ? (
            <div className="p-6">
              <EmptyState title="No audit events" description="No events match the selected filters." />
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  <TableHead>Actor</TableHead>
                  <TableHead>Action</TableHead>
                  <TableHead>Entity</TableHead>
                  <TableHead>Metadata</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filtered.map((l) => {
                  const actorUser = users.find((u) => u.id === l.actorUserId);
                  return (
                    <TableRow key={l.id}>
                      <TableCell className="text-sm text-muted-foreground whitespace-nowrap">
                        {format(parseISO(l.occurredAt), "MMM d, h:mm a")}
                      </TableCell>
                      <TableCell className="font-medium">{actorUser?.fullName ?? "—"}</TableCell>
                      <TableCell>
                        <Badge variant="outline">{l.action}</Badge>
                      </TableCell>
                      <TableCell className="text-sm">
                        {l.entityType} <span className="text-muted-foreground">#{(l.entityId ?? "-").slice(0, 8)}</span>
                      </TableCell>
                      <TableCell className="text-xs text-muted-foreground max-w-md truncate">
                        {l.metadata ? JSON.stringify(l.metadata) : "—"}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
