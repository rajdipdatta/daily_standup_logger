import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { apiClient } from "@/lib/api-client";
import { PageHeader, EmptyState } from "@/components/layout/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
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
  AlertDialogDescription,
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
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { format, parseISO } from "date-fns";
import { MoreHorizontal, Plus, Search } from "lucide-react";
import type { Role, User } from "@/lib/schema";
import { toast } from "sonner";

export const Route = createFileRoute("/_app/admin/users")({
  head: () => ({ meta: [{ title: "Users — Admin — Standup Logger" }] }),
  component: UsersPage,
});

const ROLES: Role[] = ["developer", "pm", "admin"];

function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [editTarget, setEditTarget] = useState<User | null>(null);
  const [addOpen, setAddOpen] = useState(false);
  const [confirm, setConfirm] = useState<{ type: "deactivate" | "delete"; user: User } | null>(null);

  const loadUsers = async () => {
    try {
      setLoading(true);
      const limit = 100;
      let page = 1;
      let allUsers: User[] = [];

      while (true) {
        const result = await apiClient.listUsers({ page, limit });
        allUsers = allUsers.concat(result.data);
        if (result.data.length < limit) break;
        page += 1;
      }

      setUsers(allUsers);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load users";
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadUsers();
  }, []);

  const filtered = useMemo(() => {
    return users.filter((u) => {
      if (search && !`${u.fullName} ${u.email}`.toLowerCase().includes(search.toLowerCase())) return false;
      if (roleFilter !== "all" && !u.roles.includes(roleFilter as Role)) return false;
      if (statusFilter === "active" && !u.isActive) return false;
      if (statusFilter === "inactive" && u.isActive) return false;
      return true;
    });
  }, [users, search, roleFilter, statusFilter]);

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <PageHeader
        title="User Management"
        description="Create accounts, assign roles, manage status"
        actions={
          <Button onClick={() => setAddOpen(true)}>
            <Plus className="h-4 w-4 mr-2" /> Add User
          </Button>
        }
      />

      <Card className="mb-4">
        <CardContent className="pt-6 flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              className="pl-9"
              placeholder="Search by name or email"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <Select value={roleFilter} onValueChange={setRoleFilter}>
            <SelectTrigger className="md:w-40">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All roles</SelectItem>
              {ROLES.map((r) => (
                <SelectItem key={r} value={r}>
                  {r}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="md:w-36">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All status</SelectItem>
              <SelectItem value="active">Active</SelectItem>
              <SelectItem value="inactive">Inactive</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-6 text-sm text-muted-foreground">Loading users...</div>
          ) : null}
          {filtered.length === 0 ? (
            <div className="p-6">
              <EmptyState title="No users found" description="Try adjusting your filters." />
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Email</TableHead>
                  <TableHead>Roles</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Last login</TableHead>
                  <TableHead className="w-12" />
                </TableRow>
              </TableHeader>
              <TableBody>
                {filtered.map((u) => (
                  <TableRow key={u.id}>
                    <TableCell className="font-medium">{u.fullName}</TableCell>
                    <TableCell className="text-muted-foreground">{u.email}</TableCell>
                    <TableCell>
                      <div className="flex gap-1 flex-wrap">
                        {u.roles.map((r) => (
                          <Badge key={r} variant="secondary" className="text-[10px]">
                            {r}
                          </Badge>
                        ))}
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant={u.isActive ? "default" : "outline"}>
                        {u.isActive ? "Active" : "Inactive"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {u.lastLoginAt ? format(parseISO(u.lastLoginAt), "MMM d, yyyy") : "—"}
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon">
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem onClick={() => setEditTarget(u)}>Edit</DropdownMenuItem>
                          {u.isActive && (
                            <DropdownMenuItem onClick={() => setConfirm({ type: "deactivate", user: u })}>
                              Deactivate
                            </DropdownMenuItem>
                          )}
                          <DropdownMenuItem
                            className="text-destructive"
                            onClick={() => setConfirm({ type: "delete", user: u })}
                          >
                            Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <UserFormDialog
        open={addOpen}
        onOpenChange={setAddOpen}
        mode="create"
        onSubmit={async (data) => {
          await apiClient.createUser({
            fullName: data.fullName,
            email: data.email,
            roles: data.roles,
            password: data.password || "Password1",
          });
          await loadUsers();
          toast.success("User created");
          setAddOpen(false);
        }}
      />
      <UserFormDialog
        key={editTarget?.id}
        open={!!editTarget}
        onOpenChange={(o) => !o && setEditTarget(null)}
        mode="edit"
        initial={editTarget ?? undefined}
        onSubmit={async (data) => {
          if (editTarget) {
            const updated = await apiClient.updateUser(editTarget.id, data);
            setUsers((prev) => prev.map((u) => (u.id === editTarget.id ? updated : u)));
            toast.success(`User updated — new email: ${updated.email}`);
            setEditTarget(null);
          }
        }}
      />

      <AlertDialog open={!!confirm} onOpenChange={(o) => !o && setConfirm(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {confirm?.type === "delete" ? "Delete user?" : "Deactivate user?"}
            </AlertDialogTitle>
            <AlertDialogDescription>
              {confirm?.type === "delete"
                ? `This will permanently remove ${confirm.user.fullName}.`
                : `${confirm?.user.fullName} will no longer be able to sign in.`}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={async () => {
                if (!confirm) return;
                if (confirm.type === "delete") {
                  await apiClient.deleteUser(confirm.user.id);
                  toast.success("User deleted");
                } else {
                  await apiClient.deactivateUser(confirm.user.id);
                  toast.success("User deactivated");
                }
                await loadUsers();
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

function UserFormDialog({
  open,
  onOpenChange,
  mode,
  initial,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  mode: "create" | "edit";
  initial?: User;
  onSubmit: (data: { fullName: string; email: string; roles: Role[]; isActive: boolean; password?: string }) => Promise<void>;
}) {
  const [fullName, setFullName] = useState(initial?.fullName ?? "");
  const [email, setEmail] = useState(initial?.email ?? "");
  const [password, setPassword] = useState("");
  const [roles, setRoles] = useState<Role[]>(initial?.roles ?? ["developer"]);
  const [isActive, setIsActive] = useState(initial?.isActive ?? true);
  const [saving, setSaving] = useState(false);
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    if (!open) return;

    if (mode === "edit" && initial) {
      setFullName(initial.fullName);
      setEmail(initial.email);
      setRoles(initial.roles);
      setIsActive(initial.isActive);
      setPassword("");
      setApiError("");
      return;
    }

    setFullName("");
    setEmail("");
    setPassword("");
    setRoles(["developer"]);
    setIsActive(true);
    setApiError("");
  }, [open, mode, initial]);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{mode === "create" ? "Add User" : "Edit User"}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-2">
          <div className="space-y-2">
            <Label>Full name</Label>
            <Input value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </div>
          <div className="space-y-2">
            <Label>Email</Label>
            <Input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
          {mode === "create" && (
            <div className="space-y-2">
              <Label>Temporary password</Label>
              <Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            </div>
          )}
          <div className="space-y-2">
            <Label>Roles</Label>
            <div className="flex flex-col gap-2 rounded-md border p-3">
              {ROLES.map((r) => (
                <label key={r} className="flex items-center gap-2 text-sm capitalize">
                  <Checkbox
                    checked={roles.includes(r)}
                    onCheckedChange={(c) =>
                      setRoles((prev) => (c ? [...prev, r] : prev.filter((x) => x !== r)))
                    }
                  />
                  {r}
                </label>
              ))}
            </div>
          </div>
          {mode === "edit" && (
            <div className="flex items-center justify-between rounded-md border p-3">
              <Label>Active</Label>
              <Switch checked={isActive} onCheckedChange={setIsActive} />
            </div>
          )}
          {apiError && (
            <div className="rounded-md border border-destructive/40 bg-destructive/5 px-3 py-2 text-sm text-destructive">
              <span className="font-medium">Save failed: </span>{apiError}
            </div>
          )}
        </div>
        <DialogFooter>
          <Button variant="ghost" disabled={saving} onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            disabled={saving}
            onClick={async () => {
              if (fullName.length < 2) return toast.error("Full name is required");
              if (!/.+@.+\..+/.test(email)) return toast.error("Valid email required");
              if (mode === "create" && (password.length < 8 || !/[A-Z]/.test(password) || !/[0-9]/.test(password)))
                return toast.error("Password must be 8+ chars with uppercase and number");
              if (roles.length === 0) return toast.error("Please assign at least one role");
              setSaving(true);
              setApiError("");
              try {
                await onSubmit({ fullName, email, roles, isActive, password });
              } catch (err) {
                setApiError(err instanceof Error ? err.message : "Request failed — is the backend running?");
              } finally {
                setSaving(false);
              }
            }}
          >
            {saving ? "Saving…" : "Save"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
