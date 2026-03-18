import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app.models.user import User, UserRole
from app.models.ticket import Ticket, TicketStatus, Priority
from app.database import Base
import bcrypt

# Create all tables if they don't exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # ── Create Admin ──────────────────────────────────────────────────────────
    admin = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin:
        hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
        admin = User(
            email="admin@example.com",
            username="admin",
            hashed_password=hashed,
            role=UserRole.admin,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print("✓ Admin user created")
    else:
        print("- Admin user already exists")

    # ── Create Support Agent ──────────────────────────────────────────────────
    agent = db.query(User).filter(User.email == "agent@example.com").first()
    if not agent:
        hashed = bcrypt.hashpw("agent123".encode(), bcrypt.gensalt()).decode()
        agent = User(
            email="agent@example.com",
            username="agent1",
            hashed_password=hashed,
            role=UserRole.support_agent,
            is_active=True,
        )
        db.add(agent)
        db.commit()
        db.refresh(agent)
        print("✓ Support agent created")
    else:
        print("- Support agent already exists")

    # ── Create Viewer ─────────────────────────────────────────────────────────
    viewer = db.query(User).filter(User.email == "viewer@example.com").first()
    if not viewer:
        hashed = bcrypt.hashpw("viewer123".encode(), bcrypt.gensalt()).decode()
        viewer = User(
            email="viewer@example.com",
            username="viewer1",
            hashed_password=hashed,
            role=UserRole.viewer,
            is_active=True,
        )
        db.add(viewer)
        db.commit()
        db.refresh(viewer)
        print("✓ Viewer user created")
    else:
        print("- Viewer user already exists")

    # ── Create Sample Tickets ─────────────────────────────────────────────────
    ticket_count = db.query(Ticket).count()
    if ticket_count == 0:
        tickets = [
            Ticket(
                title="Login page not loading",
                description="Users are reporting the login page returns a 500 error.",
                status=TicketStatus.open,
                priority=Priority.high,
                created_by=admin.id,
                assigned_to=agent.id,
            ),
            Ticket(
                title="Reset password email not sending",
                description="Password reset emails are not being delivered.",
                status=TicketStatus.in_progress,
                priority=Priority.high,
                created_by=viewer.id,
                assigned_to=agent.id,
            ),
            Ticket(
                title="Dashboard loads slowly",
                description="The analytics dashboard takes over 10 seconds to load.",
                status=TicketStatus.open,
                priority=Priority.medium,
                created_by=viewer.id,
                assigned_to=None,
            ),
            Ticket(
                title="Update user profile UI",
                description="The profile page needs a redesign per new requirements.",
                status=TicketStatus.resolved,
                priority=Priority.low,
                created_by=admin.id,
                assigned_to=agent.id,
            ),
            Ticket(
                title="Export to CSV broken",
                description="Clicking export downloads an empty file.",
                status=TicketStatus.open,
                priority=Priority.medium,
                created_by=viewer.id,
                assigned_to=None,
            ),
        ]
        for t in tickets:
            db.add(t)
        db.commit()
        print(f"✓ {len(tickets)} sample tickets created")
    else:
        print(f"- Tickets already exist ({ticket_count} found)")

    print("\n──────────────────────────────────────")
    print("Seed complete. Login credentials:")
    print("──────────────────────────────────────")
    print("Admin:   admin@example.com  / admin123")
    print("Agent:   agent@example.com  / agent123")
    print("Viewer:  viewer@example.com / viewer123")
    print("──────────────────────────────────────")

except Exception as e:
    print(f"Error during seeding: {e}")
    db.rollback()
finally:
    db.close()