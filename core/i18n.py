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
