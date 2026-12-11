from django.conf import settings
from django.shortcuts import render
from django.views.decorators.http import require_safe
from django.views.decorators.cache import cache_control

@require_safe
@cache_control(public=True,max_age=300)
def home(request):
    return render(request,'home.html',{'catalog_url':settings.CATALOG_URL})
