# Team Daily Standup Logger — Frontend Technical Blueprint

> **Document Type:** Frontend Prototype Specification
> **Version:** 1.0 | **Date:** June 2026
> **Derived from:** Project Proposal & FRD v1.0
> **Intended for:** Frontend prototype generation, UI engineering, design handoff

---

## Table of Contents

1. [Application Overview](#1-application-overview)
2. [Page-Wise Breakdown](#2-page-wise-breakdown)
3. [Component Hierarchy](#3-component-hierarchy)
4. [User Flows](#4-user-flows)
5. [Interaction Logic](#5-interaction-logic)
6. [State Management](#6-state-management)
7. [Schema Requirements](#7-schema-requirements)
8. [API Surface](#8-api-surface)

---

## 1. Application Overview

### 1.1 Product Name and Purpose

**Product Name:** Team Daily Standup Logger (DSL)

**Purpose:** A web-based platform that replaces informal, scattered team update channels with a single structured interface. Developers log daily standup entries; Project Managers view a consolidated, real-time dashboard; Admins manage users, projects, and system configuration.

---

### 1.2 Target User Roles and Access Levels

| Role | Access Level | Primary Capability |
|------|--------------|--------------------|
| **Developer** | Scoped to own submissions and assigned projects | Log, view, and edit own standup entries |
| **Project Manager (PM)** | Read access to all submissions across assigned projects | View consolidated team updates, manage blockers, export reports |
| **Admin** | Full platform access | Manage users, projects, roles, and system configuration |

> Roles are **additive** — a user may hold multiple roles simultaneously (e.g., an Admin who is also a Developer).

---

### 1.3 Core Modules / Feature Areas

| Module | Description | Roles |
|--------|-------------|-------|
| **Authentication** | Login, logout, session management, password reset | All |
| **Standup Submission** | Daily standup form: completed, working on, blockers | Developer |
| **Developer Dashboard** | Personal submission history, streak counter, filters | Developer |
| **PM Consolidated View** | Team-wide update feed grouped by project and date | PM |
| **Blocker Management** | Flag, acknowledge, and resolve blockers | Developer, PM |
| **Reporting & Export** | Compliance rate, blocker frequency charts, CSV/PDF export | PM |
| **User Management** | Create, edit, deactivate users; assign roles | Admin |
| **Project Management** | Create, archive, assign members and PM to projects | Admin |
| **Notifications** | In-app notification centre; real-time blocker alerts | All |
| **System Settings** | Reminder time, cutoff time, working days, email toggle | Admin |
| **Audit Log** | Immutable log of all admin actions | Admin |
| **Profile & Preferences** | Personal profile, notification preferences | All |

---

## 2. Page-Wise Breakdown

### 2.1 Login Page

- **Route:** `/login`
- **Purpose:** Authenticate returning users via email/password or Google SSO. Entry point for all unauthenticated sessions.

**UI Components:**
- `AppLogo` — brand mark and product name
- `LoginForm` — email input, password input, submit button
- `GoogleSSOButton` — OAuth login trigger
- `ForgotPasswordLink` — navigates to `/forgot-password`
- `FormErrorBanner` — inline error display for failed auth
- `LoadingSpinner` — overlaid during auth request

**Data Displayed:**
- `errorMessage` (on failed login)

**User Actions:**
- Enter email address
- Enter password
- Submit login form
- Click "Sign in with Google"
- Click "Forgot password?"

**Navigation Transitions:**
- On successful login → redirect to role-based home (Developer: `/dashboard`, PM: `/team`, Admin: `/admin/users`)
- Forgot password link → `/forgot-password`

---

### 2.2 Forgot Password Page

- **Route:** `/forgot-password`
- **Purpose:** Allow users to request a password reset email.

**UI Components:**
- `AppLogo`
- `ForgotPasswordForm` — email input, submit button
- `SuccessBanner` — confirmation message after submission
- `BackToLoginLink`

**Data Displayed:**
- `submissionStatus` (idle / success / error)
- `errorMessage`

**User Actions:**
- Enter registered email address
- Submit reset request
- Navigate back to login

**Navigation Transitions:**
- Back to login → `/login`
- After submission → stays on page, shows success banner

---

### 2.3 Reset Password Page

- **Route:** `/reset-password?token={token}`
- **Purpose:** Allow user to set a new password via a tokenised link received by email.

**UI Components:**
- `AppLogo`
- `ResetPasswordForm` — new password input, confirm password input, submit button
- `PasswordStrengthIndicator`
- `FormErrorBanner`
- `SuccessBanner` — with auto-redirect countdown to login

**Data Displayed:**
- `tokenValidationStatus` (valid / expired / invalid)
- `errorMessage`

**User Actions:**
- Enter new password
- Confirm new password
- Submit form

**Navigation Transitions:**
- Token invalid/expired → redirect to `/forgot-password`
- On success → redirect to `/login`

---

### 2.4 Developer Dashboard

- **Route:** `/dashboard`
- **Access:** Developer role
- **Purpose:** Personal home screen. Shows today's submission status, submission history, streak counter, and quick access to log or edit today's standup.

**UI Components:**
- `PageHeader` — page title, date display
- `TodayStatusCard` — shows whether today's standup has been submitted; contains `LogStandupButton` or `EditStandupButton` within edit window
- `StreakBadge` — consecutive submission day count
- `StandupHistoryList` — paginated list of past entries
  - `StandupHistoryCard` (repeated) — date, project name, summary of three fields, blocker badge if applicable, edit button
- `HistoryFilterBar` — project multi-select, date range picker, clear filters button
- `PaginationControls` — page number, previous/next buttons
- `EmptyState` — shown when no history matches filters
- `ReminderBanner` — shown if no submission exists for today past reminder time

**Data Displayed:**
- `currentUser.fullName`
- `todaySubmission` (exists / null)
- `submissionStreak` (count)
- `standupHistory[]`
  - `submittedAt`, `projectName`, `completedYesterday` (truncated), `workingToday` (truncated), `hasBlocker`, `blockerResolved`
- `filterState.selectedProjects`, `filterState.dateRange`
- `pagination.currentPage`, `pagination.totalPages`, `pagination.totalCount`

**User Actions:**
- Click "Log Standup" → opens `StandupFormModal`
- Click "Edit" on today's entry (within 2-hour window) → opens `StandupFormModal` in edit mode
- Select project filter
- Select date range
- Clear filters
- Navigate pagination
- Click a history card to expand full detail → opens `StandupDetailModal`
- Click "Mark Resolved" on a blocker entry

**Navigation Transitions:**
- `StandupFormModal` opens inline (no route change)
- `StandupDetailModal` opens inline
- Sidebar → any other module

---

### 2.5 Standup Form Modal

- **Route:** No dedicated route — modal overlay on `/dashboard`
- **Purpose:** Primary standup entry interface. Handles both create and edit modes.

**UI Components:**
- `ModalOverlay`
- `ModalHeader` — title (Create or Edit mode), close button
- `ProjectMultiSelect` — dropdown of developer's assigned projects
- `TextareaField` — "Completed Yesterday" with char counter
- `TextareaField` — "Working On Today" with char counter
- `TextareaField` — "Blockers" with char counter
- `BlockerFlagToggle` — checkbox/toggle to flag entry as a blocker
- `BlockerConfirmationPrompt` — conditional; appears when blocker toggle is enabled
- `CharacterCountIndicator` — per textarea
- `FormErrorList` — field-level validation messages
- `SubmitButton` — "Submit Standup" / "Save Changes"
- `CancelButton`

**Data Displayed:**
- `assignedProjects[]` — project id, project name
- `existingEntry` (in edit mode) — all three field values, selected projects, hasBlocker flag
- `charCount` per field
- `validationErrors[]`
- `submissionStatus` (idle / loading / success / error)

**User Actions:**
- Select one or more projects
- Type into each textarea
- Toggle blocker flag
- Confirm or dismiss blocker confirmation prompt
- Submit form
- Cancel / close modal

**Navigation Transitions:**
- On success → modal closes, `TodayStatusCard` updates, success toast displayed
- On cancel → modal closes with no changes

---

### 2.6 PM Consolidated View (Team Dashboard)

- **Route:** `/team`
- **Access:** PM role
- **Purpose:** Central command screen for PMs. Shows all team submissions for a selected date, grouped by project. Highlights blockers. Surfaces missing submissions.

**UI Components:**
- `PageHeader` — page title, date
- `DateNavigator` — previous day, next day, date picker, "Today" button
- `TeamFilterBar` — project multi-select, developer multi-select, submission status filter (All / Submitted / Missing)
- `MissingSubmissionsBanner` — count of developers who haven't submitted; expandable list
- `ProjectSubmissionGroup` (repeated per project)
  - `ProjectGroupHeader` — project name, submitted count / total count badge
  - `DeveloperSubmissionRow` (repeated) — developer name, submission status badge, three standup fields (truncated), blocker indicator
  - `BlockerAlertCard` — highlighted separately within group when `hasBlocker` is true
- `EmptyState` — no submissions for the selected filters
- `ExportButton` — triggers export modal
- `PMNoteModal` — add/edit private PM note on a submission

**Data Displayed:**
- `selectedDate`
- `filterState` (selectedProjects, selectedDevelopers, statusFilter)
- `projectGroups[]`
  - `projectId`, `projectName`, `submittedCount`, `totalMemberCount`
  - `submissions[]`
    - `developerName`, `developerAvatar`, `submittedAt`, `completedYesterday`, `workingToday`, `blockers`, `hasBlocker`, `blockerResolved`, `blockerAcknowledged`, `pmNote`
- `missingDevelopers[]` — name, project

**User Actions:**
- Navigate to previous/next day
- Pick a specific date
- Apply project, developer, or status filters
- Expand a developer row to read full standup text
- Click a blocker card to acknowledge it
- Add or edit a private PM note on any submission
- Click "Export" to open `ExportModal`
- Click developer name → navigate to developer profile

**Navigation Transitions:**
- `PMNoteModal` opens inline
- `ExportModal` opens inline
- Developer name → `/admin/users/{userId}` (Admin only) or read-only profile modal

---

### 2.7 Export Modal

- **Route:** Modal overlay on `/team`
- **Purpose:** Let PMs configure and trigger a data export.

**UI Components:**
- `ModalOverlay`
- `ModalHeader` — "Export Team Standups"
- `DateRangePicker` — start date, end date
- `ProjectMultiSelect`
- `FormatSelector` — radio group: CSV / PDF
- `ExportButton`
- `CancelButton`
- `LoadingSpinner` — during export generation

**Data Displayed:**
- `exportConfig.dateRange`, `exportConfig.projects`, `exportConfig.format`
- `exportStatus` (idle / loading / success / error)

**User Actions:**
- Select date range
- Select projects
- Select export format
- Trigger export
- Cancel

**Navigation Transitions:**
- On export success → modal closes, file download initiated
- Cancel → modal closes

---

### 2.8 Notifications Panel

- **Route:** Slide-over panel accessible from any page via `NotificationBell` in the global header
- **Purpose:** Display all in-app notifications (blocker alerts, acknowledgements, reminders, system messages).

**UI Components:**
- `NotificationPanelHeader` — title, "Mark all as read" button, close button
- `NotificationList`
  - `NotificationItem` (repeated) — type icon, message text, timestamp, unread indicator dot, action link
- `EmptyState` — no notifications
- `PaginationControls`

**Data Displayed:**
- `notifications[]`
  - `notificationId`, `type`, `message`, `isRead`, `sentAt`, `actionLink`
- `unreadCount`

**User Actions:**
- Click a notification item → navigates to relevant page
- Mark individual notification as read
- Mark all as read
- Close panel

**Navigation Transitions:**
- Blocker notification → `/team` filtered to the relevant submission
- Acknowledgement notification → `/dashboard` with the relevant entry highlighted

---

### 2.9 Reporting & Analytics Page

- **Route:** `/reports`
- **Access:** PM role
- **Purpose:** Visual analytics for submission compliance, blocker trends, and weekly project summaries.

**UI Components:**
- `PageHeader`
- `ReportFilterBar` — project select, date range picker, developer select
- `ComplianceRateCard` — metric display: percentage submitted vs. total expected
- `ComplianceBarChart` — daily compliance rate over the selected period
- `BlockerFrequencyChart` — bar chart: blocker count per developer
- `WeeklyProjectSummaryTable` — columns: week, project, submitted count, missing count, blocker count
- `EmptyState` — no data for selected filters
- `LoadingSkeleton` — per chart while data loads

**Data Displayed:**
- `reportFilter.project`, `reportFilter.dateRange`, `reportFilter.developer`
- `complianceRate` (percentage)
- `dailyComplianceData[]` — date, submittedCount, expectedCount
- `blockerFrequencyData[]` — developerName, blockerCount
- `weeklySummaryData[]` — weekStartDate, projectName, submittedCount, missingCount, blockerCount

**User Actions:**
- Select project filter
- Select date range
- Select developer filter
- Hover chart elements for tooltips
- Export this report (triggers `ExportModal`)

**Navigation Transitions:**
- Export button → `ExportModal` overlay

---

### 2.10 Admin — User Management Page

- **Route:** `/admin/users`
- **Access:** Admin role
- **Purpose:** Full CRUD interface for managing platform user accounts and role assignments.

**UI Components:**
- `PageHeader` — title, "Add User" button
- `UserSearchBar` — search by name or email
- `UserFilterBar` — role filter, status filter (Active / Inactive)
- `UserTable`
  - `UserTableRow` (repeated) — avatar, fullName, email, role badges, status badge, lastLogin, action menu (Edit / Deactivate / Delete)
- `EmptyState`
- `PaginationControls`
- `AddUserModal` — form to create a new user
- `EditUserModal` — form to edit an existing user
- `ConfirmDeactivateDialog`
- `ConfirmDeleteDialog`

**Data Displayed:**
- `users[]`
  - `userId`, `fullName`, `email`, `roles[]`, `isActive`, `lastLoginAt`, `createdAt`
- `pagination`, `searchQuery`, `filterState`

**User Actions:**
- Search users by name or email
- Filter by role or status
- Click "Add User" → opens `AddUserModal`
- Click "Edit" on a row → opens `EditUserModal`
- Click "Deactivate" → opens `ConfirmDeactivateDialog`
- Click "Delete" → opens `ConfirmDeleteDialog`
- Navigate pagination

**Navigation Transitions:**
- Modal interactions remain on `/admin/users`

---

### 2.11 Admin — Add / Edit User Modal

- **Route:** Modal overlay on `/admin/users`
- **Purpose:** Form to create a new user account or modify an existing one.

**UI Components:**
- `ModalOverlay`
- `ModalHeader`
- `TextInput` — fullName
- `TextInput` — email
- `PasswordInput` — password (create mode only; hidden in edit mode)
- `RoleCheckboxGroup` — Developer, PM, Admin (additive selection)
- `StatusToggle` — Active / Inactive (edit mode only)
- `FormErrorList`
- `SaveButton`
- `CancelButton`

**Data Displayed:**
- `formValues` (fullName, email, roles, isActive)
- `validationErrors[]`
- `submitStatus`

**User Actions:**
- Fill in all fields
- Select one or more roles
- Toggle active status (edit mode)
- Save or cancel

**Navigation Transitions:**
- On save → modal closes, user table refreshes

---

### 2.12 Admin — Project Management Page

- **Route:** `/admin/projects`
- **Access:** Admin role
- **Purpose:** Create and manage projects, assign members and a PM to each project.

**UI Components:**
- `PageHeader` — title, "New Project" button
- `ProjectSearchBar`
- `ProjectStatusFilter` — Active / Archived
- `ProjectTable`
  - `ProjectTableRow` (repeated) — projectName, pmName, memberCount, status badge, createdAt, action menu (Edit / Archive / Delete)
- `EmptyState`
- `PaginationControls`
- `CreateProjectModal`
- `EditProjectModal`
  - `ProjectNameInput`
  - `DescriptionTextarea`
  - `PMAssignSelect` — single PM selector from user list
  - `MemberAssignList` — searchable, checkable list of users to add/remove
- `ConfirmArchiveDialog`
- `ConfirmDeleteDialog`

**Data Displayed:**
- `projects[]`
  - `projectId`, `projectName`, `description`, `pmUser` (id, name), `members[]` (id, name), `isArchived`, `memberCount`, `createdAt`
- `availableUsers[]` — for PM and member selectors
- `pagination`, `searchQuery`, `statusFilter`

**User Actions:**
- Search projects
- Filter by status
- Click "New Project" → opens `CreateProjectModal`
- Click "Edit" → opens `EditProjectModal`
- Assign/remove members in edit modal
- Assign PM in edit modal
- Archive project
- Delete project

**Navigation Transitions:**
- All modals remain on `/admin/projects`

---

### 2.13 Admin — Audit Log Page

- **Route:** `/admin/audit-log`
- **Access:** Admin role
- **Purpose:** Read-only, paginated, filterable view of all admin actions on the platform.

**UI Components:**
- `PageHeader`
- `AuditFilterBar` — actor filter, action type filter, entity type filter, date range picker
- `AuditLogTable`
  - `AuditLogRow` (repeated) — timestamp, actorName, action, entityType, entityId, metadata summary
- `EmptyState`
- `PaginationControls`

**Data Displayed:**
- `auditLogs[]`
  - `logId`, `occurredAt`, `actorName`, `action`, `entityType`, `entityId`, `metadataSummary`
- `filterState`, `pagination`

**User Actions:**
- Filter by actor, action type, entity type, date range
- Navigate pagination
- Expand a row to view full metadata (expandable row)

**Navigation Transitions:**
- No outgoing navigation from this page

---

### 2.14 Admin — System Settings Page

- **Route:** `/admin/settings`
- **Access:** Admin role
- **Purpose:** Configure organisation-wide platform behaviour.

**UI Components:**
- `PageHeader`
- `SettingsSection` — "Daily Reminders"
  - `TimePicker` — reminderTime
  - `StatusToggle` — remindersEnabled
- `SettingsSection` — "Submission Cutoff"
  - `TimePicker` — cutoffTime
- `SettingsSection` — "Working Days"
  - `WeekdayCheckboxGroup` — Mon–Sun toggles
  - `HolidayDateList` — add/remove specific holiday dates
- `SettingsSection` — "Email Notifications"
  - `StatusToggle` — emailNotificationsEnabled
- `SaveSettingsButton`
- `UnsavedChangesBanner` — appears when form is dirty
- `FormErrorList`

**Data Displayed:**
- `settings.reminderTime`, `settings.remindersEnabled`
- `settings.cutoffTime`
- `settings.workingDays[]`
- `settings.holidays[]` — date
- `settings.emailNotificationsEnabled`
- `isDirty` (boolean)

**User Actions:**
- Change reminder time
- Toggle reminders on/off
- Change cutoff time
- Toggle working days
- Add or remove holiday dates
- Toggle global email notifications
- Save all settings

**Navigation Transitions:**
- Navigating away with unsaved changes → `UnsavedChangesConfirmDialog`

---

### 2.15 User Profile & Preferences Page

- **Route:** `/profile`
- **Access:** All roles
- **Purpose:** Personal account details and notification preference configuration.

**UI Components:**
- `PageHeader`
- `ProfileForm`
  - `AvatarUpload`
  - `TextInput` — fullName
  - `TextInput` — email (read-only; requires support to change)
  - `SaveProfileButton`
- `ChangePasswordForm`
  - `PasswordInput` — currentPassword
  - `PasswordInput` — newPassword
  - `PasswordInput` — confirmNewPassword
  - `PasswordStrengthIndicator`
  - `SavePasswordButton`
- `NotificationPreferences`
  - `ToggleRow` — email reminders
  - `ToggleRow` — blocker alerts
  - `ToggleRow` — acknowledgement notifications
- `FormErrorList` per section
- `SuccessToast` per section on save

**Data Displayed:**
- `profile.fullName`, `profile.email`, `profile.avatarUrl`
- `preferences.emailReminders`, `preferences.blockerAlerts`, `preferences.ackNotifications`

**User Actions:**
- Update full name
- Upload/change avatar
- Change password
- Toggle notification preferences
- Save each section independently

**Navigation Transitions:**
- Remains on `/profile`

---

### 2.16 404 — Not Found Page

- **Route:** `*` (catch-all)
- **Purpose:** Handle invalid or unauthorised routes gracefully.

**UI Components:**
- `AppLogo`
- `ErrorIllustration`
- `ErrorHeading` — status code and message
- `GoHomeButton` — navigates to role-based home

**User Actions:**
- Click "Go to Dashboard"

**Navigation Transitions:**
- → Role-based home route

---

## 3. Component Hierarchy

### 3.1 Global Components

These components are rendered on every authenticated page via the root layout.

```
AppShell
├── GlobalHeader
│   ├── AppLogo
│   ├── GlobalNav (role-filtered links)
│   ├── NotificationBell (with unread badge)
│   └── UserAvatarMenu
│       ├── ProfileLink
│       ├── SettingsLink (Admin only)
│       └── LogoutButton
├── Sidebar (desktop)
│   ├── NavItem (repeated, role-filtered)
│   └── SidebarCollapseToggle
└── MainContent (page outlet)
```

**Unauthenticated layout** (login, forgot/reset password) renders only `AppLogo` without sidebar or header.

---

### 3.2 Shared / Reusable Components

These components are used across two or more pages.

| Component | Used On |
|-----------|---------|
| `ModalOverlay` | All modal pages |
| `ModalHeader` | All modals |
| `TextInput` | Login, User Modal, Profile, Reset Password |
| `PasswordInput` | Login, Reset Password, Profile, Add User |
| `TextareaField` | Standup Form, Project Modal |
| `FormErrorList` | All forms |
| `FormErrorBanner` | Login, Reset Password |
| `SuccessBanner` | Forgot Password, Profile sections |
| `LoadingSpinner` | All async actions |
| `LoadingSkeleton` | Table/list loading states |
| `EmptyState` | All list/table views |
| `PaginationControls` | History, User Table, Project Table, Audit Log |
| `StatusBadge` | User Table, Project Table, Submission Rows |
| `ConfirmDialog` | Deactivate/Delete user, Archive/Delete project |
| `Toast` | All post-action feedback |
| `DateRangePicker` | History Filter, Export Modal, Reports, Audit Log |
| `SearchBar` | User Management, Project Management |
| `TimePicker` | System Settings |
| `PasswordStrengthIndicator` | Reset Password, Profile |
| `PageHeader` | All main pages |

---

### 3.3 Page-Specific Components

| Component | Page |
|-----------|------|
| `TodayStatusCard` | Developer Dashboard |
| `StreakBadge` | Developer Dashboard |
| `StandupHistoryList` | Developer Dashboard |
| `StandupHistoryCard` | Developer Dashboard |
| `StandupFormModal` | Developer Dashboard |
| `BlockerFlagToggle` | Standup Form Modal |
| `BlockerConfirmationPrompt` | Standup Form Modal |
| `CharacterCountIndicator` | Standup Form Modal |
| `DateNavigator` | PM Consolidated View |
| `TeamFilterBar` | PM Consolidated View |
| `MissingSubmissionsBanner` | PM Consolidated View |
| `ProjectSubmissionGroup` | PM Consolidated View |
| `DeveloperSubmissionRow` | PM Consolidated View |
| `BlockerAlertCard` | PM Consolidated View |
| `PMNoteModal` | PM Consolidated View |
| `ExportModal` | PM Consolidated View, Reports |
| `ComplianceRateCard` | Reports |
| `ComplianceBarChart` | Reports |
| `BlockerFrequencyChart` | Reports |
| `WeeklyProjectSummaryTable` | Reports |
| `UserTable` / `UserTableRow` | Admin User Management |
| `AddUserModal` / `EditUserModal` | Admin User Management |
| `RoleCheckboxGroup` | Add/Edit User Modal |
| `ProjectTable` / `ProjectTableRow` | Admin Project Management |
| `CreateProjectModal` / `EditProjectModal` | Admin Project Management |
| `MemberAssignList` | Edit Project Modal |
| `AuditLogTable` / `AuditLogRow` | Audit Log |
| `AuditFilterBar` | Audit Log |
| `SettingsSection` | System Settings |
| `WeekdayCheckboxGroup` | System Settings |
| `HolidayDateList` | System Settings |
| `UnsavedChangesBanner` | System Settings |
| `NotificationList` / `NotificationItem` | Notifications Panel |
| `ProfileForm` | Profile |
| `ChangePasswordForm` | Profile |
| `NotificationPreferences` | Profile |
| `AvatarUpload` | Profile |

---

## 4. User Flows

### Flow 1: Developer Logs Daily Standup

- **Flow Name:** Daily Standup Submission
- **Entry Point:** Developer Dashboard `/dashboard` — triggered by reminder banner or proactive visit
- **Exit Point:** Developer Dashboard with `TodayStatusCard` showing submitted state

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Receives in-app reminder notification | `ReminderBanner` appears on dashboard; `NotificationBell` badge increments |
| 2 | Clicks "Log Standup" on `TodayStatusCard` or banner | `StandupFormModal` opens; `ProjectMultiSelect` pre-loads assigned projects |
| 3 | Selects one or more projects from dropdown | Form body becomes active; all three textarea fields enabled |
| 4 | Types into "Completed Yesterday" textarea | `CharacterCountIndicator` updates in real time |
| 5 | Types into "Working On Today" textarea | `CharacterCountIndicator` updates |
| 6 | Types into "Blockers" textarea | `CharacterCountIndicator` updates |
| 7 | Toggles "Flag as Blocker" ON | `BlockerConfirmationPrompt` appears: warns PM will be notified |
| 8 | Confirms blocker prompt | Prompt dismisses; toggle remains on |
| 9 | Clicks "Submit Standup" | Client validation runs; loading state on button; `POST /api/v1/standups` called |
| 10 | — | On success: modal closes; `TodayStatusCard` switches to submitted state; success `Toast` shown |
| 11 | — | If `hasBlocker`: notification dispatched to assigned PM; PM's `NotificationBell` increments |

---

### Flow 2: Developer Edits Today's Submission

- **Flow Name:** Standup Edit (within 2-hour window)
- **Entry Point:** Developer Dashboard — `EditStandupButton` visible on `TodayStatusCard`
- **Exit Point:** Developer Dashboard with updated entry

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks "Edit" on today's `StandupHistoryCard` | `StandupFormModal` opens in edit mode; all fields pre-populated with existing values |
| 2 | Modifies any field(s) | `CharacterCountIndicator` updates; form marked dirty |
| 3 | Clicks "Save Changes" | Validation runs; `PATCH /api/v1/standups/{standupId}` called |
| 4 | — | On success: modal closes; history card updates; success `Toast` shown |

> If the 2-hour edit window has expired, the Edit button is hidden and replaced with a read-only indicator.

---

### Flow 3: Developer Resolves a Blocker

- **Flow Name:** Blocker Resolution
- **Entry Point:** Developer Dashboard — `StandupHistoryCard` with unresolved blocker
- **Exit Point:** History card shows "Resolved" status; PM notified

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks "Mark Resolved" on a blocker entry | `ConfirmDialog` appears: "Mark this blocker as resolved?" |
| 2 | Confirms | `PATCH /api/v1/standups/{standupId}/resolve-blocker` called |
| 3 | — | Blocker badge on history card updates to "Resolved"; PM receives in-app notification |

---

### Flow 4: PM Reviews Team Updates

- **Flow Name:** Consolidated Team View Review
- **Entry Point:** PM navigates to `/team`
- **Exit Point:** PM has reviewed all updates and acknowledged any blockers

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Lands on `/team` | Dashboard loads with today's date selected; all project groups rendered |
| 2 | Sees `MissingSubmissionsBanner` with count | Banner shows names of developers who haven't submitted |
| 3 | Applies project or developer filter | `ProjectSubmissionGroup` list re-renders with filtered results |
| 4 | Expands a `DeveloperSubmissionRow` | Full standup text revealed in-place |
| 5 | Clicks a `BlockerAlertCard` | Blocker detail modal opens; "Acknowledge" button visible |
| 6 | Clicks "Acknowledge" | `PATCH /api/v1/standups/{standupId}/acknowledge-blocker` called; blocker card updates; developer receives notification |
| 7 | Clicks "Add Note" on a submission row | `PMNoteModal` opens with text area |
| 8 | Types note and saves | `POST /api/v1/standups/{standupId}/notes` called; note icon appears on the row |

---

### Flow 5: PM Exports Team Standup Report

- **Flow Name:** Data Export
- **Entry Point:** PM Consolidated View `/team` — clicks "Export"
- **Exit Point:** File downloaded to client machine

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks "Export" | `ExportModal` opens |
| 2 | Selects date range | Date range fields update |
| 3 | Selects projects | Project filter updates |
| 4 | Selects format (CSV or PDF) | Format selection highlighted |
| 5 | Clicks "Export" | Loading state on button; `GET /api/v1/standups/export` called with params |
| 6 | — | File download initiated by browser; modal closes; success `Toast` shown |

---

### Flow 6: Admin Creates a New User

- **Flow Name:** User Onboarding
- **Entry Point:** Admin User Management `/admin/users` — clicks "Add User"
- **Exit Point:** User table refreshed with new entry

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks "Add User" | `AddUserModal` opens with blank form |
| 2 | Fills in full name, email, password | Fields validate on blur |
| 3 | Selects one or more roles | Checkboxes update |
| 4 | Clicks "Save" | Client validation; `POST /api/v1/users` called |
| 5 | — | Modal closes; user table refreshes; success `Toast` shown |
| 6 | — | New user receives a welcome email with login instructions |

---

### Flow 7: Admin Creates and Configures a Project

- **Flow Name:** Project Setup
- **Entry Point:** Admin Project Management `/admin/projects` — clicks "New Project"
- **Exit Point:** Project table refreshed; project visible to assigned members

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks "New Project" | `CreateProjectModal` opens |
| 2 | Enters project name and description | Fields update |
| 3 | Selects a PM from the PM dropdown | PM field populated |
| 4 | Searches and selects members from `MemberAssignList` | Member list updates |
| 5 | Clicks "Create" | `POST /api/v1/projects` called |
| 6 | — | Modal closes; table refreshes; assigned users see the project in their standup form |

---

## 5. Interaction Logic

### 5.1 Form Validation Rules (Field-Level)

#### Login Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `email` | Required; valid email format | "Please enter a valid email address" |
| `password` | Required; min 8 characters | "Password is required" |

#### Standup Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `projects` | At least one project must be selected | "Please select at least one project" |
| `completedYesterday` | Required; max 2,000 characters | "This field is required" / "Maximum 2,000 characters" |
| `workingToday` | Required; max 2,000 characters | "This field is required" / "Maximum 2,000 characters" |
| `blockers` | Optional; max 2,000 characters | "Maximum 2,000 characters" |
| `hasBlocker` | If toggled ON, `blockers` field becomes required | "Please describe the blocker before flagging" |

#### Add / Edit User Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `fullName` | Required; min 2 characters; max 100 characters | "Full name is required" / "Name too short/long" |
| `email` | Required; valid email format; unique in system | "Valid email required" / "Email already in use" |
| `password` | Required (create only); min 8 chars; 1 uppercase; 1 number | "Password must be at least 8 characters with one uppercase letter and one number" |
| `roles` | At least one role must be selected | "Please assign at least one role" |

#### Change Password Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `currentPassword` | Required | "Current password is required" |
| `newPassword` | Required; min 8 chars; 1 uppercase; 1 number; must differ from current | "New password must meet complexity requirements" |
| `confirmNewPassword` | Must match `newPassword` | "Passwords do not match" |

#### Create / Edit Project Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `projectName` | Required; min 3 characters; max 100 characters; unique | "Project name is required" / "Name already exists" |
| `description` | Optional; max 500 characters | "Maximum 500 characters" |
| `pmUserId` | Required | "Please assign a Project Manager" |

#### System Settings Form
| Field | Rule | Error Message |
|-------|------|---------------|
| `reminderTime` | Required if reminders enabled; valid time format | "Please set a valid reminder time" |
| `cutoffTime` | Required; must be after `reminderTime` | "Cutoff time must be after reminder time" |
| `workingDays` | At least one day must be selected | "At least one working day must be selected" |

---

### 5.2 Conditional Rendering Logic

| Condition | Element Shown | Element Hidden |
|-----------|---------------|----------------|
| User has not submitted today + past reminder time | `ReminderBanner` | — |
| User has submitted today | `EditStandupButton` (within 2-hour window) | `LogStandupButton` |
| 2-hour edit window expired | Read-only indicator | `EditStandupButton` |
| `hasBlocker` toggle is ON | `BlockerConfirmationPrompt` | — |
| Standup has `hasBlocker: true` | `BlockerAlertCard`, blocker highlight | — |
| Standup has `blockerResolved: true` | "Resolved" badge | "Mark Resolved" button |
| Standup has `blockerAcknowledged: true` | "Acknowledged" badge (PM view) | "Acknowledge" button |
| PM has added a note to a submission | Note icon on `DeveloperSubmissionRow` | "Add Note" prompt |
| Admin filter: status = "Inactive" | Deactivated user rows | — |
| Project `isArchived: true` | "Archived" badge; all actions disabled except Delete | Edit / Archive buttons |
| `emailNotificationsEnabled: false` in settings | Notification settings greyed out | — |
| Settings form is dirty | `UnsavedChangesBanner` | — |
| User role does not include PM | `/team` and `/reports` links hidden in nav | — |
| User role does not include Admin | All `/admin/*` links hidden in nav | — |

---

### 5.3 Error and Empty States

| Screen / Component | Empty State | Error State |
|--------------------|-------------|-------------|
| `StandupHistoryList` | "No standups yet — log your first one today!" | "Failed to load history. Retry." |
| `ProjectSubmissionGroup` | "No submissions for this project on the selected date." | "Failed to load team updates. Retry." |
| `MissingSubmissionsBanner` | Hidden (all submitted) | — |
| `UserTable` | "No users found matching your search." | "Failed to load users. Retry." |
| `ProjectTable` | "No projects found. Create your first project." | "Failed to load projects. Retry." |
| `AuditLogTable` | "No audit events match the selected filters." | "Failed to load audit log. Retry." |
| `NotificationList` | "You're all caught up — no notifications." | "Failed to load notifications. Retry." |
| `ComplianceBarChart` | "No data available for the selected period." | "Chart failed to load." |
| `BlockerFrequencyChart` | "No blockers logged in this period." | "Chart failed to load." |
| `WeeklyProjectSummaryTable` | "No submissions in the selected range." | "Failed to load report." |
| All forms | — | Inline `FormErrorList` below offending field; red border on field |
| API auth failure (401) | — | Full-page redirect to `/login` with "Session expired" banner |
| API forbidden (403) | — | Inline `AccessDeniedBanner` with role explanation |
| Network offline | — | Global `OfflineBanner` at top of screen |

---

### 5.4 Loading States

| Trigger | Loading Indicator |
|---------|-------------------|
| Page initial data fetch | `LoadingSkeleton` replaces content area |
| Table / list data fetch | `LoadingSkeleton` rows (3–5 placeholder rows) |
| Form submission in progress | Button text replaced with spinner; button disabled |
| Chart data loading | `LoadingSkeleton` card in chart container |
| Export generation | Button spinner; modal locked |
| Notification panel open | `LoadingSkeleton` list items |
| Modal opening with prefetch | Spinner inside modal body |

---

## 6. State Management

### 6.1 Global State Variables

These are available application-wide (e.g., via context or a global store).

| Variable | Type | Description |
|----------|------|-------------|
| `currentUser` | Object | Authenticated user: id, fullName, email, roles, avatarUrl |
| `authToken` | String | JWT access token |
| `authStatus` | Enum | `authenticated` / `unauthenticated` / `loading` |
| `unreadNotificationCount` | Number | Badge count on `NotificationBell` |
| `notifications` | Array | Latest notifications for the current user |
| `globalSettings` | Object | reminderTime, cutoffTime, workingDays, emailEnabled (Admin-fetched) |
| `toastQueue` | Array | Queue of active toast messages |
| `isOnline` | Boolean | Network connectivity status |

---

### 6.2 Local State Per Page

| Page | Local State Variables |
|------|-----------------------|
| Login | `formValues` (email, password), `isLoading`, `errorMessage` |
| Developer Dashboard | `todaySubmission`, `standupHistory[]`, `filterState`, `pagination`, `isModalOpen`, `editTarget`, `isLoading` |
| Standup Form Modal | `formValues` (projects, completedYesterday, workingToday, blockers, hasBlocker), `charCounts`, `validationErrors`, `isLoading`, `mode` (create/edit) |
| PM Consolidated View | `selectedDate`, `filterState`, `projectGroups[]`, `missingDevelopers[]`, `isExportModalOpen`, `isPMNoteModalOpen`, `activePMNoteTargetId`, `isLoading` |
| Reports | `reportFilter`, `complianceData`, `blockerData`, `weeklyData`, `isLoading` |
| Admin User Management | `users[]`, `searchQuery`, `filterState`, `pagination`, `isAddModalOpen`, `isEditModalOpen`, `editTarget`, `isConfirmDialogOpen`, `confirmAction`, `isLoading` |
| Admin Project Management | `projects[]`, `searchQuery`, `statusFilter`, `pagination`, `isCreateModalOpen`, `isEditModalOpen`, `editTarget`, `availableUsers[]`, `isLoading` |
| Admin Audit Log | `auditLogs[]`, `filterState`, `pagination`, `isLoading` |
| Admin Settings | `settings` (all fields), `isDirty`, `validationErrors`, `isSaving` |
| Profile | `profileFormValues`, `passwordFormValues`, `preferences`, `isSaving` (per section), `validationErrors` (per section) |

---

### 6.3 Data Passed Between Components (Props / Events)

| Parent → Child | Data Passed |
|----------------|-------------|
| `Developer Dashboard` → `StandupHistoryCard` | `standup` object, `isEditable` boolean, `onEdit` callback, `onResolveBlocker` callback |
| `Developer Dashboard` → `StandupFormModal` | `mode` (create/edit), `existingEntry` (edit mode), `assignedProjects[]`, `onSubmitSuccess` callback, `onClose` callback |
| `PM Consolidated View` → `ProjectSubmissionGroup` | `projectData` (name, submissions[]), `onAcknowledgeBlocker` callback, `onAddNote` callback |
| `ProjectSubmissionGroup` → `DeveloperSubmissionRow` | `submission` object, `onAcknowledgeBlocker` callback, `onAddNote` callback |
| `PM Consolidated View` → `ExportModal` | `defaultDateRange`, `availableProjects[]`, `onExportSuccess` callback, `onClose` callback |
| `Admin User Management` → `EditUserModal` | `user` object, `onSaveSuccess` callback, `onClose` callback |
| `Admin User Management` → `ConfirmDialog` | `dialogType`, `targetName`, `onConfirm` callback, `onCancel` callback |
| `Admin Project Management` → `EditProjectModal` | `project` object, `availableUsers[]`, `onSaveSuccess` callback, `onClose` callback |
| `AppShell` → `GlobalHeader` | `currentUser`, `unreadNotificationCount` |
| `GlobalHeader` → `NotificationBell` | `unreadCount`, `onOpen` callback |
| Any page → `Toast` | `message`, `type` (success/error/info), `duration` |
| Any form → `FormErrorList` | `errors[]` (field, message pairs) |
| Any list → `PaginationControls` | `currentPage`, `totalPages`, `onPageChange` callback |
| Any list → `EmptyState` | `message`, `illustrationType`, optional `actionLabel`, `onAction` callback |

---

## 7. Schema Requirements

### 7.1 Entity: `User`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `fullName` | String | Yes | Max 100 chars |
| `email` | String | Yes | Unique; used for login |
| `passwordHash` | String | Yes | Not exposed to frontend |
| `roles` | Array\<Enum\> | Yes | Values: `developer`, `pm`, `admin` |
| `isActive` | Boolean | Yes | Default: true |
| `avatarUrl` | String | No | URL to profile image |
| `lastLoginAt` | DateTime | No | |
| `createdAt` | DateTime | Yes | Server-set |
| `updatedAt` | DateTime | Yes | Server-set |

---

### 7.2 Entity: `Project`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `name` | String | Yes | Unique; max 100 chars |
| `description` | String | No | Max 500 chars |
| `pmUserId` | UUID | Yes | FK → User |
| `isArchived` | Boolean | Yes | Default: false |
| `createdAt` | DateTime | Yes | |
| `updatedAt` | DateTime | Yes | |

---

### 7.3 Entity: `ProjectMember`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `userId` | UUID | Yes | FK → User |
| `projectId` | UUID | Yes | FK → Project |
| `joinedAt` | DateTime | Yes | Server-set |

> Composite primary key on (`userId`, `projectId`)

---

### 7.4 Entity: `Standup`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `userId` | UUID | Yes | FK → User |
| `projectId` | UUID | Yes | FK → Project |
| `completedYesterday` | Text | Yes | Max 2,000 chars |
| `workingToday` | Text | Yes | Max 2,000 chars |
| `blockers` | Text | No | Max 2,000 chars |
| `hasBlocker` | Boolean | Yes | Default: false |
| `blockerResolved` | Boolean | Yes | Default: false |
| `blockerAcknowledged` | Boolean | Yes | Default: false |
| `submittedAt` | DateTime | Yes | Server-set |
| `editedAt` | DateTime | No | Set on update |
| `editWindowExpiresAt` | DateTime | Yes | `submittedAt` + 2 hours |
| `createdAt` | DateTime | Yes | |
| `updatedAt` | DateTime | Yes | |

---

### 7.5 Entity: `PMNote`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `standupId` | UUID | Yes | FK → Standup |
| `authorUserId` | UUID | Yes | FK → User (PM) |
| `content` | Text | Yes | Max 1,000 chars |
| `createdAt` | DateTime | Yes | |
| `updatedAt` | DateTime | Yes | |

---

### 7.6 Entity: `Notification`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `recipientUserId` | UUID | Yes | FK → User |
| `type` | Enum | Yes | `blocker_alert`, `blocker_ack`, `blocker_resolved`, `reminder`, `system` |
| `message` | String | Yes | Pre-rendered display text |
| `actionLink` | String | No | Deep link within the app |
| `isRead` | Boolean | Yes | Default: false |
| `sentAt` | DateTime | Yes | Server-set |

---

### 7.7 Entity: `AuditLog`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Primary key |
| `actorUserId` | UUID | Yes | FK → User |
| `action` | String | Yes | e.g. `user.created`, `project.archived` |
| `entityType` | String | Yes | e.g. `user`, `project` |
| `entityId` | UUID | Yes | ID of the affected entity |
| `metadata` | JSON | No | Additional context (before/after values) |
| `occurredAt` | DateTime | Yes | Server-set; immutable |

---

### 7.8 Entity: `SystemSettings`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `id` | UUID | Yes | Single-row table |
| `reminderTime` | Time | Yes | e.g. "09:30" |
| `remindersEnabled` | Boolean | Yes | |
| `cutoffTime` | Time | Yes | e.g. "10:00" |
| `workingDays` | Array\<Enum\> | Yes | Values: `mon`–`sun` |
| `holidays` | Array\<Date\> | No | Specific blocked dates |
| `emailNotificationsEnabled` | Boolean | Yes | |
| `updatedAt` | DateTime | Yes | |

---

### 7.9 Entity: `UserPreferences`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `userId` | UUID | Yes | FK → User; 1:1 |
| `emailReminders` | Boolean | Yes | Default: true |
| `blockerAlerts` | Boolean | Yes | Default: true |
| `ackNotifications` | Boolean | Yes | Default: true |
| `updatedAt` | DateTime | Yes | |

---

### 7.10 Entity Relationships Summary

```
User ──< ProjectMember >── Project
User ──< Standup >── Project
Standup ──< PMNote
User ──< Notification
User ──  UserPreferences (1:1)
User ──< AuditLog (as actor)
SystemSettings (singleton)
```

---

## 8. API Surface

> All routes are prefixed with `/api/v1/`. All requests require a valid `Authorization: Bearer {token}` header unless marked **Public**. Response shapes list field names only.

---

### 8.1 Authentication

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| POST | `/auth/login` | Authenticate with email + password | Public |
| POST | `/auth/logout` | Invalidate session token | All |
| POST | `/auth/forgot-password` | Request password reset email | Public |
| POST | `/auth/reset-password` | Set new password via reset token | Public |
| GET | `/auth/me` | Fetch current authenticated user profile | All |

**POST `/auth/login`**
- Request: `email`, `password`
- Response: `accessToken`, `user` (`id`, `fullName`, `email`, `roles`, `avatarUrl`)

**POST `/auth/reset-password`**
- Request: `token`, `newPassword`
- Response: `success` (boolean)

**GET `/auth/me`**
- Response: `id`, `fullName`, `email`, `roles`, `avatarUrl`, `lastLoginAt`

---

### 8.2 Standups

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/standups` | List standups (own or team) | Developer, PM |
| POST | `/standups` | Create a new standup entry | Developer |
| GET | `/standups/{standupId}` | Get a single standup detail | Developer (own), PM |
| PATCH | `/standups/{standupId}` | Edit own standup (within 2-hour window) | Developer |
| PATCH | `/standups/{standupId}/resolve-blocker` | Mark blocker as resolved | Developer |
| PATCH | `/standups/{standupId}/acknowledge-blocker` | PM acknowledges a blocker | PM |
| GET | `/standups/export` | Export standups to CSV or PDF | PM |

**GET `/standups`** (query params)
- `date`, `projectId`, `userId`, `status` (submitted/missing), `page`, `limit`
- Response: `total`, `page`, `limit`, `items[]` (`id`, `userId`, `developerName`, `projectId`, `projectName`, `completedYesterday`, `workingToday`, `blockers`, `hasBlocker`, `blockerResolved`, `blockerAcknowledged`, `submittedAt`, `editWindowExpiresAt`)

**POST `/standups`**
- Request: `projectIds[]`, `completedYesterday`, `workingToday`, `blockers`, `hasBlocker`
- Response: `id`, `submittedAt`, `editWindowExpiresAt`

**PATCH `/standups/{standupId}`**
- Request: `completedYesterday`, `workingToday`, `blockers`, `hasBlocker` (all optional)
- Response: `id`, `editedAt`

**GET `/standups/export`** (query params)
- `startDate`, `endDate`, `projectIds[]`, `format` (csv/pdf)
- Response: Binary file stream

---

### 8.3 PM Notes

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| POST | `/standups/{standupId}/notes` | Add a private PM note | PM |
| PATCH | `/standups/{standupId}/notes/{noteId}` | Edit a PM note | PM (own notes) |
| DELETE | `/standups/{standupId}/notes/{noteId}` | Delete a PM note | PM (own notes) |

**POST `/standups/{standupId}/notes`**
- Request: `content`
- Response: `id`, `content`, `createdAt`

---

### 8.4 Users

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/users` | List all users (with filters) | Admin |
| POST | `/users` | Create a new user account | Admin |
| GET | `/users/{userId}` | Get a user's profile | Admin |
| PATCH | `/users/{userId}` | Update user details or roles | Admin |
| PATCH | `/users/{userId}/deactivate` | Deactivate a user | Admin |
| DELETE | `/users/{userId}` | Delete a user (soft-delete) | Admin |
| GET | `/users/{userId}/preferences` | Get notification preferences | Own user |
| PATCH | `/users/{userId}/preferences` | Update notification preferences | Own user |
| PATCH | `/users/{userId}/password` | Change password | Own user |
| PATCH | `/users/{userId}/avatar` | Upload/update avatar | Own user |

**GET `/users`** (query params)
- `search`, `role`, `isActive`, `page`, `limit`
- Response: `total`, `page`, `limit`, `items[]` (`id`, `fullName`, `email`, `roles`, `isActive`, `lastLoginAt`, `createdAt`)

**POST `/users`**
- Request: `fullName`, `email`, `password`, `roles[]`
- Response: `id`, `fullName`, `email`, `roles`, `createdAt`

**PATCH `/users/{userId}/preferences`**
- Request: `emailReminders`, `blockerAlerts`, `ackNotifications` (all optional)
- Response: updated preferences object

---

### 8.5 Projects

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/projects` | List all projects | Admin, PM; Developers see own |
| POST | `/projects` | Create a new project | Admin |
| GET | `/projects/{projectId}` | Get project detail with members | Admin, PM |
| PATCH | `/projects/{projectId}` | Update project details or PM | Admin |
| PATCH | `/projects/{projectId}/archive` | Archive a project | Admin |
| DELETE | `/projects/{projectId}` | Delete a project | Admin |
| POST | `/projects/{projectId}/members` | Add members to project | Admin |
| DELETE | `/projects/{projectId}/members/{userId}` | Remove a member | Admin |

**GET `/projects`** (query params)
- `search`, `isArchived`, `page`, `limit`
- Response: `total`, `page`, `limit`, `items[]` (`id`, `name`, `description`, `pmUser` (`id`, `fullName`), `memberCount`, `isArchived`, `createdAt`)

**POST `/projects`**
- Request: `name`, `description`, `pmUserId`, `memberIds[]`
- Response: `id`, `name`, `createdAt`

**POST `/projects/{projectId}/members`**
- Request: `userIds[]`
- Response: `addedCount`, `members[]` (`id`, `fullName`)

---

### 8.6 Notifications

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/notifications` | List notifications for current user | All |
| PATCH | `/notifications/{notificationId}/read` | Mark one notification as read | All |
| PATCH | `/notifications/read-all` | Mark all notifications as read | All |

**GET `/notifications`** (query params)
- `isRead`, `page`, `limit`
- Response: `total`, `unreadCount`, `items[]` (`id`, `type`, `message`, `actionLink`, `isRead`, `sentAt`)

---

### 8.7 Reports

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/reports/compliance` | Daily compliance rate over a date range | PM |
| GET | `/reports/blocker-frequency` | Blocker count per developer | PM |
| GET | `/reports/weekly-summary` | Weekly summary per project | PM |

**GET `/reports/compliance`** (query params)
- `startDate`, `endDate`, `projectId`
- Response: `complianceRate`, `dailyData[]` (`date`, `submittedCount`, `expectedCount`)

**GET `/reports/blocker-frequency`** (query params)
- `startDate`, `endDate`, `projectId`, `userId`
- Response: `items[]` (`developerName`, `blockerCount`)

**GET `/reports/weekly-summary`** (query params)
- `startDate`, `endDate`, `projectId`
- Response: `items[]` (`weekStartDate`, `projectName`, `submittedCount`, `missingCount`, `blockerCount`)

---

### 8.8 System Settings

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/settings` | Retrieve current system settings | Admin |
| PATCH | `/settings` | Update system settings | Admin |

**GET `/settings`**
- Response: `reminderTime`, `remindersEnabled`, `cutoffTime`, `workingDays[]`, `holidays[]`, `emailNotificationsEnabled`, `updatedAt`

**PATCH `/settings`**
- Request: Any subset of settings fields
- Response: Full updated settings object

---

### 8.9 Audit Log

| Method | Route | Purpose | Access |
|--------|-------|---------|--------|
| GET | `/audit-logs` | List audit events with filters | Admin |

**GET `/audit-logs`** (query params)
- `actorUserId`, `action`, `entityType`, `startDate`, `endDate`, `page`, `limit`
- Response: `total`, `page`, `limit`, `items[]` (`id`, `occurredAt`, `actorName`, `action`, `entityType`, `entityId`, `metadataSummary`)

---

*End of Frontend Technical Blueprint — Team Daily Standup Logger v1.0*

---

> **Document Control**
>
> | Version | Date | Change |
> |---------|------|--------|
> | 1.0 | June 2026 | Initial blueprint derived from Project Proposal & FRD v1.0 |
