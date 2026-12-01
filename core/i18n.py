LANGUAGES = {"en": "English", "ar": "العربية", "fr": "Français"}
DEFAULT_LANG = "en"
RTL_LANGS = {"ar"}

# Interface text. Add new phrases here: "key": {"en": ..., "ar": ..., "fr": ...}
TEXT = {
    # Brand
    "site_name": {"en": "Ciné du Liban", "ar": "سينما لبنان", "fr": "Ciné du Liban"},
    "tagline": {
        "en": "The big screen, the Lebanese way",
        "ar": "الشاشة الكبيرة على الطريقة اللبنانية",
        "fr": "Le grand écran, à la libanaise",
    },

    # Header navigation
    "nav_films": {"en": "Films", "ar": "الأفلام", "fr": "Films"},
    "nav_polls": {"en": "Polls", "ar": "استطلاعات الرأي", "fr": "Sondages"},
    "nav_feedback": {"en": "Feedback", "ar": "آراؤكم", "fr": "Avis"},
    "nav_private": {"en": "Private Hall", "ar": "قاعة خاصة", "fr": "Salle privée"},
    "nav_replies": {"en": "My Replies", "ar": "الردود", "fr": "Réponses"},
    "staff_login": {"en": "Staff login", "ar": "دخول الموظفين", "fr": "Espace équipe"},

    # Home page
    "now_showing": {"en": "Now Showing", "ar": "يُعرض حالياً", "fr": "À l'affiche"},
    "coming_soon": {"en": "Coming Soon", "ar": "قريباً", "fr": "Prochainement"},
    "hero_text": {
        "en": "Lebanese stories and world cinema, in halls built for the big screen. Pick a film, choose your seats, and enjoy the show.",
        "ar": "قصص لبنانية وأفلام من حول العالم في قاعات صُمّمت للشاشة الكبيرة. اختر فيلمك واحجز مقعدك واستمتع بالعرض.",
        "fr": "Des histoires libanaises et le meilleur du cinéma mondial, dans des salles pensées pour le grand écran. Choisissez un film, vos places, et profitez de la séance.",
    },
    "book_now": {"en": "Book now", "ar": "احجز الآن", "fr": "Réserver"},
    "minutes": {"en": "min", "ar": "دقيقة", "fr": "min"},
    "no_films": {
        "en": "No films to show right now.",
        "ar": "لا توجد أفلام حالياً.",
        "fr": "Aucun film pour le moment.",
    },

    # OTP verification (FRC7)
    "otp_title": {"en": "Verify it's you", "ar": "تأكيد الهوية", "fr": "Vérification"},
    "otp_intro": {
        "en": "Enter your email or phone number. We'll send you a 6-digit code.",
        "ar": "أدخل بريدك الإلكتروني أو رقم هاتفك وسنرسل إليك رمزاً من 6 أرقام.",
        "fr": "Saisissez votre e-mail ou votre numéro de téléphone. Nous vous enverrons un code à 6 chiffres.",
    },
    "otp_contact_label": {"en": "Email or phone number", "ar": "البريد الإلكتروني أو رقم الهاتف", "fr": "E-mail ou numéro de téléphone"},
    "otp_send": {"en": "Send code", "ar": "أرسل الرمز", "fr": "Envoyer le code"},
    "otp_code_label": {"en": "6-digit code", "ar": "الرمز المؤلف من 6 أرقام", "fr": "Code à 6 chiffres"},
    "otp_code_sent_to": {"en": "Code sent to", "ar": "تم إرسال الرمز إلى", "fr": "Code envoyé à"},
    "otp_verify": {"en": "Verify", "ar": "تأكيد", "fr": "Valider"},
    "otp_change": {"en": "Use a different email or phone", "ar": "استخدم بريداً أو رقماً آخر", "fr": "Utiliser un autre e-mail ou numéro"},
    "otp_resend": {"en": "Send a new code", "ar": "أرسل رمزاً جديداً", "fr": "Renvoyer un code"},
    "otp_valid_note": {
        "en": "The code is valid for 5 minutes. You have 3 attempts.",
        "ar": "الرمز صالح لمدة 5 دقائق ولديك 3 محاولات.",
        "fr": "Le code est valable 5 minutes. Vous avez 3 essais.",
    },
    "otp_sent_email": {
        "en": "We sent a code to your email. Check your spam folder if you don't see it.",
        "ar": "أرسلنا رمزاً إلى بريدك الإلكتروني. تحقّق من مجلد الرسائل غير المرغوب فيها إن لم تجده.",
        "fr": "Un code a été envoyé à votre e-mail. Vérifiez vos spams si vous ne le voyez pas.",
    },
    "otp_sent_phone": {
        "en": "Demo mode: SMS is not connected, so your code is shown here.",
        "ar": "وضع العرض: خدمة الرسائل القصيرة غير متصلة، لذلك يظهر رمزك هنا.",
        "fr": "Mode démo : les SMS ne sont pas connectés, votre code s'affiche donc ici.",
    },
    "otp_demo_code": {"en": "Your code", "ar": "رمزك", "fr": "Votre code"},
    "otp_invalid_contact": {
        "en": "Please enter a valid email or phone number.",
        "ar": "يرجى إدخال بريد إلكتروني أو رقم هاتف صحيح.",
        "fr": "Veuillez saisir un e-mail ou un numéro de téléphone valide.",
    },
    "otp_send_failed": {
        "en": "We couldn't send the code. Please try again.",
        "ar": "تعذّر إرسال الرمز. يرجى المحاولة مرة أخرى.",
        "fr": "Impossible d'envoyer le code. Veuillez réessayer.",
    },
    "otp_sms_unavailable": {
        "en": "SMS is not available. Please use your email.",
        "ar": "خدمة الرسائل القصيرة غير متاحة. يرجى استخدام بريدك الإلكتروني.",
        "fr": "Les SMS ne sont pas disponibles. Veuillez utiliser votre e-mail.",
    },
    "otp_none": {"en": "Please request a code first.", "ar": "يرجى طلب الرمز أولاً.", "fr": "Veuillez d'abord demander un code."},
    "otp_expired": {
        "en": "This code has expired. Please request a new one.",
        "ar": "انتهت صلاحية هذا الرمز. يرجى طلب رمز جديد.",
        "fr": "Ce code a expiré. Veuillez en demander un nouveau.",
    },
    "otp_wrong": {
        "en": "Wrong code. Attempts left: {n}.",
        "ar": "الرمز غير صحيح. المحاولات المتبقية: {n}.",
        "fr": "Code incorrect. Essais restants : {n}.",
    },
    "otp_too_many": {
        "en": "Too many wrong attempts. Please request a new code.",
        "ar": "محاولات خاطئة كثيرة. يرجى طلب رمز جديد.",
        "fr": "Trop d'essais incorrects. Veuillez demander un nouveau code.",
    },
    "otp_email_subject": {
        "en": "Your Ciné du Liban verification code",
        "ar": "رمز التحقق من سينما لبنان",
        "fr": "Votre code de vérification Ciné du Liban",
    },
    "otp_email_body": {
        "en": "Use this code to continue on Ciné du Liban. It is valid for 5 minutes.",
        "ar": "استخدم هذا الرمز للمتابعة على موقع سينما لبنان. الرمز صالح لمدة 5 دقائق.",
        "fr": "Utilisez ce code pour continuer sur Ciné du Liban. Il est valable 5 minutes.",
    },
    "otp_email_ignore": {
        "en": "If you didn't ask for this code, you can ignore this email.",
        "ar": "إذا لم تطلب هذا الرمز، يمكنك تجاهل هذه الرسالة.",
        "fr": "Si vous n'avez pas demandé ce code, vous pouvez ignorer cet e-mail.",
    },

    # Tickets and payment (FRC8, FRC10)
    "ticket_title": {"en": "Your tickets", "ar": "تذاكرك", "fr": "Vos billets"},
    "ticket_number": {"en": "Ticket number", "ar": "رقم التذكرة", "fr": "Numéro de billet"},
    "ticket_hall": {"en": "Hall", "ar": "القاعة", "fr": "Salle"},
    "ticket_when": {"en": "Date and time", "ar": "التاريخ والوقت", "fr": "Date et heure"},
    "ticket_seat": {"en": "Seat", "ar": "المقعد", "fr": "Place"},
    "ticket_free": {"en": "Free – loyalty offer", "ar": "مجانية – عرض الولاء", "fr": "Gratuit – offre fidélité"},
    "ticket_paid": {"en": "Paid", "ar": "مدفوعة", "fr": "Payé"},
    "ticket_unpaid": {
        "en": "Pay cash at the cinema counter. Unpaid reservations are cancelled 20 minutes before the showtime.",
        "ar": "ادفع نقداً عند شباك السينما. تُلغى الحجوزات غير المدفوعة قبل 20 دقيقة من موعد العرض.",
        "fr": "Payez en espèces au guichet du cinéma. Les réservations non payées sont annulées 20 minutes avant la séance.",
    },
    "ticket_cancelled": {"en": "This booking has been cancelled.", "ar": "تم إلغاء هذا الحجز.", "fr": "Cette réservation a été annulée."},
    "ticket_success": {"en": "Booking confirmed!", "ar": "تم تأكيد الحجز!", "fr": "Réservation confirmée !"},
    "ticket_emailed": {
        "en": "We also emailed your tickets to you.",
        "ar": "أرسلنا تذاكرك أيضاً إلى بريدك الإلكتروني.",
        "fr": "Vos billets vous ont aussi été envoyés par e-mail.",
    },
    "ticket_show_qr": {
        "en": "Show this QR code at the entrance.",
        "ar": "أظهر رمز QR هذا عند المدخل.",
        "fr": "Présentez ce code QR à l'entrée.",
    },
    "ticket_email_subject": {"en": "Your Ciné du Liban tickets", "ar": "تذاكرك من سينما لبنان", "fr": "Vos billets Ciné du Liban"},
    "ticket_email_intro": {
        "en": "Thank you for your booking. Your QR codes are attached – one per seat.",
        "ar": "شكراً لحجزك. رموز QR مرفقة – رمز لكل مقعد.",
        "fr": "Merci pour votre réservation. Vos codes QR sont joints – un par place.",
    },
    "ticket_email_link": {"en": "View your tickets online", "ar": "اعرض تذاكرك على الموقع", "fr": "Voir vos billets en ligne"},
    "pay_failed_title": {"en": "Payment not completed", "ar": "لم تكتمل عملية الدفع", "fr": "Paiement non effectué"},
    "pay_declined": {
        "en": "The payment was declined or cancelled. Your seats are still held for a few minutes.",
        "ar": "تم رفض الدفع أو إلغاؤه. مقاعدك ما زالت محجوزة لبضع دقائق.",
        "fr": "Le paiement a été refusé ou annulé. Vos places restent réservées quelques minutes.",
    },
    "pay_expired": {
        "en": "Your 10-minute seat hold has ended. Any amount charged has been refunded. Please choose your seats again.",
        "ar": "انتهت مدة حجز المقاعد (10 دقائق). تم ردّ أي مبلغ تم دفعه. يرجى اختيار مقاعدك من جديد.",
        "fr": "La réservation de 10 minutes de vos places a expiré. Tout montant débité a été remboursé. Veuillez choisir à nouveau vos places.",
    },
    "pay_bad": {
        "en": "Something went wrong with the payment. Please try again.",
        "ar": "حدث خطأ في عملية الدفع. يرجى المحاولة مرة أخرى.",
        "fr": "Un problème est survenu lors du paiement. Veuillez réessayer.",
    },
    "pay_try_again": {"en": "Try again", "ar": "حاول مرة أخرى", "fr": "Réessayer"},
    "back_home": {"en": "Back to films", "ar": "العودة إلى الأفلام", "fr": "Retour aux films"},
    "cancel_email_subject": {
        "en": "Your Ciné du Liban showing has been cancelled",
        "ar": "تم إلغاء عرضك في سينما لبنان",
        "fr": "Votre séance Ciné du Liban a été annulée",
    },
    "cancel_email_body": {
        "en": "We're sorry: the following showing has been cancelled.",
        "ar": "نعتذر منك: تم إلغاء العرض التالي.",
        "fr": "Nous sommes désolés : la séance suivante a été annulée.",
    },
    "cancel_email_refund_card": {
        "en": "Your card payment has been refunded.",
        "ar": "تم ردّ المبلغ المدفوع بالبطاقة.",
        "fr": "Votre paiement par carte a été remboursé.",
    },
    "cancel_email_refund_cash": {
        "en": "Please visit the cinema counter to collect your cash refund.",
        "ar": "يرجى زيارة شباك السينما لاسترداد المبلغ النقدي.",
        "fr": "Veuillez passer au guichet du cinéma pour récupérer votre remboursement en espèces.",
    },
    # ----- Booking (Mohamad Zaiter) -----
    "book_title": {"en": "Choose your seats", "ar": "اختر مقاعدك", "fr": "Choisissez vos places"},
    "screen": {"en": "Screen", "ar": "الشاشة", "fr": "Écran"},
    "hall_standard": {"en": "Standard hall", "ar": "قاعة عادية", "fr": "Salle standard"},
    "hall_immersive": {"en": "Immersive hall", "ar": "قاعة غامرة", "fr": "Salle immersive"},
    "seat_standard": {"en": "Standard", "ar": "عادي", "fr": "Standard"},
    "seat_premium": {"en": "Premium", "ar": "مميّز", "fr": "Premium"},
    "seat_vip": {"en": "VIP", "ar": "VIP", "fr": "VIP"},
    "seat_taken": {"en": "Taken", "ar": "محجوز", "fr": "Occupée"},
    "seat_selected": {"en": "Your choice", "ar": "اختيارك", "fr": "Votre choix"},
    "selected_seats": {"en": "Selected seats", "ar": "المقاعد المختارة", "fr": "Places choisies"},
    "total": {"en": "Total", "ar": "المجموع", "fr": "Total"},
    "continue": {"en": "Continue", "ar": "متابعة", "fr": "Continuer"},
    "checkout_title": {"en": "Payment", "ar": "الدفع", "fr": "Paiement"},
    "seats_held_for": {"en": "Your seats are held for", "ar": "مقاعدك محجوزة لمدة", "fr": "Vos places sont réservées pendant"},
    "seat_type": {"en": "Type", "ar": "النوع", "fr": "Type"},
    "price": {"en": "Price", "ar": "السعر", "fr": "Prix"},
    "pay_card": {"en": "Pay by card", "ar": "ادفع بالبطاقة", "fr": "Payer par carte"},
    "pay_cash": {"en": "Pay cash at the cinema", "ar": "ادفع نقداً في السينما", "fr": "Payer en espèces au cinéma"},
    "hold_expired": {
        "en": "Your 10 minutes are up, so your seats were released.",
        "ar": "انتهت الدقائق العشر وتم تحرير مقاعدك.",
        "fr": "Vos 10 minutes sont écoulées : vos places ont été libérées.",
    },
    "choose_again": {"en": "Choose seats again", "ar": "اختر المقاعد من جديد", "fr": "Choisir à nouveau"},
    "hold_no_seats": {"en": "Please choose at least one seat.", "ar": "يرجى اختيار مقعد واحد على الأقل.", "fr": "Veuillez choisir au moins une place."},
    "hold_too_many": {"en": "You can book at most 10 seats at a time.", "ar": "يمكنك حجز 10 مقاعد كحد أقصى في المرة الواحدة.", "fr": "Vous pouvez réserver 10 places au maximum."},
    "hold_showing_unavailable": {"en": "This showing is no longer available.", "ar": "هذا العرض لم يعد متاحاً.", "fr": "Cette séance n'est plus disponible."},
    "hold_bad_seat": {"en": "One of the chosen seats does not exist.", "ar": "أحد المقاعد المختارة غير موجود.", "fr": "Une des places choisies n'existe pas."},
    "hold_seat_taken": {
        "en": "Sorry, one or more of your seats were just taken. Please choose again.",
        "ar": "عذراً، تم حجز مقعد أو أكثر من مقاعدك للتو. يرجى الاختيار من جديد.",
        "fr": "Désolé, une ou plusieurs de vos places viennent d'être prises. Veuillez choisir à nouveau.",
    },
        # ----- Private hall (Mohamad Zaiter) -----
    "ph_title": {"en": "Book a private hall", "ar": "احجز قاعة خاصة", "fr": "Réserver une salle privée"},
    "ph_intro": {
        "en": "Birthdays, company events, private screenings – send us your request and we'll reply here.",
        "ar": "أعياد ميلاد، مناسبات الشركات، عروض خاصة – أرسل طلبك وسنرد عليك هنا.",
        "fr": "Anniversaires, événements d'entreprise, projections privées – envoyez votre demande, nous vous répondrons ici.",
    },
    "ph_date": {"en": "Date", "ar": "التاريخ", "fr": "Date"},
    "ph_from": {"en": "From", "ar": "من", "fr": "De"},
    "ph_to": {"en": "To", "ar": "إلى", "fr": "À"},
    "ph_hall_type": {"en": "Hall type", "ar": "نوع القاعة", "fr": "Type de salle"},
    "ph_guests": {"en": "Guests", "ar": "عدد الضيوف", "fr": "Invités"},
    "ph_purpose": {"en": "Purpose of the event", "ar": "الغرض من المناسبة", "fr": "Objet de l'événement"},
    "ph_send": {"en": "Send request", "ar": "أرسل الطلب", "fr": "Envoyer la demande"},
    "ph_sent": {
        "en": "Your request was sent. We'll email you when the cinema replies.",
        "ar": "تم إرسال طلبك. سنرسل إليك بريداً إلكترونياً عندما ترد السينما.",
        "fr": "Votre demande a été envoyée. Nous vous écrirons quand le cinéma répondra.",
    },
    "ph_my_requests": {"en": "My requests", "ar": "طلباتي", "fr": "Mes demandes"},
    "ph_none": {"en": "No requests yet.", "ar": "لا توجد طلبات بعد.", "fr": "Aucune demande pour le moment."},
    "ph_thread": {"en": "Conversation", "ar": "المحادثة", "fr": "Conversation"},
    "ph_status": {"en": "Status", "ar": "الحالة", "fr": "Statut"},
    "ph_status_new": {"en": "New", "ar": "جديد", "fr": "Nouvelle"},
    "ph_status_discussion": {"en": "In discussion", "ar": "قيد النقاش", "fr": "En discussion"},
    "ph_status_approved": {"en": "Approved", "ar": "مقبول", "fr": "Acceptée"},
    "ph_status_rejected": {"en": "Rejected", "ar": "مرفوض", "fr": "Refusée"},
    "ph_you": {"en": "You", "ar": "أنت", "fr": "Vous"},
    "ph_wait_first": {
        "en": "The cinema will reply here soon. You'll get an email when it does.",
        "ar": "سترد السينما هنا قريباً، وسنرسل إليك بريداً إلكترونياً عند ذلك.",
        "fr": "Le cinéma vous répondra ici bientôt. Vous recevrez un e-mail à ce moment-là.",
    },
    "ph_write": {"en": "Write a message…", "ar": "اكتب رسالة…", "fr": "Écrivez un message…"},
    "ph_send_message": {"en": "Send", "ar": "إرسال", "fr": "Envoyer"},
    "ph_refresh": {"en": "Refresh", "ar": "تحديث", "fr": "Actualiser"},
    "ph_wrong_contact": {
        "en": "This thread belongs to another contact.",
        "ar": "هذه المحادثة تخص جهة اتصال أخرى.",
        "fr": "Cette conversation appartient à un autre contact.",
    },
    "ph_err_missing": {"en": "Please fill in every field.", "ar": "يرجى تعبئة جميع الحقول.", "fr": "Veuillez remplir tous les champs."},
    "ph_err_date": {"en": "Please choose a future date.", "ar": "يرجى اختيار تاريخ في المستقبل.", "fr": "Veuillez choisir une date future."},
        "ph_err_time": {
        "en": "The event must last between 30 minutes and 12 hours (it may end after midnight).",
        "ar": "يجب أن تتراوح مدة المناسبة بين 30 دقيقة و12 ساعة (ويمكن أن تنتهي بعد منتصف الليل).",
        "fr": "L'événement doit durer entre 30 minutes et 12 heures (il peut se terminer après minuit).",
    },
    "ph_next_day": {"en": "next day", "ar": "اليوم التالي", "fr": "lendemain"},
    "ph_err_guests": {"en": "Guests must be between 1 and {n}.", "ar": "يجب أن يكون عدد الضيوف بين 1 و{n}.", "fr": "Le nombre d'invités doit être entre 1 et {n}."},
    "ph_email_subject": {"en": "New message from Ciné du Liban", "ar": "رسالة جديدة من سينما لبنان", "fr": "Nouveau message de Ciné du Liban"},
    "ph_email_body": {
        "en": "You have a new message about your private hall request. For your privacy, open it on our website.",
        "ar": "لديك رسالة جديدة بخصوص طلب القاعة الخاصة. حفاظاً على خصوصيتك، افتحها على موقعنا.",
        "fr": "Vous avez un nouveau message concernant votre demande de salle privée. Pour votre confidentialité, consultez-le sur notre site.",
    },
    "ph_email_button": {"en": "Open the conversation", "ar": "افتح المحادثة", "fr": "Ouvrir la conversation"},

        # ----- Polls (Mohamad Zaiter) -----
    "poll_label": {"en": "Have your say", "ar": "شاركنا رأيك", "fr": "Donnez votre avis"},
    "poll_vote": {"en": "Vote", "ar": "صوّت", "fr": "Voter"},
    "poll_note": {
        "en": "One vote per email or phone number. We'll ask you to verify it.",
        "ar": "صوت واحد لكل بريد إلكتروني أو رقم هاتف. سنطلب منك تأكيده.",
        "fr": "Un vote par e-mail ou numéro de téléphone. Nous vous demanderons de le vérifier.",
    },
    "poll_thanks": {"en": "Thank you for voting!", "ar": "شكراً لتصويتك!", "fr": "Merci d'avoir voté !"},
    "poll_already": {
        "en": "You have already voted in this poll.",
        "ar": "لقد صوّتّ في هذا الاستطلاع من قبل.",
        "fr": "Vous avez déjà voté dans ce sondage.",
    },
        # Film page (Reina)
    "film_back": {"en": "All films", "ar": "كل الأفلام", "fr": "Tous les films"},
    "film_showtimes": {"en": "Showtimes", "ar": "مواعيد العرض", "fr": "Séances"},
    "film_no_showtimes": {"en": "No showtimes in the next 7 days.", "ar": "لا توجد عروض خلال الأيام السبعة القادمة.", "fr": "Aucune séance dans les 7 prochains jours."},
    "film_release": {"en": "In cinemas from", "ar": "في الصالات ابتداءً من", "fr": "Au cinéma à partir du"},
    "film_today": {"en": "Today", "ar": "اليوم", "fr": "Aujourd'hui"},
    "film_tomorrow": {"en": "Tomorrow", "ar": "غداً", "fr": "Demain"},
    "film_standard": {"en": "Standard", "ar": "عادية", "fr": "Standard"},
    "film_immersive": {"en": "Immersive", "ar": "غامرة", "fr": "Immersive"},
    "day_0": {"en": "Monday", "ar": "الإثنين", "fr": "Lundi"},
    "day_1": {"en": "Tuesday", "ar": "الثلاثاء", "fr": "Mardi"},
    "day_2": {"en": "Wednesday", "ar": "الأربعاء", "fr": "Mercredi"},
    "day_3": {"en": "Thursday", "ar": "الخميس", "fr": "Jeudi"},
    "day_4": {"en": "Friday", "ar": "الجمعة", "fr": "Vendredi"},
    "day_5": {"en": "Saturday", "ar": "السبت", "fr": "Samedi"},
    "day_6": {"en": "Sunday", "ar": "الأحد", "fr": "Dimanche"},
        # Feedback and My Replies (Reina)
    "fb_title": {"en": "Tell us what you think", "ar": "شاركونا رأيكم", "fr": "Donnez-nous votre avis"},
    "fb_review_title": {"en": "Review a film", "ar": "قيّم فيلماً", "fr": "Évaluer un film"},
    "fb_film": {"en": "Film", "ar": "الفيلم", "fr": "Film"},
    "fb_general": {"en": "The cinema in general", "ar": "السينما بشكل عام", "fr": "Le cinéma en général"},
    "fb_rating": {"en": "Your rating", "ar": "تقييمك", "fr": "Votre note"},
    "fb_comment": {"en": "Your review", "ar": "رأيك", "fr": "Votre avis"},
    "fb_send": {"en": "Send", "ar": "إرسال", "fr": "Envoyer"},
    "fb_rec_title": {"en": "Send a recommendation", "ar": "أرسل اقتراحاً", "fr": "Envoyer une suggestion"},
    "fb_rec_intro": {"en": "A film you'd like us to show, or an idea to make your visit better.", "ar": "فيلم تودّ أن نعرضه، أو فكرة تجعل زيارتك أفضل.", "fr": "Un film que vous aimeriez voir chez nous, ou une idée pour améliorer votre visite."},
    "fb_rec_text": {"en": "Your recommendation", "ar": "اقتراحك", "fr": "Votre suggestion"},
    "fb_sent_review": {"en": "Thank you! Your review was sent.", "ar": "شكراً! تم إرسال رأيك.", "fr": "Merci ! Votre avis a été envoyé."},
    "fb_sent_recommendation": {"en": "Thank you! Your recommendation was sent.", "ar": "شكراً! تم إرسال اقتراحك.", "fr": "Merci ! Votre suggestion a été envoyée."},
    "fb_see_replies": {"en": "Our reply will appear in My Replies.", "ar": "سيظهر ردّنا في صفحة الردود.", "fr": "Notre réponse apparaîtra dans Réponses."},
    "fb_error_text": {"en": "Please write your message.", "ar": "يرجى كتابة رسالتك.", "fr": "Veuillez écrire votre message."},
    "fb_error_rating": {"en": "Please choose a rating from 1 to 5 stars.", "ar": "يرجى اختيار تقييم من نجمة إلى خمس نجوم.", "fr": "Veuillez choisir une note de 1 à 5 étoiles."},
    "rp_title": {"en": "Your messages and our replies", "ar": "رسائلك وردودنا", "fr": "Vos messages et nos réponses"},
    "rp_review": {"en": "Review", "ar": "تقييم", "fr": "Avis"},
    "rp_recommendation": {"en": "Recommendation", "ar": "اقتراح", "fr": "Suggestion"},
    "rp_reply": {"en": "Ciné du Liban replied", "ar": "ردّ سينما لبنان", "fr": "Réponse de Ciné du Liban"},
    "rp_waiting": {"en": "Waiting for a reply", "ar": "بانتظار الرد", "fr": "En attente de réponse"},
    "rp_empty": {"en": "You haven't sent any reviews or recommendations yet.", "ar": "لم ترسل أي تقييم أو اقتراح بعد.", "fr": "Vous n'avez encore envoyé aucun avis ni suggestion."},
    "rv_title": {"en": "Reviews", "ar": "آراء المشاهدين", "fr": "Avis des spectateurs"},
    "rv_none": {"en": "No reviews yet. Be the first!", "ar": "لا توجد آراء بعد. كن أول من يكتب!", "fr": "Pas encore d'avis. Soyez le premier !"},
    "rv_write": {"en": "Write a review", "ar": "اكتب رأيك", "fr": "Écrire un avis"},
    "pay_cash_closed": {"en": "Cash payment is not available less than 20 minutes before the showtime. Please pay by card.",
                        "ar": "الدفع نقداً غير متاح قبل أقل من 20 دقيقة من موعد العرض. يرجى الدفع بالبطاقة.",
                        "fr": "Le paiement en espèces n'est plus possible moins de 20 minutes avant la séance. Veuillez payer par carte."},

    # Film genres (key = "genre_" + genre in lowercase)
    "genre_drama": {"en": "Drama", "ar": "دراما", "fr": "Drame"},
    "genre_comedy": {"en": "Comedy", "ar": "كوميديا", "fr": "Comédie"},
    "genre_thriller": {"en": "Thriller", "ar": "إثارة", "fr": "Thriller"},
    "genre_action": {"en": "Action", "ar": "أكشن", "fr": "Action"},
    "genre_animation": {"en": "Animation", "ar": "رسوم متحركة", "fr": "Animation"},
    "genre_horror": {"en": "Horror", "ar": "رعب", "fr": "Horreur"},
    "genre_romance": {"en": "Romance", "ar": "رومانسي", "fr": "Romance"},
    "genre_documentary": {"en": "Documentary", "ar": "وثائقي", "fr": "Documentaire"},
}


def get_lang(request):
    lang = request.session.get("lang", DEFAULT_LANG)
    return lang if lang in LANGUAGES else DEFAULT_LANG


def translate(key, lang):
    entry = TEXT.get(key)
    if entry is None:
        return key  # missing phrase: show the key so it's easy to spot
    return entry.get(lang) or entry["en"]
