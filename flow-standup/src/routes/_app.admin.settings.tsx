import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api-client";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Checkbox } from "@/components/ui/checkbox";
import { X } from "lucide-react";
import { toast } from "sonner";
import type { Weekday } from "@/lib/schema";

const DAYS: Weekday[] = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];

export const Route = createFileRoute("/_app/admin/settings")({
  head: () => ({ meta: [{ title: "System Settings — Admin — Standup Logger" }] }),
  component: SettingsPage,
});

function SettingsPage() {
  const [settings, setSettings] = useState({
    id: "settings-1",
    reminderTime: "09:30",
    remindersEnabled: true,
    cutoffTime: "10:30",
    workingDays: ["mon", "tue", "wed", "thu", "fri"] as Weekday[],
    holidays: [] as string[],
    emailNotificationsEnabled: true,
    updatedAt: new Date().toISOString(),
  });
  const [draft, setDraft] = useState(settings);
  const [loading, setLoading] = useState(true);
  const [newHoliday, setNewHoliday] = useState("");
  const isDirty = JSON.stringify(draft) !== JSON.stringify(settings);

  useEffect(() => {
    const loadSettings = async () => {
      try {
        setLoading(true);
        const result = (await apiClient.getSettings()) as typeof settings;
        setSettings(result);
        setDraft(result);
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to load settings";
        toast.error(message);
      } finally {
        setLoading(false);
      }
    };
    void loadSettings();
  }, []);

  return (
    <div className="p-6 max-w-3xl mx-auto">
      <PageHeader title="System Settings" description="Organisation-wide configuration" />

      {loading && (
        <div className="mb-4 rounded-md border px-4 py-2 text-sm text-muted-foreground">Loading settings...</div>
      )}

      {isDirty && (
        <div className="mb-4 rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/20 px-4 py-2 text-sm">
          You have unsaved changes.
        </div>
      )}

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Daily Reminders</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Reminders enabled</Label>
            <Switch
              checked={draft.remindersEnabled}
              onCheckedChange={(v) => setDraft({ ...draft, remindersEnabled: v })}
            />
          </div>
          <div className="space-y-2">
            <Label>Reminder time</Label>
            <Input
              type="time"
              value={draft.reminderTime}
              onChange={(e) => setDraft({ ...draft, reminderTime: e.target.value })}
              disabled={!draft.remindersEnabled}
            />
          </div>
        </CardContent>
      </Card>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Submission Cutoff</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <Label>Cutoff time</Label>
            <Input
              type="time"
              value={draft.cutoffTime}
              onChange={(e) => setDraft({ ...draft, cutoffTime: e.target.value })}
            />
            <p className="text-xs text-muted-foreground">Submissions after this time count as late.</p>
          </div>
        </CardContent>
      </Card>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Working Days</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-wrap gap-3">
            {DAYS.map((d) => (
              <label key={d} className="flex items-center gap-2 text-sm uppercase">
                <Checkbox
                  checked={draft.workingDays.includes(d)}
                  onCheckedChange={(c) =>
                    setDraft({
                      ...draft,
                      workingDays: c
                        ? [...draft.workingDays, d]
                        : draft.workingDays.filter((x) => x !== d),
                    })
                  }
                />
                {d}
              </label>
            ))}
          </div>
          <div className="space-y-2">
            <Label>Holidays</Label>
            <div className="flex gap-2">
              <Input type="date" value={newHoliday} onChange={(e) => setNewHoliday(e.target.value)} />
              <Button
                variant="outline"
                onClick={() => {
                  if (newHoliday && !draft.holidays.includes(newHoliday)) {
                    setDraft({ ...draft, holidays: [...draft.holidays, newHoliday] });
                    setNewHoliday("");
                  }
                }}
              >
                Add
              </Button>
            </div>
            <div className="flex flex-wrap gap-2">
              {draft.holidays.map((h) => (
                <span key={h} className="inline-flex items-center gap-1 rounded-md bg-muted px-2 py-1 text-xs">
                  {h}
                  <button
                    onClick={() => setDraft({ ...draft, holidays: draft.holidays.filter((x) => x !== h) })}
                    className="hover:text-destructive"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Email Notifications</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <Label>Send emails globally</Label>
            <Switch
              checked={draft.emailNotificationsEnabled}
              onCheckedChange={(v) => setDraft({ ...draft, emailNotificationsEnabled: v })}
            />
          </div>
        </CardContent>
      </Card>

      <div className="flex justify-end gap-2">
        <Button variant="ghost" disabled={!isDirty} onClick={() => setDraft(settings)}>
          Discard
        </Button>
        <Button
          disabled={!isDirty}
          onClick={async () => {
            if (draft.workingDays.length === 0) return toast.error("Select at least one working day");
            if (draft.cutoffTime <= draft.reminderTime)
              return toast.error("Cutoff time must be after reminder time");
            const updated = (await apiClient.updateSettings(draft)) as typeof settings;
            setSettings(updated);
            setDraft(updated);
            toast.success("Settings saved");
          }}
        >
          Save changes
        </Button>
      </div>
    </div>
  );
}
