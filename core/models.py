from django.db import models


# ---------- Cinema ----------

class Film(models.Model):
    STATUS = [("NOW", "Now Showing"), ("SOON", "Coming Soon")]
    title = models.CharField(max_length=200)
    description = models.TextField()
    genre = models.CharField(max_length=100)
    duration = models.PositiveIntegerField(help_text="Minutes")
    age_rating = models.CharField(max_length=10)
    language = models.CharField(max_length=50)
    poster = models.URLField(blank=True)
    status = models.CharField(max_length=4, choices=STATUS)
    release_date = models.DateField()
    title_arabic = models.CharField(max_length=200, blank=True)
    title_french = models.CharField(max_length=200, blank=True)
    description_arabic = models.TextField(blank=True)
    description_french = models.TextField(blank=True)

    class Meta:
        db_table = "Film"

    def __str__(self):
        return self.title


class Hall(models.Model):
    TYPES = [("STANDARD", "Standard"), ("IMMERSIVE", "Immersive")]
    name = models.CharField(max_length=50)
    hall_type = models.CharField(max_length=10, choices=TYPES)
    photo = models.URLField(blank=True)

    class Meta:
        db_table = "Hall"

    def __str__(self):
        return self.name


class Seat(models.Model):
    TYPES = [("STANDARD", "Standard"), ("PREMIUM", "Premium"), ("VIP", "VIP")]
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name="seats")
    row = models.CharField(max_length=2)
    number = models.PositiveIntegerField()
    seat_type = models.CharField(max_length=10, choices=TYPES)

    class Meta:
        db_table = "Seat"
        unique_together = [("hall", "row", "number")]

    def __str__(self):
        return f"{self.hall.name} {self.row}{self.number}"


class Price(models.Model):
    hall_type = models.CharField(max_length=10, choices=Hall.TYPES)
    seat_type = models.CharField(max_length=10, choices=Seat.TYPES)
    amount = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        db_table = "Price"
        unique_together = [("hall_type", "seat_type")]


class Showing(models.Model):
    STATUS = [("SCHEDULED", "Scheduled"), ("CANCELLED", "Cancelled")]
    film = models.ForeignKey(Film, on_delete=models.PROTECT, related_name="showings")
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name="showings")
    start_time = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS, default="SCHEDULED")

    class Meta:
        db_table = "Showing"


# ---------- Clients and bookings ----------

class Client(models.Model):
    LANGS = [("en", "English"), ("ar", "Arabic"), ("fr", "French")]
    phone_or_email = models.CharField(max_length=254, unique=True)
    language = models.CharField(max_length=2, choices=LANGS, default="en")
    loyalty_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "Client"

    def __str__(self):
        return self.phone_or_email


class Booking(models.Model):
    STATUS = [("HELD", "Held"), ("UNPAID", "Unpaid"), ("PAID", "Paid"), ("CANCELLED", "Cancelled")]
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="bookings")
    showing = models.ForeignKey(Showing, on_delete=models.PROTECT, related_name="bookings")
    status = models.CharField(max_length=10, choices=STATUS, default="HELD")
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Booking"


class Ticket(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="tickets")
    seat = models.ForeignKey(Seat, on_delete=models.PROTECT, related_name="tickets")
    qr_code = models.CharField(max_length=64, unique=True)
    used = models.BooleanField(default=False)
    free = models.BooleanField(default=False)

    class Meta:
        db_table = "Ticket"


# ---------- Staff ----------

class Staff(models.Model):
    ROLES = [
        ("ADMIN", "Administrator"),
        ("CASHIER", "Cashier"),
        ("CHECKER", "Ticket Checker"),
        ("PROJECTIONIST", "Projectionist"),
        ("CLEANER", "Cleaner"),
    ]
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)  # stored hashed, never plain text
    role = models.CharField(max_length=15, choices=ROLES)
    active = models.BooleanField(default=True)
    # For NFR7 (lock for 15 minutes after 5 failed logins)
    failed_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "Staff"

    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"


class Payment(models.Model):
    METHODS = [("CARD", "Card"), ("CASH", "Cash")]
    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name="payment")
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    method = models.CharField(max_length=4, choices=METHODS)
    gateway_transaction_id = models.CharField(max_length=64, blank=True)
    collected_by = models.ForeignKey(
        Staff, on_delete=models.PROTECT, null=True, blank=True, related_name="cash_payments"
    )  # cash only
    time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Payment"


class Shift(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="shifts")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        db_table = "Shift"


class TimesheetEntry(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="timesheet")
    check_in_time = models.DateTimeField()
    check_out_time = models.DateTimeField(null=True, blank=True)
    auto_check_out = models.BooleanField(default=False)

    class Meta:
        db_table = "TimesheetEntry"


class StaffRequest(models.Model):
    TYPES = [("DAY_OFF", "Day off"), ("AM", "AM"), ("PM", "PM")]
    STATUS = [("PENDING", "Pending"), ("APPROVED", "Approved"), ("REJECTED", "Rejected")]
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="requests")
    type = models.CharField(max_length=7, choices=TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=8, choices=STATUS, default="PENDING")

    class Meta:
        db_table = "StaffRequest"


# ---------- Client communication ----------

VISIBILITY = [("PUBLIC", "Public"), ("PRIVATE", "Private")]


class Feedback(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="feedback")
    film = models.ForeignKey(Film, on_delete=models.SET_NULL, null=True, blank=True)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    reply = models.TextField(blank=True)
    reply_visibility = models.CharField(max_length=7, choices=VISIBILITY, blank=True)

    class Meta:
        db_table = "Feedback"


class Recommendation(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="recommendations")
    text = models.TextField()
    reply = models.TextField(blank=True)
    reply_visibility = models.CharField(max_length=7, choices=VISIBILITY, blank=True)

    class Meta:
        db_table = "Recommendation"


class Poll(models.Model):
    STATUS = [("OPEN", "Open"), ("CLOSED", "Closed")]
    question = models.CharField(max_length=255)
    question_arabic = models.CharField(max_length=255, blank=True)
    question_french = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=6, choices=STATUS, default="OPEN")

    class Meta:
        db_table = "Poll"

    def __str__(self):
        return self.question


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    film = models.ForeignKey(Film, on_delete=models.CASCADE)

    class Meta:
        db_table = "PollOption"


class Vote(models.Model):
    option = models.ForeignKey(PollOption, on_delete=models.CASCADE, related_name="votes")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="votes")

    class Meta:
        db_table = "Vote"


class PrivateReservation(models.Model):
    STATUS = [
        ("NEW", "New"),
        ("DISCUSSION", "In discussion"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="private_reservations")
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, null=True, blank=True)  # set on approval
    hall_type = models.CharField(max_length=10, choices=Hall.TYPES)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    guests = models.PositiveIntegerField()
    purpose = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS, default="NEW")

    class Meta:
        db_table = "PrivateReservation"


class Message(models.Model):
    SENDERS = [("CLIENT", "Client"), ("ADMIN", "Administrator")]
    reservation = models.ForeignKey(PrivateReservation, on_delete=models.CASCADE, related_name="messages")
    sender = models.CharField(max_length=6, choices=SENDERS)
    text = models.TextField()
    time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Message"