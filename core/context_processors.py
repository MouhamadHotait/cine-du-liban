from .i18n import LANGUAGES, RTL_LANGS, get_lang


def language(request):
    lang = get_lang(request)
    return {"lang": lang, "dir": "rtl" if lang in RTL_LANGS else "ltr", "languages": LANGUAGES}