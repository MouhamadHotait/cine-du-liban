import os
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from core.models import (
    Booking, Client, Feedback, Film, Hall, Message, Payment, Poll, PollOption,
    Price, PrivateReservation, Recommendation, Seat, Shift, Showing, Staff,
    StaffRequest, Ticket, TimesheetEntry, Vote,
)

FILMS = [
    # title, ar, fr, genre, minutes, age, language, status, desc_en, desc_ar, desc_fr
    ("The Cedar Road", "طريق الأرز", "La Route des Cèdres", "Drama", 120, "PG", "Arabic", "NOW",
     "A family drives across Lebanon to bring their grandfather home to his village in the mountains.",
     "عائلة تعبر لبنان لتعيد جدّها إلى قريته في الجبل.",
     "Une famille traverse le Liban pour ramener son grand-père dans son village de montagne."),
    ("Beirut Nights", "ليالي بيروت", "Nuits de Beyrouth", "Comedy", 105, "PG-13", "Arabic", "NOW",
     "Three friends chase one last dream through a single night in Beirut.",
     "ثلاثة أصدقاء يلاحقون حلمًا أخيرًا خلال ليلة واحدة في بيروت.",
     "Trois amis poursuivent un dernier rêve le temps d'une nuit à Beyrouth."),
    ("Old Harbor", "المرفأ القديم", "Le Vieux Port", "Thriller", 95, "PG-13", "Arabic", "NOW",
     "A fisherman discovers a secret hidden beneath the old harbor of Tyre.",
     "صيّاد يكتشف سرًّا مخبّأً تحت مرفأ صور القديم.",
     "Un pêcheur découvre un secret caché sous le vieux port de Tyr."),
    ("Desert Wind", "ريح الصحراء", "Vent du Désert", "Action", 110, "PG-13", "English", "NOW",
     "A pilot stranded in the desert must survive the storm of the century.",
     "طيّار عالق في الصحراء عليه أن ينجو من عاصفة القرن.",
     "Un pilote échoué dans le désert doit survivre à la tempête du siècle."),
    ("Mountain of Light", "جبل النور", "La Montagne de Lumière", "Drama", 115, "PG", "French", "SOON",
     "A young astronomer builds an observatory on the highest peak of Mount Lebanon.",
     "عالمة فلك شابة تبني مرصدًا على أعلى قمة في جبل لبنان.",
     "Une jeune astronome construit un observatoire sur le plus haut sommet du Mont-Liban."),
    ("The Seventh Wave", "الموجة السابعة", "La Septième Vague", "Drama", 100, "PG", "Arabic", "SOON",
     "A surfer in Batroun waits for the perfect wave that changes everything.",
     "راكب أمواج في البترون ينتظر الموجة المثالية التي ستغيّر كل شيء.",
     "Un surfeur de Batroun attend la vague parfaite qui va tout changer."),
]

HALLS = [("Hall 1", "STANDARD"), ("Hall 2", "STANDARD"), ("Hall 3", "IMMERSIVE"), ("Hall 4", "IMMERSIVE")]

# Rows A–E Standard, F–G Premium, H VIP; 10 seats per row
ROW_TYPES = {"A": "STANDARD", "B": "STANDARD", "C": "STANDARD", "D": "STANDARD", "E": "STANDARD",
             "F": "PREMIUM", "G": "PREMIUM", "H": "VIP"}

PRICES = {
    ("STANDARD", "STANDARD"): "8", ("STANDARD", "PREMIUM"): "12", ("STANDARD", "VIP"): "15",
    ("IMMERSIVE", "STANDARD"): "14", ("IMMERSIVE", "PREMIUM"): "18", ("IMMERSIVE", "VIP"): "22",
}

# Daily schedule: hall name -> (film title, list of start times). Gaps respect the 20-minute buffer.
SCHEDULE = {
    "Hall 1": ("The Cedar Road", [time(16, 0), time(19, 0)]),
    "Hall 2": ("Beirut Nights", [time(17, 0), time(20, 0)]),
    "Hall 3": ("Old Harbor", [time(15, 0), time(18, 0), time(21, 0)]),
    "Hall 4": ("Desert Wind", [time(16, 30), time(19, 30)]),
}

