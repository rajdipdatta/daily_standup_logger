import { Link, Outlet, useNavigate, useRouterState } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { useCurrentUser, useStore } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import {
  Bell,
  Home,
  Users,
  FolderKanban,
  BarChart3,
  Settings,
  ScrollText,
  LayoutDashboard,
  Menu,
  UserCircle,
  LogOut,
} from "lucide-react";
import type { Role } from "@/lib/schema";
import { formatDistanceToNow } from "date-fns";

interface NavItem {
  label: string;
  to: string;
  icon: React.ComponentType<{ className?: string }>;
  roles: Role[];
}

const NAV: NavItem[] = [
  { label: "My Dashboard", to: "/dashboard", icon: Home, roles: ["developer"] },
  { label: "Team View", to: "/team", icon: LayoutDashboard, roles: ["pm"] },
  { label: "Reports", to: "/reports", icon: BarChart3, roles: ["pm"] },
  { label: "Users", to: "/admin/users", icon: Users, roles: ["admin"] },
  { label: "Projects", to: "/admin/projects", icon: FolderKanban, roles: ["admin"] },
  { label: "Audit Log", to: "/admin/audit-log", icon: ScrollText, roles: ["admin"] },
  { label: "Settings", to: "/admin/settings", icon: Settings, roles: ["admin"] },
];

