"""
seed.py – Run once to insert sample data for testing.

Usage:
    cd backend
    python seed.py
"""
from database import init_db, SessionLocal
from database import Customer, Staff, QueueEntry, VoiceLog


def seed():
    init_db()
    db = SessionLocal()

    # Skip if data already exists
    if db.query(Staff).count() > 0:
        print("⚠️  Database already seeded. Skipping.")
        db.close()
        return

    # ── Sample staff ────────────────────────────────────────
    staff_members = [
        Staff(name="Rahul",   staff_type="barber",      current_status="free"),
        Staff(name="Priya",   staff_type="stylist",     current_status="free"),
        Staff(name="Amir",    staff_type="barber",      current_status="offline"),
        Staff(name="Sneha",   staff_type="receptionist",current_status="free"),
    ]
    db.add_all(staff_members)
    db.flush()

    # ── Sample customers ────────────────────────────────────
    customers = [
        Customer(name="Arjun",  music_preference="upbeat",       preferred_barber="Rahul"),
        Customer(name="Meera",  music_preference="relaxing",      preferred_barber="Priya"),
        Customer(name="Kabir",  music_preference="instrumental"),
    ]
    db.add_all(customers)
    db.flush()

    # ── Sample queue entry ──────────────────────────────────
    db.add(QueueEntry(
        customer_id=customers[0].id,
        assigned_staff_id=staff_members[0].id,
        status="waiting",
    ))

    # ── Sample voice log ────────────────────────────────────
    db.add(VoiceLog(message="Welcome back, Arjun."))
    db.add(VoiceLog(message="Rahul is now available."))

    db.commit()
    db.close()
    print("✅  Seed complete.")
    print("   Staff:     Rahul, Priya, Amir, Sneha")
    print("   Customers: Arjun, Meera, Kabir")
    print("   Queue:     Arjun → waiting (assigned to Rahul)")


if __name__ == "__main__":
    seed()
