# Team Daily Standup Logger - Backend

FastAPI backend for the Team Daily Standup Logger application.

## Project Structure

```
backend/
├── app/
│   ├── api/                 # Route handlers/controllers
│   │   ├── auth_routes.py
│   │   ├── user_routes.py
│   │   ├── project_routes.py
│   │   ├── standup_routes.py
│   │   ├── pm_note_routes.py
│   │   ├── notification_routes.py
│   │   ├── report_routes.py
│   │   ├── settings_routes.py
│   │   └── audit_routes.py
│   ├── services/            # Business logic layer
│   │   ├── auth_service.py
│   │   ├── user_service.py
│   │   ├── project_service.py
│   │   ├── standup_service.py
│   │   ├── pm_note_service.py
│   │   └── report_service.py
│   ├── utils/               # Utilities
│   │   ├── auth.py         # JWT and password utilities
│   │   ├── exceptions.py   # Custom exceptions
│   │   ├── validation.py   # Validation helpers
│   │   └── common.py       # Common utilities
│   ├── middleware/          # Request/response middleware
│   ├── schemas.py           # Pydantic models for validation
│   ├── config.py            # Configuration settings
│   ├── dependencies.py      # FastAPI dependencies
│   └── main.py              # FastAPI app entry point
├── prisma/
│   └── schema.prisma        # Prisma database schema
├── tests/                   # Unit tests
│   ├── test_auth_service.py
│   ├── test_user_service.py
│   ├── test_standup_service.py
│   ├── test_project_service.py
│   ├── test_pm_note_and_notification_service.py
│   └── test_report_settings_audit_service.py
├── requirements.txt         # Python dependencies
├── pytest.ini               # Pytest configuration
├── .env.example             # Example environment variables
└── README.md                # This file
```

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite
- **ORM**: Prisma
- **Authentication**: JWT (PyJWT)
- **Password Hashing**: bcrypt
- **Validation**: Pydantic

## Getting Started

### 1. Setup Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# Important: Change JWT_SECRET_KEY in production
```

### 4. Setup Database with Prisma

```bash
# Install Prisma CLI
pip install prisma

# Generate Prisma client
prisma generate

# Run migrations
prisma migrate dev --name init
```

### 5. Run the Application

```bash
# Development mode with auto-reload
python -m app.main

# Or use Uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 3000
```

The API will be available at `http://localhost:3000`
API docs: `http://localhost:3000/docs`

## API Documentation

All endpoints are prefixed with `/api/v1/`. Authentication requires Bearer token in `Authorization` header.

### Authentication

- `POST /auth/login` - Login with email/password
- `POST /auth/logout` - Logout current user
- `POST /auth/forgot-password` - Request password reset
- `POST /auth/reset-password` - Reset password with token
- `GET /auth/me` - Get current user

### Users

- `GET /users` - List users (admin)
- `POST /users` - Create user (admin)
- `GET /users/{userId}` - Get user profile
- `PATCH /users/{userId}` - Update user (admin)
- `DELETE /users/{userId}` - Delete user (admin)
- `PATCH /users/{userId}/deactivate` - Deactivate user
- `GET /users/{userId}/preferences` - Get notification preferences
- `PATCH /users/{userId}/preferences` - Update preferences
- `PATCH /users/{userId}/password` - Change password
- `PATCH /users/{userId}/avatar` - Upload avatar

### Projects

- `GET /projects` - List projects
- `POST /projects` - Create project (admin)
- `GET /projects/{projectId}` - Get project
- `PATCH /projects/{projectId}` - Update project
- `DELETE /projects/{projectId}` - Delete project
- `PATCH /projects/{projectId}/archive` - Archive project
- `POST /projects/{projectId}/members` - Add members
- `DELETE /projects/{projectId}/members/{userId}` - Remove member

### Standups

