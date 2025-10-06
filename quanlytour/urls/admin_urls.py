from django.urls import path
from .. import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Tour Management
    path('tours/', views.quan_ly_tour, name='admin_quan_ly_tour'),
    path('tours/add/', views.them_tour, name='admin_them_tour'),
    path('tours/edit/<int:tour_id>/', views.sua_tour, name='admin_sua_tour'),
    path('tours/delete/<int:tour_id>/', views.xoa_tour, name='admin_xoa_tour'),

    # Booking Management
    path('bookings/', views.quan_ly_don_hang, name='admin_quan_ly_don_hang'),
    path('bookings/detail/<int:don_hang_id>/', views.chi_tiet_don_hang, name='admin_chi_tiet_don_hang'),
    path('bookings/update-status/<int:don_hang_id>/', views.cap_nhat_trang_thai_don_hang, name='admin_cap_nhat_trang_thai_don_hang'),

    # User Management
    path('users/', views.quan_ly_nguoi_dung, name='admin_quan_ly_nguoi_dung'),
    path('users/detail/<int:nguoi_dung_id>/', views.chi_tiet_nguoi_dung, name='admin_chi_tiet_nguoi_dung'),
    path('users/update-role/<int:nguoi_dung_id>/', views.cap_nhat_vai_tro_nguoi_dung, name='admin_cap_nhat_vai_tro_nguoi_dung'),

    # Reports
    path('reports/', views.bao_cao_thong_ke, name='admin_bao_cao_thong_ke'),

    # Category Management
    path('tour-types/', views.quan_ly_loai_tour, name='admin_quan_ly_loai_tour'),
    path('tour-types/add/', views.them_loai_tour, name='admin_them_loai_tour'),
    path('locations/', views.quan_ly_dia_diem, name='admin_quan_ly_dia_diem'),
    path('locations/add/', views.them_dia_diem, name='admin_them_dia_diem'),

    # Review Management
    path('reviews/', views.quan_ly_danh_gia, name='admin_quan_ly_danh_gia'),
    path('reviews/delete/<int:danh_gia_id>/', views.xoa_danh_gia, name='admin_xoa_danh_gia'),
]