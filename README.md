# Ciné du Liban

**Ciné du Liban** is a web system for managing a cinema in Lebanon. Clients book seats online in English, Arabic or French. The administrator runs films, schedules, prices and staff. Staff members check in, collect cash and scan tickets.

It was built for **CSC490 – Software Engineering** (Lebanese American University, Fall 2026) as Phase IV of the project, from the design in our Phase III document.

🌐 **Live website:** https://cine-du-liban.vercel.app

| Portal | Address | Who uses it |
|---|---|---|
| Client Portal | `/` | Anyone. No account needed: clients verify their email or phone with a one-time code |
| Administration Portal | `/administration/` | The administrator |
| Staff Portal | `/staff/` | Cashiers, ticket checkers, projectionists and cleaners |

Staff and the administrator log in at `/login/` (the **Staff login** button on the website).

---

## Features

### Client Portal (English · العربية · Français)
- **Films:** Now Showing and Coming Soon, film pages with description, rating, reviews and showtimes for the next 7 days.
- **Booking:** a seat map with Standard, Premium and VIP seats and live prices. Selected seats are **held for 10 minutes**, and a seat can never be sold twice.
- **Verification:** a 6-digit code by email, valid for 5 minutes with 3 attempts. Clients stay verified until they close the browser.
- **Payment:** by card through the payment gateway, or **pay cash at the cinema**. Unpaid cash reservations are cancelled 20 minutes before the showtime.
- **Tickets:** a ticket page and an email with one **QR code per seat**.
- **Loyalty:** after 5 paid tickets, the next Standard seat in a Standard hall is free.
- **Polls:** vote for which film the cinema shows next.
- **Private hall:** request a hall for a private event, then chat with the cinema about it.
- **Feedback:** review a film or the cinema, send recommendations, and read the cinema's replies in **My Replies**.
- Full **right-to-left** layout in Arabic, and responsive on phones.

### Administration Portal
- **Films:** add, edit and remove films, with titles and descriptions in 3 languages.
- **Scheduling:** free time slots per hall, overlap checks with a 20-minute cleaning buffer, and cancelling a showing. Cancelling refunds card payments and emails ticket holders.
- **Prices:** per hall type and seat type.
- **Staff:** accounts, roles, shifts, who is working now, day-off requests, and correcting automatic check-outs.
- **Private halls:** reply to requests, then approve them in a free hall or reject them.
- **Client messages:** reply to reviews and recommendations, publicly or privately.
- **Polls:** create, follow results, close.
- **Reports:** revenue, tickets sold and occupancy per film; cash collected per cashier per shift.
- The session ends after 30 minutes without activity.

### Staff Portal
- **Check-in and check-out.** Staff are checked out automatically one hour after their shift ends. Logging out also checks them out.
- **Hours worked**, and requests for a day off, a morning or an afternoon.
- **Cashier:** find a cash reservation by ticket number or phone/email and mark it as paid.
- **Ticket checker:** scan QR codes with the phone camera → *Valid / Already used / Wrong showing / Unpaid / Cancelled*.
- **Projectionist and cleaner:** the day's schedule per hall.

### Security
- Staff passwords are stored **hashed**, never in plain text. There is no self-registration: the administrator creates every account.
- An account is **locked for 15 minutes after 5 failed logins**.
- Each role sees only its own pages.
- Portal pages are never cached, so after logging out the Back button can't show them again.
- Card numbers are checked but **never stored**.

---

## Technology

| | |
|---|---|
| Language / framework | Python 3.14, Django 5.2 |
| Database | TiDB Cloud (MySQL-compatible, online) through PyMySQL |
| Hosting | Vercel (deploys automatically from `main`) |
| Email | Brevo |
| QR codes | segno (generated) · html5-qrcode (scanning in the browser) |
| Static files | WhiteNoise |
| Payment | **CedarPay Sandbox**: a simulated gateway (see below) |

**Total cost: $0.** Every service runs on its free plan.

### Project structure
```
config/        settings and main URLs
core/          shared parts: database models, login and roles, OTP, booking and holds,
               payments and loyalty, tickets and QR codes, email, translations (i18n.py)
client/        Client Portal pages
adminportal/   Administration Portal pages
staff/         Staff Portal pages
templates/     HTML pages, one folder per portal, plus emails
static/        CSS and images
```

