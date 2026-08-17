// Lightweight client store for session/auth state and transient UI fallbacks.
// Seeded frontend datasets were removed so UI data should come from backend APIs.
import { create } from "zustand";
import { createJSONStorage, persist, type StateStorage } from "zustand/middleware";
import type {
  User,
  Project,
  Standup,
  PMNote,
  Notification,
  AuditLog,
  SystemSettings,
  UserPreferences,
  Role,
} from "./schema";

const today = new Date();
const iso = (d: Date) => d.toISOString();

const users: User[] = [];
const projects: Project[] = [];
const standups: Standup[] = [];
const pmNotes: PMNote[] = [];
const notifications: Notification[] = [];
const auditLogs: AuditLog[] = [];

const settings: SystemSettings = {
  id: "settings-1",
  reminderTime: "09:00",
  remindersEnabled: true,
  cutoffTime: "17:00",
  workingDays: ["mon", "tue", "wed", "thu", "fri"],
  holidays: [],
  emailNotificationsEnabled: true,
  updatedAt: iso(today),
};

const preferences: Record<string, UserPreferences> = {};

interface StoreState {
  currentUserId: string | null;
  currentUser: User | null;
  users: User[];
  projects: Project[];
  standups: Standup[];
  pmNotes: PMNote[];
  notifications: Notification[];
  auditLogs: AuditLog[];
  settings: SystemSettings;
  preferences: Record<string, UserPreferences>;
  // actions
  login: (email: string) => User | null;
  logout: () => void;
  setUser: (user: User) => void;
  addStandup: (s: Omit<Standup, "id" | "submittedAt" | "editWindowExpiresAt" | "createdAt" | "updatedAt">) => void;
  updateStandup: (id: string, patch: Partial<Standup>) => void;
  resolveBlocker: (id: string) => void;
  acknowledgeBlocker: (id: string) => void;
  addPMNote: (standupId: string, authorUserId: string, content: string) => void;
  markNotificationRead: (id: string) => void;
  markAllNotificationsRead: (userId: string) => void;
  addUser: (u: Omit<User, "id" | "createdAt" | "updatedAt">) => void;
  updateUser: (id: string, patch: Partial<User>) => void;
  deactivateUser: (id: string) => void;
  deleteUser: (id: string) => void;
  addProject: (p: Omit<Project, "id" | "createdAt" | "updatedAt">) => void;
  updateProject: (id: string, patch: Partial<Project>) => void;
  archiveProject: (id: string) => void;
  deleteProject: (id: string) => void;
  updateSettings: (patch: Partial<SystemSettings>) => void;
  updatePreferences: (userId: string, patch: Partial<UserPreferences>) => void;
  setRoleHint: (role: Role) => void;
}

let _id = 1000;
const newId = (prefix: string) => `${prefix}-${++_id}-${Date.now().toString(36)}`;

const noopStorage: StateStorage = {
  getItem: () => null,
  setItem: () => {},
  removeItem: () => {},
};