function NavLinks({ onNavigate }: { onNavigate?: () => void }) {
  const user = useCurrentUser();
  const pathname = useRouterState({ select: (r) => r.location.pathname });
  if (!user) return null;
  const items = NAV.filter((n) => n.roles.some((r) => user.roles.includes(r)));
  return (
    <nav className="flex flex-col gap-1 p-2">
      {items.map((item) => {
        const active = pathname === item.to || pathname.startsWith(item.to + "/");
        return (
          <Link
            key={item.to}
            to={item.to}
            onClick={onNavigate}
            className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
              active
                ? "bg-primary/10 text-primary font-medium"
                : "text-muted-foreground hover:bg-muted hover:text-foreground"
            }`}
          >
            <item.icon className="h-4 w-4" />
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}

function NotificationsPanel() {
  const user = useCurrentUser();
  const [notifications, setNotifications] = useState<
    { id: string; recipientUserId: string; message: string; actionLink?: string; isRead: boolean; sentAt: string }[]
  >([]);
  const [open, setOpen] = useState(false);
  if (!user) return null;

  const loadNotifications = async () => {
    try {
      const result = await apiClient.listNotifications();
      setNotifications(
        (result.data as { id: string; recipientUserId: string; message: string; actionLink?: string; isRead: boolean; sentAt: string }[]) ?? [],
      );
    } catch {
      setNotifications([]);
    }
  };

  useEffect(() => {
    void loadNotifications();
  }, []);

  useEffect(() => {
    if (open) {
      void loadNotifications();
    }
  }, [open]);

  const mine = notifications.filter((n) => n.recipientUserId === user.id);
  const unread = mine.filter((n) => !n.isRead).length;
  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>
        <Button variant="ghost" size="icon" className="relative" aria-label="Notifications">
          <Bell className="h-5 w-5" />
          {unread > 0 && (
            <span className="absolute -top-0.5 -right-0.5 h-4 min-w-4 rounded-full bg-destructive text-destructive-foreground text-[10px] font-medium grid place-items-center px-1">
              {unread}
            </span>
          )}
        </Button>
      </SheetTrigger>
      <SheetContent className="w-full sm:max-w-md">
        <SheetHeader className="flex flex-row items-center justify-between">
          <SheetTitle>Notifications</SheetTitle>
          {unread > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={async () => {
                await apiClient.markAllNotificationsAsRead();
                await loadNotifications();
              }}
            >
              Mark all as read
            </Button>
          )}
        </SheetHeader>
        <div className="mt-4 flex flex-col gap-2 overflow-auto">
          {mine.length === 0 && (
            <p className="text-sm text-muted-foreground text-center py-8">
              You&apos;re all caught up — no notifications.
            </p>
          )}
          {mine.map((n) => (
            <Link
              key={n.id}
              to={n.actionLink ?? "/dashboard"}
              onClick={async () => {
                await apiClient.markNotificationAsRead(n.id);
                await loadNotifications();
                setOpen(false);
              }}
              className={`rounded-md border p-3 text-sm hover:bg-muted ${
                !n.isRead ? "border-primary/30 bg-primary/5" : "border-border"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <p className="font-medium">{n.message}</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    {formatDistanceToNow(new Date(n.sentAt), { addSuffix: true })}
                  </p>
                </div>
                {!n.isRead && <span className="h-2 w-2 rounded-full bg-primary mt-1.5" />}
              </div>
            </Link>
          ))}
        </div>
      </SheetContent>
    </Sheet>
  );
}

export function AppShell() {
  const user = useCurrentUser();
  const logout = useStore((s) => s.logout);
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [isHydrated, setIsHydrated] = useState(false);

  // Mark as hydrated on mount to allow Zustand to rehydrate
  useEffect(() => {
    // Give Zustand time to rehydrate from localStorage
    const timer = setTimeout(() => {
      setIsHydrated(true);
    }, 50);
    return () => clearTimeout(timer);
  }, []);

  // Restore API token from localStorage
  useEffect(() => {
    const token = localStorage.getItem("auth_token");
    if (token) {
      apiClient.setToken(token);
    }
  }, []);

  useEffect(() => {
    // Only redirect after hydration is complete and no user
    if (isHydrated && !user) {
      navigate({ to: "/login" });
    }
  }, [user, navigate, isHydrated]);

  if (!user) return null;

  const initials = user.fullName
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("");

  return (
    <div className="min-h-screen flex flex-col bg-background">
      <header className="sticky top-0 z-30 border-b bg-background/80 backdrop-blur">
        <div className="flex items-center gap-3 px-4 h-14">
          <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
            <SheetTrigger asChild>
              <Button variant="ghost" size="icon" className="md:hidden" aria-label="Open menu">
                <Menu className="h-5 w-5" />
              </Button>
            </SheetTrigger>
            <SheetContent side="left" className="w-64 p-0">
              <SheetHeader className="p-4 border-b">
                <SheetTitle>Standup Logger</SheetTitle>
              </SheetHeader>
              <NavLinks onNavigate={() => setMobileOpen(false)} />
            </SheetContent>
          </Sheet>
          <Link to="/dashboard" className="flex items-center gap-2 font-semibold">
            <div className="h-8 w-8 rounded-lg bg-primary text-primary-foreground grid place-items-center text-sm font-bold">
              DSL
            </div>
            <span className="hidden sm:inline">Standup Logger</span>
          </Link>
          <div className="ml-auto flex items-center gap-2">
            <NotificationsPanel />
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="gap-2 h-9">
                  <Avatar className="h-7 w-7">
                    <AvatarFallback className="text-xs">{initials}</AvatarFallback>
                  </Avatar>
                  <span className="hidden sm:inline text-sm">{user.fullName}</span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>
                  <div className="text-sm">{user.fullName}</div>
                  <div className="text-xs text-muted-foreground">{user.email}</div>
                  <div className="flex gap-1 mt-2">
                    {user.roles.map((r) => (
                      <Badge key={r} variant="secondary" className="text-[10px]">
                        {r}
                      </Badge>
                    ))}
                  </div>
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={() => navigate({ to: "/profile" })}>
                  <UserCircle className="h-4 w-4 mr-2" />
                  Profile & Preferences
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem
                  onClick={() => {
                    logout();
                    navigate({ to: "/login" });
                  }}
                >
                  <LogOut className="h-4 w-4 mr-2" />
                  Sign out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </header>
      <div className="flex flex-1">
        <aside className="hidden md:block w-60 border-r bg-card/40">
          <NavLinks />
        </aside>
        <main className="flex-1 min-w-0">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