---

## Running it yourself

You need Python 3.14 and a MySQL-compatible database. We used a free TiDB Cloud cluster.

```bash
git clone https://github.com/MouhamadHotait/cine-du-liban.git
cd cine-du-liban
pip install -r requirements.txt
```

Create a file named **`.env`** next to `manage.py`. It holds passwords, so it is in `.gitignore` and must **never** be committed:

```
DJANGO_SECRET_KEY=   any long random text
DJANGO_DEBUG=        True on your computer, False online
DB_NAME=             cinema
DB_HOST=             your database host
DB_PORT=             4000
DB_USER=             your database user
DB_PASSWORD=         your database password
DEMO_STAFF_PASSWORD= password given to the demo staff accounts
BREVO_API_KEY=       optional: without it, emails are printed in the terminal
EMAIL_SENDER=        the sender address verified in Brevo
```

Then:
```bash
python manage.py migrate            # creates the tables (new database only)
python manage.py reset_demo --yes   # loads demo films, halls, seats, showings and staff
python manage.py runserver
```
Open http://localhost:8000.

> ⚠️ `reset_demo` **deletes all data** (bookings, messages, accounts) before loading the demo data. Never run it on a database other people are using.

### Online (Vercel)
The project is connected to Vercel, which deploys every push to `main` automatically. Every pull request also gets its own preview link. The same `.env` keys are set in Vercel → Settings → Environment Variables, with `DJANGO_DEBUG=False` and a separate secret key.

---

## Using the demo

**Staff accounts** (log in at `/login/`). The password is the `DEMO_STAFF_PASSWORD` value. It isn't published here; ask the team.

| Username | Role |
|---|---|
| `admin` | Administrator |
| `karim`, `lara` | Cashiers |
| `nour` | Ticket checker |
| `tarek` | Projectionist |
| `maya` | Cleaner |

**Test cards** on the CedarPay Sandbox (any future expiry date, any 3-digit code):

| Card number | Result |
|---|---|
| `4242 4242 4242 4242` | Approved |
| `4000 0000 0000 0002` | Declined |

**A full booking:** choose a film → a showtime → seats → verify your email with the code → pay by card, or choose cash. You get the ticket page and an email with QR codes. Log in as `nour` and scan a QR code: *Valid*. Scan it again: *Already used*.

**Cash:** book with "Pay cash at the cinema" → log in as `karim` → **Check in** → **Cash collection** → search for the ticket number → **Mark as paid**. The payment then appears in the administrator's **Reports**.

---

## Notes and limitations
- **Payment gateway:** real gateways (Stripe, PayPal) don't accept merchants in Lebanon. CedarPay Sandbox follows the gateway interface from our design (amount + order reference in, approved/declined + transaction ID out, refunds) and can be replaced by a real gateway in `core/payments.py`.
- **SMS:** there is no free SMS service, so for phone numbers the verification code is shown on screen (demo mode). Emails are real.
- **Posters** are image links (URLs), not uploads.
- **No background jobs** on Vercel: expired seat holds, late cash reservations and automatic check-outs are handled every time the related pages are opened.
- **Performance:** the server runs in the same region as the database and reuses connections. This brought page loads from about 1.8 s to about 0.3 s.

---

## Team

| Member | Work |
|---|---|
| **Reina Al Masri** | Client: film pages, feedback and recommendations, My Replies, Arabic and French review |
| **Mouhamad Hotait** (team lead) | Shared core: database, login and roles, OTP, booking and seat holds, payments and refunds, loyalty, tickets and QR codes, email, translations, design and layout, deployment; Staff Portal; code review and merging |
| **Omar Jaffala** | Administration: films, scheduling, ticket prices, polls |
| **Ibrahim El Nahhas** | Administration: private hall requests, staff and shifts, staff requests, automatic check-outs, reports, replies to client messages |
| **Mohamad Zaiter** | Client: seat booking and checkout, private hall reservations and chat, voting in polls |

**Project management:** GitHub (code, pull requests, Issues) and OpenProject (planning, task assignments and progress).
