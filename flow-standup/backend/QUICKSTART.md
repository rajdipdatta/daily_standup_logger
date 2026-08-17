# Quick Start Guide

## Backend Setup (5 minutes)

### 1. Navigate to Backend
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment
```bash
cp .env.example .env

# Edit .env - important settings:
# - JWT_SECRET_KEY: Generate a strong random string
# - DATABASE_URL: Default is file:./dev.db
```

### 5. Setup Database
```bash
# Generate Prisma client
prisma generate

# Create and migrate database
prisma migrate dev --name init
```

### 6. Run Server
```bash
# Development (with auto-reload)
python -m app.main

# Alternative with Uvicorn
uvicorn app.main:app --reload --port 3000
```

### 7. Test API
- Open browser: `http://localhost:3000/docs`
- Try endpoints in Swagger UI
- Check health: `http://localhost:3000/health`

---

## Common Commands

### Database
```bash
# Create new migration
prisma migrate dev --name add_column_name

# Reset database
prisma migrate reset

# View database GUI
prisma studio

# Regenerate client
prisma generate
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_auth_service.py::TestAuthService::test_authenticate_user_success

# Verbose output
pytest -v
```

### Development
```bash
# Start server with reload
uvicorn app.main:app --reload

# Start on different port
uvicorn app.main:app --reload --port 3001

# Production mode (no reload)
uvicorn app.main:app --host 0.0.0.0 --port 3000
```

### Docker
```bash
# Build image
docker build -t standup-backend .

# Run container
docker run -p 3000:3000 standup-backend

# Using Docker Compose
docker-compose up

# Stop services
docker-compose down
```

---

## Project Structure Quick Reference

```
backend/
├── app/
│   ├── api/            - HTTP route handlers
│   ├── services/       - Business logic
│   ├── utils/          - Helpers and utilities
│   ├── schemas.py      - Pydantic validation
│   ├── config.py       - Settings
│   ├── main.py         - App entry point
│   └── dependencies.py - Auth/middleware
├── prisma/
│   └── schema.prisma   - Database schema
├── tests/              - Unit tests
└── requirements.txt    - Dependencies
```

---

## Adding New Features

### Add New Endpoint

1. **Create Service Method** in `app/services/your_service.py`:
```python
@staticmethod
async def your_method(param: str) -> Dict[str, Any]:
    """Your method docstring."""
    # Implementation here
    return result
```

2. **Create Route Handler** in `app/api/your_routes.py`:
```python
@router.get("/your-endpoint", status_code=200)
async def your_endpoint(
    param: str = Query(...),
    current_user: dict = Depends(get_current_user)
):
    """Your endpoint docstring."""
    result = await YourService.your_method(param)
    return result
```

3. **Add Schema** in `app/schemas.py`:
```python
class YourRequest(BaseModel):
    field1: str
    field2: int

class YourResponse(BaseModel):
    result: str
```

4. **Add Tests** in `tests/test_your_service.py`:
```python
@pytest.mark.asyncio
async def test_your_method_success():
    """Test description."""
    # TODO: Implement test
    pass
```

---

## Environment Variables Explained

```env
# Application
ENV=development              # development or production
DEBUG=True                   # Enable debug mode

# API
API_V1_STR=/api/v1          # API prefix

# Database
DATABASE_URL=file:./dev.db  # SQLite file path

# JWT
JWT_SECRET_KEY=your-key     # Secret for signing tokens
JWT_ALGORITHM=HS256         # Algorithm (don't change)
JWT_EXPIRATION_HOURS=24     # Token validity

# Features
RESET_TOKEN_EXPIRATION_HOURS=24  # Password reset validity
EDIT_WINDOW_HOURS=2         # Standup edit window

# CORS
CORS_ORIGINS=["http://localhost:3000"]  # Allowed origins
```

---

## Troubleshooting

### Python Not Found
```bash
# Make sure Python is installed
python --version

# Might need to use python3
python3 --version
```

### Virtual Environment Issues
```bash
# Deactivate current venv
deactivate

# Remove venv
rm -rf venv  # or: rmdir /s venv (Windows)

# Create new one
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Module Not Found
```bash
# Ensure venv is activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Port Already in Use
```bash
# Use different port
uvicorn app.main:app --port 3001

# Or find and kill process on port 3000
# Windows: netstat -ano | findstr :3000
# macOS/Linux: lsof -i :3000
```

### Database Issues
```bash
# Reset everything
rm dev.db
prisma migrate reset

# Regenerate client
prisma generate

# Retry migrations
prisma migrate dev
```

---

## API Testing Examples

### Login
```bash
curl -X POST http://localhost:3000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

### Get Current User
```bash
curl -X GET http://localhost:3000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Create Standup
```bash
curl -X POST http://localhost:3000/api/v1/standups \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "projectIds": ["project-id"],
    "completedYesterday": "Fixed bug in auth",
    "workingToday": "Testing new feature",
    "blockers": "Waiting for review",
    "hasBlocker": true
  }'
```

---

## Performance Tips

1. **Use indexes**: Database queries use indexed fields
2. **Pagination**: Always paginate large result sets
3. **Caching**: Consider Redis for session/cache
4. **Connection pooling**: Prisma handles this
5. **Monitoring**: Add logging for slow queries

---

## File Organization Rules

1. **Routes** go in `app/api/`
2. **Services** go in `app/services/`
3. **Schemas** go in `app/schemas.py`
4. **Tests** go in `tests/`
5. **Utils** go in `app/utils/`

---

## Useful Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Prisma Docs**: https://www.prisma.io/docs/
- **Pydantic Docs**: https://docs.pydantic.dev/
- **SQLite**: https://www.sqlite.org/
- **JWT**: https://jwt.io/

---

## Key Concepts

### Service Layer
Business logic lives here, separate from HTTP concerns.

### Dependency Injection
FastAPI dependencies provide auth and other cross-cutting concerns.

### Pydantic Schemas
Validate request/response data with type hints.

### Async/Await
All I/O is asynchronous for better performance.

### Prisma ORM
Type-safe database access with auto-generated client.

---

## Getting Help

1. Check `README.md` for detailed documentation
2. Read `IMPLEMENTATION_GUIDE.md` for architecture
3. Look at existing services for examples
4. Check test stubs for usage patterns
5. Review Prisma docs for database queries

---

**Happy coding! 🚀**

For detailed information, see README.md and IMPLEMENTATION_GUIDE.md
