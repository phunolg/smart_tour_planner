# quanlytour/urls.py

from django.urls import path
from . import views  # Import file views.py từ cùng thư mục

urlpatterns = [
    # Khi người dùng truy cập vào đường dẫn gốc của app,
    # gọi hàm views.danh_sach_tour
    path('', views.danh_sach_tour, name='trang-chu'),
]