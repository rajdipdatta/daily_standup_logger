# API Documentation

The OpenAPI 3.0 specification for the Team Daily Standup Logger backend
contract is defined in [`openapi.yaml`](./openapi.yaml).

**Note**: this prototype is frontend-only. The spec describes the backend
the frontend is designed against — no server is implemented here.

## Quick reference

| Group         | Path prefix             |
| ------------- | ----------------------- |
| Auth          | `/auth/*`               |
| Standups      | `/standups`             |
| PM Notes      | `/standups/{id}/notes`  |
| Users         | `/users`                |
| Projects      | `/projects`             |
| Notifications | `/notifications`        |
| Reports       | `/reports/*`            |
| Settings      | `/settings`             |
| Audit         | `/audit-logs`           |

All routes are prefixed with `/api/v1/` and require
`Authorization: Bearer {token}` unless flagged as public.

## Standard error codes

| Code | Meaning                                       |
| ---- | --------------------------------------------- |
| 400  | Bad request                                   |
| 401  | Missing or invalid token                      |
| 403  | Forbidden (insufficient role)                 |
| 404  | Resource not found                            |
| 409  | Conflict (e.g. duplicate email/project name)  |
| 422  | Validation failure (field-level errors)       |
| 429  | Rate limited                                  |
| 500  | Server error                                  |

## Viewing the spec

Drop `openapi.yaml` into any OpenAPI viewer:

- https://editor.swagger.io
- https://redocly.github.io/redoc/
- `npx @redocly/cli preview-docs api-docs/openapi.yaml`
