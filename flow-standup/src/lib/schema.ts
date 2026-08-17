// Data model schema for the Team Daily Standup Logger.
// Mirrors the entities defined in the Frontend Technical Blueprint v1.0.

export type Role = "developer" | "pm" | "admin";

export interface User {
  id: string;
  fullName: string;
  email: string;
  roles: Role[];
  isActive: boolean;
  avatarUrl?: string;
  lastLoginAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  pmUserId: string;
  members: string[]; // userIds
  isArchived: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface ProjectMember {
  userId: string;
  projectId: string;
  joinedAt: string;
}

export interface Standup {
  id: string;
  userId: string;
  projectId: string;
  completedYesterday: string;
  workingToday: string;
  blockers?: string;
  hasBlocker: boolean;
  blockerResolved: boolean;
  blockerAcknowledged: boolean;
  isLate: boolean;
  submittedAt: string;
  editedAt?: string;
  editWindowExpiresAt: string;
  createdAt: string;
  updatedAt: string;
  notes?: PMNote[];
}

export interface PMNote {
  id: string;
  standupId: string;
  authorUserId: string;
  authorName?: string;
  content: string;
  createdAt: string;
  updatedAt: string;
}

export type NotificationType =
  | "blocker_alert"
  | "blocker_ack"
  | "blocker_resolved"
  | "note_added"
  | "reminder"
  | "system";

export interface Notification {
  id: string;
  recipientUserId: string;
  type: NotificationType;
  message: string;
  actionLink?: string;
  isRead: boolean;
  sentAt: string;
}

export interface AuditLog {
  id: string;
  actorUserId: string;
  action: string;
  entityType: string;
  entityId: string;
  metadata?: Record<string, unknown>;
  occurredAt: string;
}

export type Weekday = "mon" | "tue" | "wed" | "thu" | "fri" | "sat" | "sun";

export interface SystemSettings {
  id: string;
  reminderTime: string; // "HH:mm"
  remindersEnabled: boolean;
  cutoffTime: string; // "HH:mm"
  workingDays: Weekday[];
  holidays: string[]; // ISO date strings
  emailNotificationsEnabled: boolean;
  updatedAt: string;
}

export interface UserPreferences {
  userId: string;
  emailReminders: boolean;
  blockerAlerts: boolean;
  ackNotifications: boolean;
  updatedAt: string;
}
