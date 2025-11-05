from django.urls import path, include

urlpatterns = [
    path('manage/', include('quanlytour.urls_admin')),
    path('customer/', include('quanlytour.urls_customer')),
    path('', include('quanlytour.urls_common')),
]