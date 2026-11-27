from datetime import datetime, timezone, date
from werkzeug.security import generate_password_hash, check_password_hash
from database import db

def utc_now():
    return datetime.now(timezone.utc)


class User(db.Model):
    """
    User model representing registered trekkers, expedition staff/guides, and administrators.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='trekker')  # 'admin', 'staff', 'trekker'
    full_name = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    # Relationships
    bookings = db.relationship('Booking', backref='user', lazy=True, cascade='all, delete-orphan')
    staff_assignments = db.relationship('StaffAssignment', backref='staff', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and store the password securely."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'full_name': self.full_name or self.username,
            'phone': self.phone or '',
            'is_active': self.is_active if self.is_active is not None else True,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Trek(db.Model):
    """
    Trek catalog model representing mountain trails and expeditions.
    """
    __tablename__ = 'treks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(50), nullable=False, default='Moderate')  # 'Easy', 'Moderate', 'Challenging'
    duration_days = db.Column(db.Integer, nullable=False, default=4)
    price = db.Column(db.Float, nullable=False, default=0.0)
    max_participants = db.Column(db.Integer, nullable=False, default=15)
    image_url = db.Column(db.String(300), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    # Relationships
    slots = db.relationship('TrekSlot', backref='trek', lazy=True, cascade='all, delete-orphan', order_by='TrekSlot.start_date')

    def to_dict(self, include_slots=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description or '',
            'location': self.location,
            'difficulty': self.difficulty,
            'duration_days': self.duration_days,
            'price': self.price,
            'max_participants': self.max_participants,
            'image_url': self.image_url or '',
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_slots:
            data['slots'] = [s.to_dict() for s in self.slots if s.status != 'cancelled']
        return data


class TrekSlot(db.Model):
    """
    TrekSlot model representing specific departure batches and seat availability.
    """
    __tablename__ = 'trek_slots'

    id = db.Column(db.Integer, primary_key=True)
    trek_id = db.Column(db.Integer, db.ForeignKey('treks.id', ondelete='CASCADE'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False, default=15)
    booked_count = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(30), nullable=False, default='available')  # 'available', 'full', 'completed', 'cancelled'
    created_at = db.Column(db.DateTime, default=utc_now)

    # Relationships
    bookings = db.relationship('Booking', backref='slot', lazy=True, cascade='all, delete-orphan')
    staff_assignments = db.relationship('StaffAssignment', backref='slot', lazy=True, cascade='all, delete-orphan')

    @property
    def available_seats(self):
        return max(0, self.max_capacity - self.booked_count)

    def to_dict(self):
        return {
            'id': self.id,
            'trek_id': self.trek_id,
            'trek_title': self.trek.title if self.trek else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'max_capacity': self.max_capacity,
            'booked_count': self.booked_count,
            'available_seats': self.available_seats,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Booking(db.Model):
    """
    Booking model linking a trekker to a specific departure slot.
    """
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('trek_slots.id', ondelete='CASCADE'), nullable=False)
    num_trekkers = db.Column(db.Integer, nullable=False, default=1)
    total_price = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(30), nullable=False, default='confirmed')  # 'confirmed', 'cancelled'
    special_requests = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.full_name or self.user.username if self.user else None,
            'user_email': self.user.email if self.user else None,
            'user_phone': self.user.phone if self.user else None,
            'slot_id': self.slot_id,
            'trek_id': self.slot.trek_id if self.slot else None,
            'trek_title': self.slot.trek.title if (self.slot and self.slot.trek) else 'Trail Expedition',
            'trek_location': self.slot.trek.location if (self.slot and self.slot.trek) else '',
            'start_date': self.slot.start_date.isoformat() if self.slot else None,
            'end_date': self.slot.end_date.isoformat() if self.slot else None,
            'num_trekkers': self.num_trekkers,
            'total_price': self.total_price,
            'status': self.status,
            'special_requests': self.special_requests or '',
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class StaffAssignment(db.Model):
    """
    StaffAssignment model linking a guide/medic to a specific trek slot.
    """
    __tablename__ = 'staff_assignments'

    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('trek_slots.id', ondelete='CASCADE'), nullable=False)
    role = db.Column(db.String(50), nullable=False, default='Lead Guide')  # 'Lead Guide', 'Assistant Guide', 'Camp Medic'
    assigned_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'staff_name': self.staff.full_name or self.staff.username if self.staff else None,
            'staff_email': self.staff.email if self.staff else None,
            'slot_id': self.slot_id,
            'trek_title': self.slot.trek.title if (self.slot and self.slot.trek) else None,
            'start_date': self.slot.start_date.isoformat() if self.slot else None,
            'end_date': self.slot.end_date.isoformat() if self.slot else None,
            'slot_status': self.slot.status if self.slot else None,
            'role': self.role,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None
        }