STAFF = [
    # name, username, role, phone, email
    ("Cinema Administrator", "admin", "ADMIN", "+961 1 000 000", "admin@cinedulibann.test"),
    ("Karim Haddad", "karim", "CASHIER", "+961 3 111 111", "karim@cinedulibann.test"),
    ("Lara Khoury", "lara", "CASHIER", "+961 3 222 222", "lara@cinedulibann.test"),
    ("Nour Saleh", "nour", "CHECKER", "+961 3 333 333", "nour@cinedulibann.test"),
    ("Tarek Mansour", "tarek", "PROJECTIONIST", "+961 3 444 444", "tarek@cinedulibann.test"),
    ("Maya Fares", "maya", "CLEANER", "+961 3 555 555", "maya@cinedulibann.test"),
]


class Command(BaseCommand):
    help = "Delete ALL cinema data and load clean demo data."

    def add_arguments(self, parser):
        parser.add_argument("--yes", action="store_true", help="Confirm deleting all data.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not options["yes"]:
            raise CommandError("This deletes ALL data. Run again with --yes to confirm.")
        password = os.environ.get("DEMO_STAFF_PASSWORD")
        if not password:
            raise CommandError("Set DEMO_STAFF_PASSWORD in .env first.")

        self.wipe()
        films = self.create_films()
        halls = self.create_halls_and_seats()
        self.create_prices()
        self.create_showings(films, halls)
        staff = self.create_staff(password)
        self.create_shifts(staff)
        self.create_poll(films)
        self.stdout.write(self.style.SUCCESS("Demo data loaded."))

    def wipe(self):
        for model in [Message, PrivateReservation, Vote, PollOption, Poll, Recommendation,
                      Feedback, StaffRequest, TimesheetEntry, Shift, Payment, Ticket, Booking,
                      Client, Showing, Price, Seat, Hall, Film, Staff]:
            model.objects.all().delete()
        Session.objects.all().delete()

    def create_films(self):
        films = {}
        today = timezone.localdate()
        for (title, ar, fr, genre, minutes, age, lang, status, d_en, d_ar, d_fr) in FILMS:
            films[title] = Film.objects.create(
                title=title, title_arabic=ar, title_french=fr,
                description=d_en, description_arabic=d_ar, description_french=d_fr,
                genre=genre, duration=minutes, age_rating=age, language=lang, status=status,
                release_date=today - timedelta(days=10) if status == "NOW" else today + timedelta(days=30),
            )
        return films

    def create_halls_and_seats(self):
        halls = {}
        for name, hall_type in HALLS:
            hall = Hall.objects.create(name=name, hall_type=hall_type)
            Seat.objects.bulk_create([
                Seat(hall=hall, row=row, number=n, seat_type=seat_type)
                for row, seat_type in ROW_TYPES.items()
                for n in range(1, 11)
            ])
            halls[name] = hall
        return halls

    def create_prices(self):
        for (hall_type, seat_type), amount in PRICES.items():
            Price.objects.create(hall_type=hall_type, seat_type=seat_type, amount=Decimal(amount))

    def create_showings(self, films, halls):
        now = timezone.localtime()
        tz = timezone.get_current_timezone()
        for day in range(7):
            date = now.date() + timedelta(days=day)
            for hall_name, (film_title, starts) in SCHEDULE.items():
                for start in starts:
                    start_dt = datetime.combine(date, start, tzinfo=tz)
                    if start_dt > now:
                        Showing.objects.create(film=films[film_title], hall=halls[hall_name], start_time=start_dt)

    def create_staff(self, password):
        hashed = make_password(password)
        return [
            Staff.objects.create(name=name, username=username, role=role, phone=phone,
                                 email=email, password=hashed)
            for name, username, role, phone, email in STAFF
        ]

    def create_shifts(self, staff):
        today = timezone.localdate()
        for member in staff:
            if member.role == "ADMIN":
                continue
            for day in range(3):
                Shift.objects.create(staff=member, date=today + timedelta(days=day),
                                     start_time=time(14, 0), end_time=time(23, 0))

    def create_poll(self, films):
        poll = Poll.objects.create(
            question="Which film should we show next?",
            question_arabic="أي فيلم نعرض في المرة القادمة؟",
            question_french="Quel film devrions-nous projeter ensuite ?",
        )
        for title in ["Mountain of Light", "The Seventh Wave", "Desert Wind"]:
            PollOption.objects.create(poll=poll, film=films[title])