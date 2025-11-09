from django.http import HttpResponse

def home(request):
    return HttpResponse("✅ Forex News Scraper is running!")
