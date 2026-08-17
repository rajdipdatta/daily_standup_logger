"""Seed script to populate the database with test users."""

import sqlite3
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import bcrypt

# Database path must match backend runtime (SQLiteClient default: prisma/dev.db)
DB_PATH = Path(__file__).parent / "prisma" / "dev.db"


def seed_database():
    """Populate the database with test users."""
    print(f"Using database: {DB_PATH.resolve()}")
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Hash passwords using bcrypt directly
    default_password_hash = bcrypt.hashpw("password".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    admin_password_hash = bcrypt.hashpw("nopass".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Test users — must match the mock store seed data in src/lib/mock-store.ts
    test_users = [
        {
            "id": "u-admin",
            "fullName": "Ada Admin",
            "email": "admin@dsl.app",
            "passwordHash": admin_password_hash,
            "roles": json.dumps(["admin", "pm", "developer"]),
            "isActive": True,
            "lastLoginAt": None,
        },
        {
            "id": "u-pm",
            "fullName": "Priya Manager",
            "email": "priya@dsl.app",
            "passwordHash": default_password_hash,
            "roles": json.dumps(["pm"]),
            "isActive": True,
            "lastLoginAt": None,
        },
        {
            "id": "u-dev1",
            "fullName": "Devon Carter",
            "email": "devon@dsl.app",
            "passwordHash": default_password_hash,
            "roles": json.dumps(["developer"]),
            "isActive": True,
            "lastLoginAt": None,
        },
        {
            "id": "u-dev2",
            "fullName": "Maya Lin",
            "email": "maya@dsl.app",
            "passwordHash": default_password_hash,
            "roles": json.dumps(["developer"]),
            "isActive": True,
            "lastLoginAt": None,
        },
        {
            "id": "u-dev3",
            "fullName": "Sam Patel",
            "email": "sam@dsl.app",
            "passwordHash": default_password_hash,
            "roles": json.dumps(["developer"]),
            "isActive": True,
            "lastLoginAt": None,
        },
        {
            "id": "u-dev4",
            "fullName": "Riley Wong",
            "email": "riley@dsl.app",
            "passwordHash": default_password_hash,
            "roles": json.dumps(["developer"]),
            "isActive": False,
            "lastLoginAt": None,
        },
    ]
    
    # Check if users already exist
    cursor.execute('SELECT COUNT(*) FROM "users"')
    count = cursor.fetchone()[0]
    
    if count > 0:
        print(f"✓ Database already has {count} users. Clearing and reseeding...")
        cursor.execute('DELETE FROM "users"')
        conn.commit()
    
    # Insert test users
    now = datetime.now(timezone.utc).isoformat()
    for user in test_users:
        try:
            cursor.execute(
                '''INSERT INTO "users" 
                   ("id", "fullName", "email", "passwordHash", "roles", "isActive", "lastLoginAt", "createdAt", "updatedAt")
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    user["id"],
                    user["fullName"],
                    user["email"],
                    user["passwordHash"],
                    user["roles"],
                    user["isActive"],
                    user["lastLoginAt"],
                    now,
                    now,
                )
            )
            print(f"✓ Created user: {user['email']}")
        except sqlite3.IntegrityError as e:
            print(f"⚠ User {user['email']} already exists: {e}")
    
    conn.commit()
    
    # Create test projects
    print("\n✓ Creating projects...")
    projects = [
        {
            "id": "p-e2e",
            "name": "E2E Assigned 573ca4",
            "description": "End-to-end testing project",
            "pmUserId": "u-admin",  # John Adam (admin) is PM
        },
    ]
    
    for project in projects:
        try:
            cursor.execute(
                '''INSERT INTO "projects" ("id", "name", "description", "pmUserId", "createdAt", "updatedAt")
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (project["id"], project["name"], project["description"], project["pmUserId"], now, now)
            )
            print(f"✓ Created project: {project['name']}")
        except sqlite3.IntegrityError:
            print(f"⚠ Project {project['name']} already exists")
    
    # Add project members
    print("\n✓ Adding project members...")
    members = [
        ("p-e2e", "u-dev1"),  # Devon Carter
        ("p-e2e", "u-dev2"),  # Maya Lin
    ]
    
    for project_id, user_id in members:
        try:
            # Generate a simple ID
            member_id = f"{project_id}-{user_id}"
            cursor.execute(
                '''INSERT INTO "project_members" ("id", "userId", "projectId", "joinedAt")
                   VALUES (?, ?, ?, ?)''',
                (member_id, user_id, project_id, now)
            )
            print(f"✓ Added member {user_id} to {project_id}")
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                print(f"⚠ Member already added to project")
            else:
                raise
    
    # Create test standups for today
    print("\n✓ Creating test standups...")
    today = datetime.now(timezone.utc)
    edit_window_expires = (today + timedelta(hours=2)).isoformat()
    
    standups = [
        {
            "id": "s-dev1-today",
            "userId": "u-dev1",  # Devon Carter
            "projectId": "p-e2e",
            "completedYesterday": "testing the issue",
            "workingToday": "notes to be shown for the standup log",
            "blockers": None,
            "hasBlocker": False,
            "blockerResolved": False,
            "blockerAcknowledged": False,
            "submittedAt": today.isoformat(),
            "editWindowExpiresAt": edit_window_expires,
        },
    ]
    
    for standup in standups:
        try:
            cursor.execute(
                '''INSERT INTO "standups" 
                   ("id", "userId", "projectId", "completedYesterday", "workingToday", "blockers",
                    "hasBlocker", "blockerResolved", "blockerAcknowledged", "submittedAt", "editWindowExpiresAt",
                    "createdAt", "updatedAt")
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    standup["id"],
                    standup["userId"],
                    standup["projectId"],
                    standup["completedYesterday"],
                    standup["workingToday"],
                    standup["blockers"],
                    standup["hasBlocker"],
                    standup["blockerResolved"],
                    standup["blockerAcknowledged"],
                    standup["submittedAt"],
                    standup["editWindowExpiresAt"],
                    now,
                    now,
                )
            )
            print(f"✓ Created standup: {standup['id']}")
        except sqlite3.IntegrityError as e:
            print(f"⚠ Standup {standup['id']} already exists: {e}")
    
    conn.commit()
    conn.close()
    print("\n✓ Database seeding complete!")


if __name__ == "__main__":
    seed_database()

