from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def redirect_to_admin_login(request):
    return redirect('/admin/login/')

urlpatterns = [
    # Include cả authentication và admin URLs từ quanlytour.urls
    path('admin/', include('quanlytour.urls')),
    
    # Django default admin  
    path('django-admin/', admin.site.urls),
    
    # Root redirect
    path('', redirect_to_admin_login),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)