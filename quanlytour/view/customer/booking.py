from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from ...models import Tour, DatTour
from ...utils import login_required_custom, role_required
from ..common.auth import get_current_user

@login_required_custom
@role_required(["khach_hang"])
def dat_tour_view(request):
    tours = Tour.objects.all()
    
    if request.method == "POST":
        try:
            # Validate input
            ten_khach = request.POST.get("ten_khach")
            if not ten_khach:
                raise ValueError("Vui lòng nhập tên khách hàng")
                
            try:
                so_nguoi = int(request.POST.get("so_nguoi", 0))
                if so_nguoi <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                raise ValueError("Số lượng khách phải là số dương")
                
            tour_id = request.POST.get("tour_id")
            if not tour_id:
                raise ValueError("Vui lòng chọn tour")

            # Get tour
            try:
                tour = Tour.objects.get(id_tour=tour_id)
            except Tour.DoesNotExist:
                raise ValueError("Tour không tồn tại!")

            # Validate số lượng khách
            if tour.so_cho_toi_da is not None:
                if tour.so_cho_toi_da < so_nguoi:
                    raise ValueError(f"Số chỗ còn lại không đủ (còn {tour.so_cho_toi_da} chỗ)")
                
            # Get user
            khach = get_current_user(request)
            if not khach:
                raise ValueError("Vui lòng đăng nhập để đặt tour")

            # Create booking
            tong_tien = tour.gia_tour * so_nguoi
            dat_tour = DatTour.objects.create(
                id_nguoi_dung=khach,
                id_tour=tour,
                so_luong_khach=so_nguoi,
                tong_thanh_tien=tong_tien,
                trang_thai="cho_xac_nhan"
            )

            # Update available seats
            if tour.so_cho_toi_da is not None:
                tour.so_cho_toi_da -= so_nguoi
                tour.save()

            messages.success(request, "Đặt tour thành công!")
            return redirect("hoa_don", dat_tour_id=dat_tour.id_dat_tour)
            
        except ValueError as e:
            messages.error(request, str(e))
            referer = request.META.get('HTTP_REFERER')
            if referer and 'chi-tiet-tour' in referer:
                return redirect("chi_tiet_tour", tour_id=tour_id)
            return redirect("dat_tour")

        # Kiểm tra số chỗ
        if tour.so_cho_toi_da is not None and tour.so_cho_toi_da < so_nguoi:
            messages.error(request, "Không đủ chỗ trống cho tour này!")
            return redirect("dat_tour")

        # Lấy user hiện tại
        khach = get_current_user(request)
        if not khach:
            messages.error(request, "Bạn cần đăng nhập để đặt tour.")
            return redirect("dang_nhap")

        # Tính tổng tiền
        tong_tien = tour.gia_tour * so_nguoi

        # Tạo đơn đặt tour
        dat_tour = DatTour.objects.create(
            id_nguoi_dung=khach,
            id_tour=tour,
            so_luong_khach=so_nguoi,
            tong_thanh_tien=tong_tien,
            trang_thai="cho_xac_nhan"
        )

        # Cập nhật lại số chỗ còn lại
        if tour.so_cho_toi_da is not None:
            tour.so_cho_toi_da -= so_nguoi
            tour.save()

        messages.success(request, "Đặt tour thành công!")
        return redirect("hoa_don", dat_tour_id=dat_tour.id_dat_tour)

    return render(request, "quanlytour/customer/dat_tour.html", {"tours": tours})

@login_required_custom
@role_required(["khach_hang"])
def hoa_don_view(request, dat_tour_id):
    dat_tour = get_object_or_404(DatTour, id_dat_tour=dat_tour_id)
    tour = dat_tour.id_tour
    context = {"dat_tour": dat_tour, "tour": tour}
    return render(request, "quanlytour/customer/hoa_don.html", context)

@login_required_custom
@role_required(["khach_hang"])
def lich_su_tour_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, "Bạn cần đăng nhập.")
        return redirect("dang_nhap")

    dat_tours = DatTour.objects.filter(id_nguoi_dung=user).order_by("-ngay_dat")
    return render(request, "quanlytour/customer/lich_su_tour.html", {"dat_tours": dat_tours})