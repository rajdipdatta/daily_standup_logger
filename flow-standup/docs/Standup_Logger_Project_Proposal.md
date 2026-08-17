# Team Daily Standup Logger
### Project Proposal & Functional Requirements Document

> **Version:** 1.0 | **Date:** June 2026 | **Classification:** Internal Use Only
> **Prepared for:** Engineering & Product Leadership

---

## Table of Contents

1. [Project Overview & Objectives](#1-project-overview--objectives)
2. [Target Audience](#2-target-audience)
3. [Key Features & Functional Requirements](#3-key-features--functional-requirements)
4. [User Flow](#4-user-flow)
5. [Technical Stack](#5-technical-stack)
6. [Appendix: Document Control](#appendix-document-control)

---

## 1. Project Overview & Objectives

### 1.1 Executive Summary

Team Daily Standup Logger (DSL) is a lightweight, web-based productivity platform purpose-built for modern software development teams. It replaces fragmented, informal update channels — WhatsApp groups, email threads, and ad-hoc Slack messages — with a single structured interface where developers record their daily progress and Project Managers gain real-time, consolidated visibility into team output.

DSL enforces the proven three-question standup format pioneered by agile methodology, persists every entry in a queryable database, and surfaces intelligent summaries to stakeholders — all without requiring a synchronous meeting.

---

### 1.2 The Problem

Engineering teams routinely lose 15–30 minutes per day chasing status updates across unstructured communication channels. This creates three compounding problems:

- **Fragmented visibility:** Managers receive updates at inconsistent times and in inconsistent formats, making cross-team comparison nearly impossible.
- **Invisible blockers:** Blockers go unnoticed for hours or days because they are buried in high-volume chat threads.
- **No audit trail:** There is no persistent, searchable record of what was completed — hampering sprint retrospectives, performance reviews, and historical reporting.

---

### 1.3 Core Objectives

| # | Objective | Success Metric |
|---|-----------|----------------|
| O-1 | Centralise daily updates into a single platform | Zero status requests via WhatsApp/email within 30 days of launch |
| O-2 | Reduce PM effort in collecting team updates | PM time spent chasing updates reduced by ≥80% |
| O-3 | Surface blockers within minutes of logging | Blocker notification delivered to PM within 60 seconds |
| O-4 | Provide a searchable historical record | Full-text search across all entries ≤500 ms P95 |
| O-5 | Ensure high daily adoption by developers | ≥85% of team members log an update on any given working day |

---

## 2. Target Audience

DSL targets small-to-medium software product companies (10–200 engineers) that operate in agile or hybrid-agile delivery models. The following three personas represent the primary user groups.

---

### 👩‍💻 Developer

**Primary user.** Logs updates once per day (typically morning). Values speed — the form must be completable in under 90 seconds. May work across multiple projects simultaneously.

> **Pain point:** Repetitive manual reporting with no feedback on whether updates were seen.

---

### 📋 Project Manager

**Power consumer.** Views consolidated updates across all developers and projects. Needs to identify blockers instantly and export reports for leadership. Typically non-technical.

> **Pain point:** Chasing updates individually; no single source of truth.

---

### 🔐 Admin

**Platform owner.** Manages user accounts, project definitions, team assignments, and system configuration. Usually a Tech Lead or Engineering Manager.

> **Pain point:** Onboarding friction; lack of audit controls in informal tools.

---

## 3. Key Features & Functional Requirements

Requirements are written using the **MoSCoW method**:

- **MUST** — Non-negotiable for v1.0 launch
- **SHOULD** — High-value, targeted for v1.1
- **COULD** — Nice-to-have, placed in backlog

---

### 3.1 Developer Features

#### FR-D1: Daily Standup Submission

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-D1.1 | Developer can log three standup fields: (1) What I completed yesterday, (2) What I am working on today, (3) Any blockers | MUST | Free-text, 2,000 char limit per field |
| FR-D1.2 | Developer selects one or more projects per submission | MUST | Dropdown populated from assigned projects |
| FR-D1.3 | Submission is date-stamped server-side (not client) | MUST | Prevents backdating |
| FR-D1.4 | Developer can edit their own submission up to 2 hours after initial submission | SHOULD | Edit history retained |
| FR-D1.5 | System sends an in-app reminder at a configurable time if no submission exists for the day | SHOULD | Default: 9:30 AM local time |
| FR-D1.6 | Developer can mark a blocker as 'resolved' after submission | SHOULD | Notifies PM automatically |

#### FR-D2: Developer Dashboard

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-D2.1 | Developer sees their own standup history in reverse-chronological order | MUST | Paginated, 10 per page |
| FR-D2.2 | Dashboard displays a submission streak counter (consecutive days logged) | COULD | Gamification hook |
| FR-D2.3 | Developer can filter their own history by project and date range | SHOULD | — |

---

### 3.2 Project Manager Features

#### FR-P1: Consolidated Team View

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-P1.1 | PM sees all submissions grouped by project and date on a single dashboard | MUST | Default view: today |
| FR-P1.2 | PM can filter by project, developer, date, and submission status (submitted / missing) | MUST | — |
| FR-P1.3 | Blockers are visually highlighted in red across all views | MUST | Colour + icon indicator |
| FR-P1.4 | PM receives an in-app and email notification when a developer flags a blocker | MUST | Delivered within 60 s |
| FR-P1.5 | PM sees a 'missing submissions' list showing who has not logged by a configurable cutoff time | SHOULD | Default cutoff: 10 AM |
| FR-P1.6 | PM can add private notes/comments to any developer's submission | SHOULD | Visible to PM only |
| FR-P1.7 | PM can export the consolidated view to CSV or PDF | SHOULD | Date range selectable |

#### FR-P2: Reporting & Analytics

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-P2.1 | PM can view a weekly summary report per project | SHOULD | Auto-generated every Monday |
| FR-P2.2 | PM can view blocker frequency per developer over a time period | COULD | Bar chart visualisation |
| FR-P2.3 | PM can view team submission compliance rate (% of team who logged on any day) | SHOULD | — |

---

### 3.3 Admin Features

#### FR-A1: User & Project Management

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-A1.1 | Admin can create, edit, deactivate, and delete user accounts | MUST | Soft-delete preferred |
| FR-A1.2 | Admin can assign users to one or more roles: Developer, PM, Admin | MUST | Roles are additive |
| FR-A1.3 | Admin can create, rename, archive, and delete projects | MUST | Archived projects are read-only |
| FR-A1.4 | Admin can assign and remove developers from projects | MUST | — |
| FR-A1.5 | Admin can assign a PM to each project | MUST | One PM per project in v1 |
| FR-A1.6 | Admin can view a full audit log of all administrative actions | SHOULD | Immutable, 12-month retention |

#### FR-A2: System Configuration

| Req ID | Requirement | Priority | Notes |
|--------|-------------|----------|-------|
| FR-A2.1 | Admin can configure daily reminder time and submission cutoff time organisation-wide | SHOULD | — |
| FR-A2.2 | Admin can configure working days (e.g. exclude weekends or public holidays) | SHOULD | — |
| FR-A2.3 | Admin can enable/disable email notifications globally | SHOULD | — |

---

### 3.4 Authentication & Security Requirements

| Req ID | Requirement | Priority |
|--------|-------------|----------|
| FR-S1 | All users must authenticate via email + password. JWT-based sessions with 8-hour expiry. | MUST |
| FR-S2 | Passwords must be hashed using bcrypt (cost factor ≥12). | MUST |
| FR-S3 | All data in transit must be encrypted via TLS 1.2+. | MUST |
| FR-S4 | Role-based access control (RBAC) enforced at the API layer. Developers cannot access other developers' projects. | MUST |
| FR-S5 | Google OAuth 2.0 SSO login option. | SHOULD |
| FR-S6 | Two-factor authentication (TOTP). | COULD |

---

## 4. User Flow

### 4.1 Primary Flow: Developer Submits Daily Standup

The following describes the complete end-to-end journey for the most critical use case — a developer submitting their morning standup update.

| Step | Actor | Action | System Response / Detail |
|------|-------|--------|--------------------------|
| 1 | System | Send daily reminder | At 9:30 AM, system sends an in-app notification: *"Time to log your standup!"* |
| 2 | Developer | Open application & log in | Navigates to DSL web app. Enters email + password. JWT token issued; developer redirected to dashboard. |
| 3 | Developer | Click 'Log Standup' | Standup form modal opens. Project selector pre-populated with developer's assigned projects. |
| 4 | Developer | Select project(s) | Chooses one or more projects from the multi-select dropdown. Form fields are scoped to the selection. |
| 5 | Developer | Fill in three standup fields | Completes: (1) Completed Yesterday, (2) Working on Today, (3) Blockers. Blocker field has an optional 'Flag as Blocker' toggle. |
| 6 | Developer | Toggle blocker flag *(conditional)* | If a blocker is flagged, a confirmation prompt appears: *"This will immediately notify your PM."* Developer confirms. |
| 7 | Developer | Submit form | Clicks 'Submit Standup'. Client-side validation runs (required fields, character limits). `POST /api/standups` called. |
| 8 | System | Persist & acknowledge | Entry written to DB with server timestamp. `200 OK` returned. Toast notification: *"Standup logged for [Date]!"* |
| 9 | System | Notify PM *(if blocker)* | If blocker flag set, system dispatches in-app + email notification to the project's assigned PM within 60 seconds. |
| 10 | PM | View consolidated dashboard | PM sees the new submission appear in real-time on the team view. Blocker entry highlighted in red with alert icon. |
| 11 | PM | Acknowledge blocker | PM clicks the blocker, reads the detail, and marks it 'Acknowledged'. Developer receives in-app notification of acknowledgement. |

---

### 4.2 Secondary Flow: PM Reviews End-of-Day Summary

1. PM navigates to the Consolidated View dashboard.
2. Selects date = today and project = All Projects.
3. Reviews submissions grouped by project. Identifies any 'Missing' badges on developer rows.
4. Clicks 'Export' → selects CSV. File downloaded with all entries for the day.
5. Shares exported report in the leadership Slack channel.

---

## 5. Technical Stack

The architecture follows a modern three-tier model: a React single-page application communicates with a RESTful Python API, which persists data in a relational database. The design allows for local SQLite development and PostgreSQL production deployment with no application-level code changes.

---

### 5.1 Architecture Overview

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **Frontend** | React 18 + Vite | Component-driven UI, fast HMR in development, large ecosystem. React Query for server-state management. React Router v6 for SPA routing. |
| **UI Library** | Tailwind CSS + shadcn/ui | Utility-first styling with accessible, pre-built components. Reduces custom CSS by ~70%. |
| **Backend** | Python 3.12 + FastAPI | High-performance async API framework with automatic OpenAPI docs. Pydantic v2 for request validation. Uvicorn ASGI server. |
| **ORM** | SQLAlchemy 2.0 | Unified ORM for both SQLite and PostgreSQL. Alembic for schema migrations. Zero application-code change between environments. |
| **Database (Dev)** | SQLite 3 | Zero-config local development. Single file, version-controllable seed data. Ideal for onboarding new contributors. |
| **Database (Prod)** | PostgreSQL 16 | ACID-compliant, battle-tested relational DB. Full-text search via `tsvector`. Horizontal read scaling via read replicas. |
| **Auth** | JWT + bcrypt | Stateless authentication. `python-jose` for JWT encoding. Passlib + bcrypt for password hashing (cost factor 12). |
| **Email** | SMTP / SendGrid | FastAPI-Mail for transactional emails (reminders, blocker alerts). SendGrid for production delivery. Local SMTP (MailHog) for dev. |
| **Task Queue** | Celery + Redis | Async task processing for reminder dispatch and report generation. Redis as broker and result backend. |
| **Containerisation** | Docker + Compose | `docker-compose.yml` brings up full local stack (API, DB, Redis, MailHog) in a single command. CI/CD via GitHub Actions. |

---

### 5.2 High-Level Data Model

All tables include `created_at` and `updated_at` timestamps managed by the ORM.

| Entity | Key Fields | Relationships |
|--------|------------|---------------|
| `users` | `id`, `email`, `password_hash`, `full_name`, `role`, `is_active` | Has many standups; belongs to many projects |
| `projects` | `id`, `name`, `description`, `pm_user_id`, `is_archived` | Has many standups; has many users (via `project_members`) |
| `project_members` | `user_id`, `project_id`, `joined_at` | Junction table: users ↔ projects |
| `standups` | `id`, `user_id`, `project_id`, `completed_yesterday`, `working_today`, `blockers`, `has_blocker`, `blocker_resolved`, `submitted_at` | Belongs to user and project |
| `notifications` | `id`, `recipient_user_id`, `type`, `payload`, `is_read`, `sent_at` | Belongs to user |
| `audit_logs` | `id`, `actor_user_id`, `action`, `entity_type`, `entity_id`, `metadata`, `occurred_at` | Append-only log |

---

### 5.3 API Design Principles

- RESTful resource-oriented endpoints versioned under `/api/v1/`
- JSON request and response bodies throughout
- HTTP status codes used semantically (`200`, `201`, `400`, `401`, `403`, `404`, `422`, `500`)
- All list endpoints support pagination via `?page=` and `?limit=` query parameters
- OpenAPI 3.1 documentation auto-generated by FastAPI, served at `/docs`
- Rate limiting: 60 requests/minute per authenticated user (`429` on breach)

---

### 5.4 Non-Functional Requirements

| Category | Requirement | Target |
|----------|-------------|--------|
| Performance | API response time (P95) | ≤200 ms for reads, ≤500 ms for writes |
| Availability | Uptime SLA (production) | 99.5% monthly |
| Scalability | Concurrent users supported | 200 concurrent sessions in v1 |
| Accessibility | WCAG compliance level | WCAG 2.1 AA |
| Browser Support | Minimum supported browsers | Chrome 120+, Firefox 120+, Safari 17+, Edge 120+ |
| Mobile | Responsive layout | Fully usable on 375 px width viewport |
| Data Retention | Standup records retained | Minimum 24 months; configurable by Admin |

---

## Appendix: Document Control

| Version | Date | Author | Change Summary |
|---------|------|--------|----------------|
| 1.0 | June 2026 | Product Team | Initial release for internal review |

---

> **Next Steps:**
> Share this document with Engineering Lead for t-shirt sizing → Schedule kick-off meeting → Create Jira epics from FR items → Begin UI wireframes for Developer and PM dashboards.

---

*This document is classified as Internal Use Only. Do not distribute outside the organisation without prior written approval from the Product team.*
