import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { apiClient } from "@/lib/api-client";
import { PageHeader, EmptyState } from "@/components/layout/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { MoreHorizontal, Plus, Search } from "lucide-react";
import type { Project } from "@/lib/schema";
import { toast } from "sonner";

export const Route = createFileRoute("/_app/admin/projects")({
  head: () => ({ meta: [{ title: "Projects — Admin — Standup Logger" }] }),
  component: ProjectsPage,
});

function ProjectsPage() {
  const [users, setUsers] = useState<{ id: string; fullName: string; roles: string[]; isActive: boolean }[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("active");
  const [editTarget, setEditTarget] = useState<Project | null>(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [confirm, setConfirm] = useState<{ type: "archive" | "delete"; project: Project } | null>(null);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const archived = statusFilter === "archived";
      const includeArchived = statusFilter === "all";
      const fetchAllProjects = async (isArchived: boolean): Promise<Project[]> => {
        const limit = 100;
        let page = 1;
        let all: Project[] = [];

        while (true) {
          const result = await apiClient.listProjects({ page, limit, isArchived });
          const chunk = (result.data as Project[]) ?? [];
          all = all.concat(chunk);
          if (chunk.length < limit) break;
          page += 1;
        }

        return all;
      };

      const [activeRes, archivedRes] = includeArchived
        ? await Promise.all([fetchAllProjects(false), fetchAllProjects(true)])
        : archived
          ? [null, await fetchAllProjects(true)]
          : [await fetchAllProjects(false), null];

      const merged = [
        ...(activeRes ?? []),
        ...(archivedRes ?? []),
      ];

      setProjects(merged);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load projects";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  const loadUsers = async () => {
    try {
      let page = 1;
      const limit = 100;
      const all: { id: string; fullName: string; roles: string[]; isActive: boolean }[] = [];

      while (true) {
        const result = await apiClient.listUsers({ page, limit });
        const chunk = (result.data as { id: string; fullName: string; roles: string[]; isActive: boolean }[]) ?? [];
        all.push(...chunk);
        if (chunk.length < limit) break;
        page += 1;
      }

      setUsers(all);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load users";
      toast.error(message);
    }
  };

  useEffect(() => {
    void loadProjects();
  }, [statusFilter]);

  useEffect(() => {
    void loadUsers();
  }, []);

  const filtered = useMemo(() => {
    return projects.filter((p) => {
      if (search && !p.name.toLowerCase().includes(search.toLowerCase())) return false;
      if (statusFilter === "active" && p.isArchived) return false;
      if (statusFilter === "archived" && !p.isArchived) return false;
      return true;
    });
  }, [projects, search, statusFilter]);

  const pmUsers = users.filter((u) => u.roles.includes("pm") && u.isActive);
  const developers = users.filter((u) => u.roles.includes("developer") && u.isActive);

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <PageHeader
        title="Projects"
        description="Create projects, assign PMs and team members"
        actions={
          <Button onClick={() => setCreateOpen(true)}>
            <Plus className="h-4 w-4 mr-2" /> New Project
          </Button>
        }
      />

      <Card className="mb-4">
        <CardContent className="pt-6 flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              className="pl-9"
              placeholder="Search projects"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="md:w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All</SelectItem>
              <SelectItem value="active">Active</SelectItem>
              <SelectItem value="archived">Archived</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-6 text-sm text-muted-foreground">Loading projects...</div>
          ) : null}
          {filtered.length === 0 ? (
            <div className="p-6">
              <EmptyState title="No projects" description="Create your first project to get started." />
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Project</TableHead>
                  <TableHead>PM</TableHead>
                  <TableHead>Members</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="w-12" />
                </TableRow>
              </TableHeader>
              <TableBody>
                {filtered.map((p) => {
                  const pm = users.find((u) => u.id === p.pmUserId);
                  return (
                    <TableRow key={p.id}>
                      <TableCell className="font-medium">{p.name}</TableCell>
                      <TableCell className="text-muted-foreground">{pm?.fullName ?? "—"}</TableCell>
                      <TableCell>{p.members.length}</TableCell>
                      <TableCell>
                        <Badge variant={p.isArchived ? "outline" : "default"}>
                          {p.isArchived ? "Archived" : "Active"}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <DropdownMenu>
                          <DropdownMenuTrigger asChild>
                            <Button variant="ghost" size="icon">
                              <MoreHorizontal className="h-4 w-4" />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end">
                            <DropdownMenuItem onClick={() => setEditTarget(p)} disabled={p.isArchived}>
                              Edit
                            </DropdownMenuItem>
                            {!p.isArchived && (
                              <DropdownMenuItem onClick={() => setConfirm({ type: "archive", project: p })}>
                                Archive
                              </DropdownMenuItem>
                            )}
                            <DropdownMenuItem
                              className="text-destructive"
                              onClick={() => setConfirm({ type: "delete", project: p })}
                            >
                              Delete
                            </DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <ProjectFormDialog
        open={createOpen}
        onOpenChange={setCreateOpen}
        mode="create"
        pmUsers={pmUsers}
        developers={developers}
        onSubmit={async (data) => {
          await apiClient.createProject({
            name: data.name,
            description: data.description,
            pmUserId: data.pmUserId,
            memberIds: data.members,
          });
          await loadProjects();
          toast.success("Project created");
          setCreateOpen(false);
        }}
      />
      <ProjectFormDialog
        key={editTarget?.id}
        open={!!editTarget}
        onOpenChange={(o) => !o && setEditTarget(null)}
        mode="edit"
        initial={editTarget ?? undefined}
        pmUsers={pmUsers}
        developers={developers}
        onSubmit={async (data) => {
          if (editTarget) {
            await apiClient.updateProject(editTarget.id, {
              name: data.name,
              description: data.description,
              pmUserId: data.pmUserId,
              memberIds: data.members,
            });
            await loadProjects();
            toast.success("Project updated");
            setEditTarget(null);
          }
        }}
      />

      <AlertDialog open={!!confirm} onOpenChange={(o) => !o && setConfirm(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {confirm?.type === "delete" ? "Delete project?" : "Archive project?"}
            </AlertDialogTitle>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={async () => {
                if (!confirm) return;
                if (confirm.type === "delete") {
                  await apiClient.deleteProject(confirm.project.id);
                  toast.success("Project deleted");
                } else {
                  await apiClient.archiveProject(confirm.project.id);
                  toast.success("Project archived");
                }
                await loadProjects();
                setConfirm(null);
              }}
            >
              Confirm
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}

function ProjectFormDialog({
  open,
  onOpenChange,
  mode,
  initial,
  pmUsers,
  developers,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  mode: "create" | "edit";
  initial?: Project;
  pmUsers: { id: string; fullName: string }[];
  developers: { id: string; fullName: string }[];
  onSubmit: (data: { name: string; description: string; pmUserId: string; members: string[] }) => Promise<void>;
}) {
  const [name, setName] = useState(initial?.name ?? "");
  const [description, setDescription] = useState(initial?.description ?? "");
  const [pmUserId, setPmUserId] = useState(initial?.pmUserId ?? pmUsers[0]?.id ?? "");
  const [members, setMembers] = useState<string[]>(initial?.members ?? []);
  const [memberSearch, setMemberSearch] = useState("");

  const filteredDevs = developers.filter((d) =>
    d.fullName.toLowerCase().includes(memberSearch.toLowerCase()),
  );

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-lg">
        <DialogHeader>
          <DialogTitle>{mode === "create" ? "New Project" : "Edit Project"}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-2">
          <div className="space-y-2">
            <Label>Name</Label>
            <Input value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="space-y-2">
            <Label>Description</Label>
            <Textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={3} />
          </div>
          <div className="space-y-2">
            <Label>Project Manager</Label>
            <Select value={pmUserId} onValueChange={setPmUserId}>
              <SelectTrigger>
                <SelectValue placeholder="Select a PM" />
              </SelectTrigger>
              <SelectContent>
                {pmUsers.map((u) => (
                  <SelectItem key={u.id} value={u.id}>
                    {u.fullName}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <Label>Members</Label>
            <Input
              placeholder="Search developers"
              value={memberSearch}
              onChange={(e) => setMemberSearch(e.target.value)}
            />
            <div className="max-h-48 overflow-auto rounded-md border p-2 space-y-1">
              {filteredDevs.map((d) => (
                <label key={d.id} className="flex items-center gap-2 text-sm">
                  <Checkbox
                    checked={members.includes(d.id)}
                    onCheckedChange={(c) =>
                      setMembers((prev) =>
                        c ? [...prev, d.id] : prev.filter((id) => id !== d.id),
                      )
                    }
                  />
                  {d.fullName}
                </label>
              ))}
            </div>
          </div>
        </div>
        <DialogFooter>
          <Button variant="ghost" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            onClick={async () => {
              if (name.length < 3) return toast.error("Project name required");
              if (!pmUserId) return toast.error("Assign a Project Manager");
              await onSubmit({ name, description, pmUserId, members });
            }}
          >
            Save
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
