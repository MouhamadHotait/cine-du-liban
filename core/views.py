from django.http import HttpResponse


def home(request):
    return HttpResponse("Ciné du Liban – coming soon")