- `GET /standups` - List standups
- `POST /standups` - Create standup
- `GET /standups/{standupId}` - Get standup
- `PATCH /standups/{standupId}` - Update standup (2-hour window)
- `PATCH /standups/{standupId}/resolve-blocker` - Resolve blocker
- `PATCH /standups/{standupId}/acknowledge-blocker` - Acknowledge blocker
- `GET /standups/export` - Export standups (CSV/PDF)

### PM Notes

- `POST /standups/{standupId}/notes` - Create note
- `PATCH /standups/{standupId}/notes/{noteId}` - Update note
- `DELETE /standups/{standupId}/notes/{noteId}` - Delete note

### Notifications

- `GET /notifications` - List notifications
- `PATCH /notifications/{notificationId}/read` - Mark as read
- `PATCH /notifications/read-all` - Mark all as read

### Reports

- `GET /reports/compliance` - Compliance rate report
- `GET /reports/blocker-frequency` - Blocker frequency report
- `GET /reports/weekly-summary` - Weekly summary report

### Settings

- `GET /settings` - Get system settings (admin)
- `PATCH /settings` - Update settings (admin)

### Audit

- `GET /audit-logs` - List audit logs (admin)

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth_service.py

# Run with coverage
pytest --cov=app tests/

# Run with verbose output
pytest -v
```

## Database Migrations

```bash
# Create a new migration
prisma migrate dev --name migration_name

# Deploy migrations to database
prisma migrate deploy

# Reset database (careful!)
prisma migrate reset
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENV` | Environment (development/production) | development |
| `DATABASE_URL` | SQLite database URL | file:./dev.db |
| `JWT_SECRET_KEY` | Secret key for JWT signing | (required) |
| `JWT_ALGORITHM` | JWT algorithm | HS256 |
| `JWT_EXPIRATION_HOURS` | JWT expiration time | 24 |
| `RESET_TOKEN_EXPIRATION_HOURS` | Password reset token expiration | 24 |
| `EDIT_WINDOW_HOURS` | Standup edit window | 2 |
| `CORS_ORIGINS` | CORS allowed origins | localhost:3000 |

## Error Handling

All endpoints return standardized error responses:

```json
{
  "error": "ERROR_CODE",
  "message": "Human readable error message",
  "fields": [  // Only for validation errors
    {
      "field": "fieldName",
      "message": "Field error message"
    }
  ]
}
```

### Common Status Codes

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict (e.g., duplicate)
- `422` - Validation Error
- `500` - Internal Server Error

## Implementation Notes

### TODO Items

The following areas need to be implemented with actual database operations:

1. **Prisma Integration**: All service methods are stubbed with TODO comments. Implement database queries using Prisma client.

2. **Authentication**: Implement JWT token generation, validation, and password hashing.

3. **Email Notifications**: Integrate email service for password resets and notifications.

4. **File Upload**: Implement avatar upload to file storage service.

5. **Export Functionality**: Implement CSV/PDF export for standups.

6. **Pagination**: Ensure proper pagination is implemented in all list endpoints.

7. **Permission Checks**: Validate user roles and permissions for each endpoint.

8. **Audit Logging**: Log all significant actions to audit log.

## Development Guidelines

1. **Keep services focused**: Services should contain business logic only.
2. **Use dependencies**: Leverage FastAPI dependencies for authentication and validation.
3. **Error handling**: Raise appropriate exceptions, let handlers convert to HTTP responses.
4. **Testing**: Add unit tests for all service functions.
5. **Database migrations**: Use Prisma migrations for schema changes.
6. **Validation**: Use Pydantic schemas for request validation.

## Security Considerations

1. Never commit `.env` files with real secrets
2. Use strong JWT_SECRET_KEY in production
3. Validate all user input
4. Check permissions before operations
5. Use HTTPS in production
6. Implement rate limiting
7. Keep dependencies updated

## Contributing

1. Create feature branches from main
2. Write tests for new features
3. Follow existing code style
4. Update documentation
5. Submit pull requests for review

## License

[Specify your license here]
