import logging
from datetime import date, timedelta
from database import db
from models import User, Trek, TrekSlot, Booking, StaffAssignment

logger = logging.getLogger('trekmate.seed')

def seed_database():
    """
    Programmatically seeds the database with initial accounts, treks, slots,
    staff assignments, and initial bookings if the database is unpopulated.
    """
    # 1. Seed Users if none exist
    if User.query.count() == 0:
        logger.info("Seeding initial users (Admin, Staff, Trekker)...")

        admin = User(
            username='admin',
            email='admin@trekmate.in',
            full_name='TrekMate Administrator',
            phone='+91 98765 43210',
            role='admin'
        )
        admin.set_password('Admin@123')

        staff = User(
            username='guide_ramesh',
            email='staff@trekmate.in',
            full_name='Ramesh Sharma (Senior Guide)',
            phone='+91 98111 22334',
            role='staff'
        )
        staff.set_password('Staff@123')

        trekker = User(
            username='ananya_t',
            email='trekker@trekmate.in',
            full_name='Ananya Tiwari',
            phone='+91 98450 12345',
            role='trekker'
        )
        trekker.set_password('Trekker@123')

        db.session.add_all([admin, staff, trekker])
        db.session.commit()
        logger.info("Users seeded: Admin (admin@trekmate.in), Staff (staff@trekmate.in), Trekker (trekker@trekmate.in)")

    # 2. Seed Treks if none exist
    if Trek.query.count() == 0:
        logger.info("Seeding initial Himalayan treks catalog...")

        sample_treks = [
            Trek(
                title="Hampta Pass & Chandratal",
                location="Manali, Himachal Pradesh",
                difficulty="Moderate",
                duration_days=5,
                price=9500.0,
                max_participants=15,
                image_url="/images/pass.jpg",
                description="Cross the dramatic Pir Panjal range from lush green Kullu valleys into the arid stark moonscapes of Spiti, culminating at the sapphire Chandratal Lake.",
                is_active=True
            ),
            Trek(
                title="Kedarkantha Winter Summit",
                location="Sankri, Uttarakhand",
                difficulty="Easy",
                duration_days=6,
                price=8200.0,
                max_participants=16,
                image_url="/images/ridge.jpg",
                description="The quintessential Himalayan winter snow trek, known for fairy-tale pine clearings, frozen Juda-ka-Talab, and breathtaking 360-degree peak panoramas.",
                is_active=True
            ),
            Trek(
                title="Valley of Flowers UNESCO Trail",
                location="Govindghat, Uttarakhand",
                difficulty="Easy",
                duration_days=6,
                price=9800.0,
                max_participants=14,
                image_url="/images/valley.jpg",
                description="Walk through a vibrant botanical wonderland boasting over 500 endemic alpine blossom species framed by soaring snow-draped Himalayan peaks.",
                is_active=True
            ),
            Trek(
                title="Roopkund Alpine Mystery Lake",
                location="Lohajung, Uttarakhand",
                difficulty="Challenging",
                duration_days=8,
                price=14500.0,
                max_participants=12,
                image_url="/images/lakes.jpg",
                description="A high-altitude glacial expedition through expansive Bedni Bugyal alpine meadows directly under the watchful ramparts of Trishul and Nanda Ghunti.",
                is_active=True
            ),
            Trek(
                title="Har Ki Dun Ancient Valley",
                location="Sankri, Uttarakhand",
                difficulty="Moderate",
                duration_days=7,
                price=11200.0,
                max_participants=15,
                image_url="/images/himalaya.jpg",
                description="Journey through timeless Garhwal villages, ancient deodar woodlands, and the cradle-shaped glacial amphitheater beneath Swargarohini peak.",
                is_active=True
            ),
            Trek(
                title="Brahmatal Winter Ridge Trail",
                location="Kathgodam, Uttarakhand",
                difficulty="Moderate",
                duration_days=6,
                price=8900.0,
                max_participants=15,
                image_url="/images/ghats.jpg",
                description="Spectacular ridge walking with unparalleled close-up vantage points of Mt. Trishul and Nanda Ghunti reflecting on the tranquil frozen Brahmatal lake.",
                is_active=True
            )
        ]

        db.session.add_all(sample_treks)
        db.session.commit()
        logger.info(f"Seeded {len(sample_treks)} Himalayan treks.")

        # 3. Seed Departure Slots for each trek
        today = date.today()
        treks = Trek.query.all()
        for i, trek in enumerate(treks):
            slot1_start = today + timedelta(days=14 + (i * 3))
            slot1_end = slot1_start + timedelta(days=trek.duration_days)

            slot2_start = today + timedelta(days=35 + (i * 3))
            slot2_end = slot2_start + timedelta(days=trek.duration_days)

            slot1 = TrekSlot(
                trek_id=trek.id,
                start_date=slot1_start,
                end_date=slot1_end,
                max_capacity=trek.max_participants,
                booked_count=0,
                status='available'
            )
            slot2 = TrekSlot(
                trek_id=trek.id,
                start_date=slot2_start,
                end_date=slot2_end,
                max_capacity=trek.max_participants,
                booked_count=0,
                status='available'
            )
            db.session.add_all([slot1, slot2])

        db.session.commit()
        logger.info("Seeded upcoming departure slots for all treks.")

        # 4. Seed Staff Assignment & Initial Booking
        staff_user = User.query.filter_by(role='staff').first()
        trekker_user = User.query.filter_by(role='trekker').first()
        first_slot = TrekSlot.query.first()

        if staff_user and first_slot:
            assignment = StaffAssignment(
                staff_id=staff_user.id,
                slot_id=first_slot.id,
                role='Lead Guide'
            )
            db.session.add(assignment)

        if trekker_user and first_slot:
            first_slot.booked_count = 2
            booking = Booking(
                user_id=trekker_user.id,
                slot_id=first_slot.id,
                num_trekkers=2,
                total_price=first_slot.trek.price * 2,
                status='confirmed',
                special_requests='Vegetarian meals requested.'
            )
            db.session.add(booking)

        db.session.commit()
        logger.info("Initial staff assignment and confirmed booking seeded successfully.")
