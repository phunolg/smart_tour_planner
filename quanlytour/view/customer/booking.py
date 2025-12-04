from decimal import Decimal, ROUND_HALF_UP

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse

from ...models import Tour, DatTour
from ...utils import login_required_custom, role_required
from ..common.auth import get_current_user

@login_required_custom
@role_required(["khach_hang"])
def dat_tour_view(request):
    tours = Tour.objects.all().order_by("ngay_khoi_hanh", "ten_tour")
    khach = get_current_user(request)

    selected_tour_id = request.GET.get("tour") or request.POST.get("tour_id")
    selected_tour = None
    if selected_tour_id:
        selected_tour = Tour.objects.filter(id_tour=selected_tour_id).first()
        if not selected_tour:
            messages.warning(request, "Tour bạn chọn không tồn tại, vui lòng chọn lại.")
            selected_tour_id = None

    payment_method = None
    payment_status = None

    if request.method == "POST":
        tour_id = request.POST.get("tour_id")
        ten_khach = request.POST.get("ten_khach")
        so_nguoi_raw = request.POST.get("so_nguoi")
        payment_method = request.POST.get("payment_method")
        payment_status = request.POST.get("payment_status")
        transaction_code = request.POST.get("transaction_code", "").strip() or None
        payment_note = request.POST.get("payment_note", "").strip() or None

        try:
            if not ten_khach:
                raise ValueError("Vui lòng nhập tên khách hàng")

            try:
                so_nguoi = int(so_nguoi_raw)
                if so_nguoi <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                raise ValueError("Số lượng khách phải là số dương")

            if not tour_id:
                raise ValueError("Vui lòng chọn tour")

            tour = Tour.objects.get(id_tour=tour_id)

            valid_methods = {choice[0] for choice in DatTour.PHUONG_THUC_THANH_TOAN_CHOICES}
            if payment_method not in valid_methods:
                raise ValueError("Vui lòng chọn phương thức thanh toán hợp lệ")

            valid_payment_status = {choice[0] for choice in DatTour.TRANG_THAI_THANH_TOAN_CHOICES}
            if payment_status not in valid_payment_status:
                raise ValueError("Vui lòng chọn trạng thái thanh toán hợp lệ")

            if payment_status != "cho_thanh_toan" and payment_method != "tien_mat" and not transaction_code:
                raise ValueError("Vui lòng nhập mã giao dịch để xác nhận thanh toán hoặc chuyển sang trạng thái chờ thanh toán")

            if tour.so_cho_toi_da is not None and tour.so_cho_toi_da < so_nguoi:
                raise ValueError(f"Số chỗ còn lại không đủ (còn {tour.so_cho_toi_da} chỗ)")

            if not khach:
                raise ValueError("Vui lòng đăng nhập để đặt tour")

            tong_tien = tour.gia_tour * so_nguoi
            dat_tour = DatTour.objects.create(
                id_nguoi_dung=khach,
                id_tour=tour,
                so_luong_khach=so_nguoi,
                tong_thanh_tien=tong_tien,
                trang_thai="cho_xac_nhan",
                phuong_thuc_thanh_toan=payment_method,
                trang_thai_thanh_toan=payment_status,
                ma_giao_dich=transaction_code,
                ghi_chu_thanh_toan=payment_note,
            )

            if tour.so_cho_toi_da is not None:
                tour.so_cho_toi_da -= so_nguoi
                tour.save()

            messages.success(request, "Đặt tour thành công!")
            return redirect("hoa_don", dat_tour_id=dat_tour.id_dat_tour)

        except Tour.DoesNotExist:
            messages.error(request, "Tour không tồn tại!")
            return redirect(reverse("dat_tour"))
        except ValueError as exc:
            messages.error(request, str(exc))
            redirect_url = reverse("dat_tour")
            if tour_id:
                redirect_url = f"{redirect_url}?tour={tour_id}"
            referer = request.META.get("HTTP_REFERER", "")
            if tour_id and "chi-tiet-tour" in referer:
                try:
                    tour_pk = int(tour_id)
                except (TypeError, ValueError):
                    tour_pk = tour_id
                return redirect(reverse("chi_tiet_tour", args=[tour_pk]))
            return redirect(redirect_url)

    payment_method_details = {
        "tien_mat": ("fa-store", "Thanh toán khi đến văn phòng hoặc khi đón khách."),
        "chuyen_khoan": ("fa-piggy-bank", "Chuyển khoản qua ngân hàng, xác nhận trong giờ hành chính."),
        "the_tin_dung": ("fa-credit-card", "Thanh toán bằng thẻ Visa/Master/JCB qua cổng bảo mật."),
        "vi_dien_tu": ("fa-wallet", "Ví điện tử: Momo, ZaloPay, VNPay QR, ShopeePay,..."),
    }

    context = {
        "tours": tours,
        "selected_tour": selected_tour,
        "selected_tour_id": selected_tour_id,
        "khach_name": getattr(khach, "ho_va_ten", ""),
        "payment_methods": DatTour.PHUONG_THUC_THANH_TOAN_CHOICES,
        "payment_statuses": DatTour.TRANG_THAI_THANH_TOAN_CHOICES,
        "selected_payment_method": payment_method or "chuyen_khoan",
        "selected_payment_status": payment_status or "cho_thanh_toan",
        "payment_methods_display": [
            {
                "value": value,
                "label": label,
                "icon": payment_method_details.get(value, ("fa-wallet", ""))[0],
                "desc": payment_method_details.get(value, ("", ""))[1],
            }
            for value, label in DatTour.PHUONG_THUC_THANH_TOAN_CHOICES
        ],
        "payment_statuses_display": [
            {"value": value, "label": label}
            for value, label in DatTour.TRANG_THAI_THANH_TOAN_CHOICES
        ],
    }
    return render(request, "quanlytour/customer/dat_tour.html", context)

@login_required_custom
@role_required(["khach_hang"])
def hoa_don_view(request, dat_tour_id):
    dat_tour = get_object_or_404(DatTour, id_dat_tour=dat_tour_id)
    tour = dat_tour.id_tour
    deposit_ratio = Decimal("0.30")
    deposit_amount = (dat_tour.tong_thanh_tien * deposit_ratio).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    if dat_tour.trang_thai_thanh_toan == "da_thanh_toan":
        paid_amount = dat_tour.tong_thanh_tien
    elif dat_tour.trang_thai_thanh_toan == "dat_coc":
        paid_amount = deposit_amount
    else:
        paid_amount = Decimal("0")

    balance_due = dat_tour.tong_thanh_tien - paid_amount
    context = {
        "dat_tour": dat_tour,
        "tour": tour,
        "deposit_amount": deposit_amount,
        "paid_amount": paid_amount,
        "balance_due": balance_due if balance_due > 0 else Decimal("0"),
        "has_outstanding_balance": balance_due > 0,
    }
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