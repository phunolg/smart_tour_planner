from django.urls import path
from .view.customer.booking import (
    dat_tour_view,
    hoa_don_view,
    lich_su_tour_view,
)
from .view.customer.profile import (
    cap_nhat_tai_khoan_view,
    doi_mat_khau_view,
)
from .view.customer.tour import (
    danh_sach_tour_view,
    chi_tiet_tour_view,
)

urlpatterns = [
    # Booking
    path('dat/', dat_tour_view, name='dat_tour'),
    path("hoa-don/<int:dat_tour_id>/", hoa_don_view, name="hoa_don"),
    
    # Tours
    path("tours/", danh_sach_tour_view, name="danh_sach_tour"),
    path("tour/<int:tour_id>/", chi_tiet_tour_view, name="chi_tiet_tour"),
    
    # Account management
    path("tai-khoan/lich-su/", lich_su_tour_view, name="lich_su_tour"),
    path("tai-khoan/cap-nhat/", cap_nhat_tai_khoan_view, name="cap_nhat_tai_khoan"),
    path("tai-khoan/doi-mat-khau/", doi_mat_khau_view, name="doi_mat_khau"),
]
