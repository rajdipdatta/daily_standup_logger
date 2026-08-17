import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { useCurrentUser, useStore } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Separator } from "@/components/ui/separator";
import { toast } from "sonner";

export const Route = createFileRoute("/_app/profile")({
  head: () => ({ meta: [{ title: "Profile — Standup Logger" }] }),
  component: ProfilePage,
});

function ProfilePage() {
  const user = useCurrentUser();
  const setUser = useStore((s) => s.setUser);

  const [fullName, setFullName] = useState(user?.fullName ?? "");
  const [currentPw, setCurrentPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [confirmPw, setConfirmPw] = useState("");
  const [prefs, setPrefs] = useState({
    userId: "",
    emailReminders: true,
    blockerAlerts: true,
    ackNotifications: true,
    updatedAt: new Date().toISOString(),
  });

  useEffect(() => {
    if (!user) return;
    setFullName(user.fullName);
  }, [user]);

  useEffect(() => {
    if (!user) return;
    const loadPrefs = async () => {
      try {
        const value = (await apiClient.getPreferences(user.id)) as typeof prefs;
        setPrefs(value);
      } catch {
        setPrefs((prev) => ({ ...prev, userId: user.id }));
      }
    };
    void loadPrefs();
  }, [user]);

  if (!user) return null;

  return (
    <div className="p-6 max-w-3xl mx-auto">
      <PageHeader title="Profile & Preferences" description="Manage your account and notifications" />

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Profile</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Full name</Label>
            <Input value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </div>
          <div className="space-y-2">
            <Label>Email</Label>
            <Input value={user.email} disabled />
            <p className="text-xs text-muted-foreground">Contact support to change your email.</p>
          </div>
          <Button
            onClick={async () => {
              if (fullName.length < 2) return toast.error("Name too short");
              const updated = await apiClient.updateUser(user.id, { fullName });
              setUser(updated);
              toast.success("Profile updated");
            }}
          >
            Save profile
          </Button>
        </CardContent>
      </Card>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Change password</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Current password</Label>
            <Input type="password" value={currentPw} onChange={(e) => setCurrentPw(e.target.value)} />
          </div>
          <div className="space-y-2">
            <Label>New password</Label>
            <Input type="password" value={newPw} onChange={(e) => setNewPw(e.target.value)} />
          </div>
          <div className="space-y-2">
            <Label>Confirm new password</Label>
            <Input type="password" value={confirmPw} onChange={(e) => setConfirmPw(e.target.value)} />
          </div>
          <Button
            onClick={async () => {
              if (!currentPw) return toast.error("Enter your current password");
              if (newPw.length < 8 || !/[A-Z]/.test(newPw) || !/[0-9]/.test(newPw))
                return toast.error("Password must meet complexity requirements");
              if (newPw !== confirmPw) return toast.error("Passwords do not match");
              await apiClient.changePassword(user.id, currentPw, newPw);
              setCurrentPw("");
              setNewPw("");
              setConfirmPw("");
              toast.success("Password updated");
            }}
          >
            Update password
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Notification preferences</CardTitle>
        </CardHeader>
        <CardContent className="space-y-1">
          <PrefRow
            label="Email reminders"
            description="Daily standup reminder via email"
            checked={prefs.emailReminders}
            onChange={async (v) => {
              const updated = (await apiClient.updatePreferences(user.id, { emailReminders: v })) as typeof prefs;
              setPrefs(updated);
              toast.success("Preferences saved");
            }}
          />
          <Separator />
          <PrefRow
            label="Blocker alerts"
            description="Notify me when my submission is acknowledged"
            checked={prefs.blockerAlerts}
            onChange={async (v) => {
              const updated = (await apiClient.updatePreferences(user.id, { blockerAlerts: v })) as typeof prefs;
              setPrefs(updated);
              toast.success("Preferences saved");
            }}
          />
          <Separator />
          <PrefRow
            label="Acknowledgement notifications"
            description="Notify me when a PM acknowledges my blocker"
            checked={prefs.ackNotifications}
            onChange={async (v) => {
              const updated = (await apiClient.updatePreferences(user.id, { ackNotifications: v })) as typeof prefs;
              setPrefs(updated);
              toast.success("Preferences saved");
            }}
          />
        </CardContent>
      </Card>
    </div>
  );
}

function PrefRow({
  label,
  description,
  checked,
  onChange,
}: {
  label: string;
  description: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <div className="flex items-center justify-between py-3">
      <div>
        <p className="font-medium text-sm">{label}</p>
        <p className="text-xs text-muted-foreground">{description}</p>
      </div>
      <Switch checked={checked} onCheckedChange={onChange} />
    </div>
  );
}
