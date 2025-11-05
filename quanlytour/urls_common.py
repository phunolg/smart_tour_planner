from django.urls import path
from quanlytour.view.common.auth import register, login, logout
from quanlytour.view.common.tour import tour_list

urlpatterns = [
    # English names
    path('register/', register, name='register'),
    path('login/', login, name='login'),
    path('logout/', logout, name='logout'),
    path('tours/', tour_list, name='common_tour_list'),
    
    # Vietnamese aliases for compatibility
    path('dang-ky/', register, name='dang_ky'),
    path('dang-nhap/', login, name='dang_nhap'),
    path('dang-xuat/', logout, name='dang_xuat'),
]