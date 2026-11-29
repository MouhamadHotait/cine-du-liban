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