export const useStore = create<StoreState>()(persist((set, get) => ({
  currentUserId: null,
  currentUser: null,
  users,
  projects,
  standups,
  pmNotes,
  notifications,
  auditLogs,
  settings,
  preferences,

  login: (email) => {
    const user = get().users.find((u) => u.email.toLowerCase() === email.toLowerCase() && u.isActive);
    if (user) {
      set({ currentUserId: user.id, currentUser: user });
      return user;
    }
    return null;
  },
  logout: () => set({ currentUserId: null, currentUser: null }),
  setUser: (user) => set((st) => ({
    currentUser: user,
    currentUserId: user.id,
    users: st.users.some((u) => u.id === user.id)
      ? st.users.map((u) => (u.id === user.id ? user : u))
      : [user, ...st.users],
  })),

  addStandup: (s) => {
    const submittedAt = new Date();
    const exp = new Date(submittedAt);
    exp.setHours(exp.getHours() + 2);
    const standup: Standup = {
      ...s,
      id: newId("s"),
      submittedAt: submittedAt.toISOString(),
      editWindowExpiresAt: exp.toISOString(),
      createdAt: submittedAt.toISOString(),
      updatedAt: submittedAt.toISOString(),
    };
    set((st) => ({ standups: [standup, ...st.standups] }));
  },
  updateStandup: (id, patch) =>
    set((st) => ({
      standups: st.standups.map((s) =>
        s.id === id ? { ...s, ...patch, editedAt: new Date().toISOString(), updatedAt: new Date().toISOString() } : s,
      ),
    })),
  resolveBlocker: (id) =>
    set((st) => ({ standups: st.standups.map((s) => (s.id === id ? { ...s, blockerResolved: true } : s)) })),
  acknowledgeBlocker: (id) =>
    set((st) => ({ standups: st.standups.map((s) => (s.id === id ? { ...s, blockerAcknowledged: true } : s)) })),
  addPMNote: (standupId, authorUserId, content) =>
    set((st) => ({
      pmNotes: [
        ...st.pmNotes,
        {
          id: newId("n"),
          standupId,
          authorUserId,
          content,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        },
      ],
    })),
  markNotificationRead: (id) =>
    set((st) => ({ notifications: st.notifications.map((n) => (n.id === id ? { ...n, isRead: true } : n)) })),
  markAllNotificationsRead: (userId) =>
    set((st) => ({
      notifications: st.notifications.map((n) => (n.recipientUserId === userId ? { ...n, isRead: true } : n)),
    })),
  addUser: (u) =>
    set((st) => ({
      users: [
        ...st.users,
        { ...u, id: newId("u"), createdAt: new Date().toISOString(), updatedAt: new Date().toISOString() },
      ],
    })),
  updateUser: (id, patch) =>
    set((st) => ({
      users: st.users.map((u) => (u.id === id ? { ...u, ...patch, updatedAt: new Date().toISOString() } : u)),
    })),
  deactivateUser: (id) =>
    set((st) => ({ users: st.users.map((u) => (u.id === id ? { ...u, isActive: false } : u)) })),
  deleteUser: (id) => set((st) => ({ users: st.users.filter((u) => u.id !== id) })),
  addProject: (p) =>
    set((st) => ({
      projects: [
        ...st.projects,
        { ...p, id: newId("p"), createdAt: new Date().toISOString(), updatedAt: new Date().toISOString() },
      ],
    })),
  updateProject: (id, patch) =>
    set((st) => ({
      projects: st.projects.map((p) => (p.id === id ? { ...p, ...patch, updatedAt: new Date().toISOString() } : p)),
    })),
  archiveProject: (id) =>
    set((st) => ({ projects: st.projects.map((p) => (p.id === id ? { ...p, isArchived: true } : p)) })),
  deleteProject: (id) => set((st) => ({ projects: st.projects.filter((p) => p.id !== id) })),
  updateSettings: (patch) =>
    set((st) => ({ settings: { ...st.settings, ...patch, updatedAt: new Date().toISOString() } })),
  updatePreferences: (userId, patch) =>
    set((st) => ({
      preferences: {
        ...st.preferences,
        [userId]: {
          ...(st.preferences[userId] ?? {
            userId,
            emailReminders: true,
            blockerAlerts: true,
            ackNotifications: true,
            updatedAt: new Date().toISOString(),
          }),
          ...patch,
          updatedAt: new Date().toISOString(),
        },
      },
    })),
  setRoleHint: () => {},
}), {
  name: "flow-standup-store",
  version: 2,
  storage: createJSONStorage(() => (typeof window === "undefined" ? noopStorage : localStorage)),
  migrate: (persistedState) => {
    const state = (persistedState as Partial<StoreState>) ?? {};
    return {
      ...state,
      users: [],
      projects: [],
      standups: [],
      pmNotes: [],
      notifications: [],
      auditLogs: [],
      preferences: {},
    } as StoreState;
  },
  partialize: (state) => ({
    currentUserId: state.currentUserId,
    currentUser: state.currentUser,
    users: state.users,
    projects: state.projects,
    standups: state.standups,
    pmNotes: state.pmNotes,
    notifications: state.notifications,
    auditLogs: state.auditLogs,
    settings: state.settings,
    preferences: state.preferences,
  }),
}));

export const useCurrentUser = () => {
  const id = useStore((s) => s.currentUserId);
  const currentUser = useStore((s) => s.currentUser);
  const users = useStore((s) => s.users);
  if (currentUser && id === currentUser.id) return currentUser;
  return id ? users.find((u) => u.id === id) ?? null : null;
};
