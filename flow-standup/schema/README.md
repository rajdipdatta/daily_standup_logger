# Schema Overview

Entity relationship summary for the Team Daily Standup Logger.

```
User ──< ProjectMember >── Project
User ──< Standup >── Project
Standup ──< PMNote
User ──< Notification
User ──  UserPreferences (1:1)
User ──< AuditLog (as actor)
SystemSettings (singleton)
```

## Files

- `schema.ts` — Canonical TypeScript interfaces (also used at runtime by the prototype).
- `schema.json` — JSON Schema (Draft-07) for validation tooling.

## Entities

| Entity            | Purpose                                                |
| ----------------- | ------------------------------------------------------ |
| `User`            | Person who can sign in. Roles are additive.            |
| `Project`         | Work stream with a PM and a member roster.             |
| `ProjectMember`   | Join row between `User` and `Project`.                 |
| `Standup`         | Single daily standup entry by a developer for a project. |
| `PMNote`          | Private PM annotation attached to a standup.           |
| `Notification`    | In-app notification delivered to a user.               |
| `AuditLog`        | Immutable record of admin actions.                     |
| `SystemSettings`  | Singleton org-wide configuration.                      |
| `UserPreferences` | Per-user notification opt-ins.                         |

## Field validation summary

| Field                            | Rule                                |
| -------------------------------- | ----------------------------------- |
| `User.fullName`                  | 2–100 chars                         |
| `User.email`                     | Email format, unique                |
| `Project.name`                   | 3–100 chars, unique                 |
| `Project.description`            | ≤ 500 chars                         |
| `Standup.completedYesterday`     | required, ≤ 2000 chars              |
| `Standup.workingToday`           | required, ≤ 2000 chars              |
| `Standup.blockers`               | ≤ 2000 chars; required if hasBlocker|
| `PMNote.content`                 | ≤ 1000 chars                        |
| `SystemSettings.workingDays`     | ≥ 1 entry                           |
| `SystemSettings.cutoffTime`      | strictly after reminderTime         |
