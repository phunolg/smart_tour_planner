from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from ..models import Tour, DatTour, NguoiDung
from ..utils import login_required_custom, role_required
import os
from django.http import JsonResponse
from openai import OpenAI
# --- Helper: Lấy user đang đăng nhập ---
def get_current_user(request):
    user_id = request.session.get("nguoi_dung_id")
    if user_id:
        try:
            return NguoiDung.objects.get(id_nguoi_dung=user_id)
        except NguoiDung.DoesNotExist:
            return None
    return None


# --- Đặt tour ---
@login_required_custom
@role_required(["khach_hang"])
def dat_tour_view(request):
    tours = Tour.objects.all()

    if request.method == "POST":
        ten_khach = request.POST.get("ten_khach")
        so_nguoi = int(request.POST.get("so_nguoi"))
        tour_id = request.POST.get("tour_id")

        try:
            tour = Tour.objects.get(id_tour=tour_id)
        except Tour.DoesNotExist:
            messages.error(request, "Tour không tồn tại!")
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
        DatTour.objects.create(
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
        return redirect("dat_tour")

    return render(request, "quanlytour/customer/dat_tour.html", {"tours": tours})


# --- Chi tiết tour ---
def chi_tiet_tour_view(request, tour_id):
    tour = get_object_or_404(Tour, id_tour=tour_id)

    if request.method == "POST":
        so_nguoi = int(request.POST.get("so_nguoi", 1))

        khach = get_current_user(request)
        if not khach:
            messages.error(request, "Bạn cần đăng nhập để đặt tour.")
            return redirect("dang_nhap")

        # Kiểm tra chỗ trống
        if tour.so_cho_toi_da is not None and tour.so_cho_toi_da < so_nguoi:
            messages.error(request, "Không đủ chỗ trống cho tour này!")
            return redirect("chi_tiet_tour", tour_id=tour.id_tour)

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

        # Trừ chỗ còn lại
        if tour.so_cho_toi_da is not None:
            tour.so_cho_toi_da -= so_nguoi
            tour.save()

        # Chuyển sang trang hóa đơn
        return redirect("hoa_don", dat_tour_id=dat_tour.id_dat_tour)

    return render(request, "quanlytour/customer/chi_tiet_tour.html", {"tour": tour})


# --- Danh sách tour ---
def danh_sach_tour_view(request):
    tours = Tour.objects.all()
    return render(request, "quanlytour/customer/danh_sach_tour.html", {"tours": tours})


# --- Hóa đơn ---
@login_required_custom
@role_required(["khach_hang"])
def hoa_don_view(request, dat_tour_id):
    dat_tour = get_object_or_404(DatTour, id_dat_tour=dat_tour_id)
    tour = dat_tour.id_tour
    context = {"dat_tour": dat_tour, "tour": tour}
    return render(request, "quanlytour/customer/hoa_don.html", context)


# --- Đăng ký ---
def dang_ky_view(request):
    if request.method == "POST":
        ho_va_ten = request.POST.get("ho_va_ten")
        email = request.POST.get("email")
        mat_khau = request.POST.get("mat_khau")
        so_dien_thoai = request.POST.get("so_dien_thoai")

        if NguoiDung.objects.filter(email=email).exists():
            messages.error(request, "Email đã tồn tại!")
            return redirect("dang_ky")

        NguoiDung.objects.create(
            ho_va_ten=ho_va_ten,
            email=email,
            mat_khau_hash=make_password(mat_khau),
            so_dien_thoai=so_dien_thoai,
            vai_tro="khach_hang"
        )
        messages.success(request, "Đăng ký thành công, vui lòng đăng nhập!")
        return redirect("dang_nhap")

    return render(request, "quanlytour/common/dang_ky.html")


# --- Đăng nhập ---
def dang_nhap_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        mat_khau = request.POST.get("mat_khau")

        try:
            user = NguoiDung.objects.get(email=email)
            if check_password(mat_khau, user.mat_khau_hash):
                request.session["nguoi_dung_id"] = user.id_nguoi_dung
                request.session["vai_tro"] = user.vai_tro
                messages.success(request, f"Xin chào {user.ho_va_ten}!")
                return redirect("danh_sach_tour")
            else:
                messages.error(request, "Sai mật khẩu!")
        except NguoiDung.DoesNotExist:
            messages.error(request, "Email không tồn tại!")

    return render(request, "quanlytour/common/dang_nhap.html")


# --- Đăng xuất ---
def dang_xuat_view(request):
    request.session.flush()
    messages.success(request, "Bạn đã đăng xuất.")
    return redirect("dang_nhap")


# --- Lịch sử tour ---
@login_required_custom
@role_required(["khach_hang"])
def lich_su_tour_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, "Bạn cần đăng nhập.")
        return redirect("dang_nhap")

    dat_tours = DatTour.objects.filter(id_nguoi_dung=user).order_by("-ngay_dat")
    return render(request, "quanlytour/customer/lich_su_tour.html", {"dat_tours": dat_tours})
@login_required_custom
@role_required(["khach_hang"])
def cap_nhat_tai_khoan_view(request):
    """Cho phép người dùng cập nhật thông tin cá nhân"""
    nguoi_dung_id = request.session.get("nguoi_dung_id")
    nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=nguoi_dung_id)

    if request.method == "POST":
        ho_va_ten = request.POST.get("ho_va_ten")
        email = request.POST.get("email")
        so_dien_thoai = request.POST.get("so_dien_thoai")

        # cập nhật thông tin
        nguoi_dung.ho_va_ten = ho_va_ten
        nguoi_dung.email = email
        nguoi_dung.so_dien_thoai = so_dien_thoai
        nguoi_dung.save()

        messages.success(request, "Cập nhật thông tin thành công!")
        return redirect("cap_nhat_tai_khoan")

    return render(request, "quanlytour/customer/cap_nhat_tai_khoan.html", {"nguoi_dung": nguoi_dung})

@login_required_custom
def doi_mat_khau_view(request):
    if "nguoi_dung_id" not in request.session:
        messages.error(request, "Bạn cần đăng nhập trước.")
        return redirect("dang_nhap")

    nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=request.session["nguoi_dung_id"])

    if request.method == "POST":
        mat_khau_cu = request.POST.get("mat_khau_cu")
        mat_khau_moi = request.POST.get("mat_khau_moi")
        xac_nhan = request.POST.get("xac_nhan")

        # kiểm tra mật khẩu cũ
        if not check_password(mat_khau_cu, nguoi_dung.mat_khau_hash):
            messages.error(request, "Mật khẩu cũ không đúng.")
            return redirect("doi_mat_khau")

        # kiểm tra xác nhận
        if mat_khau_moi != xac_nhan:
            messages.error(request, "Mật khẩu mới không khớp.")
            return redirect("doi_mat_khau")

        # cập nhật mật khẩu mới
        nguoi_dung.mat_khau_hash = make_password(mat_khau_moi)
        nguoi_dung.save()

        messages.success(request, "Đổi mật khẩu thành công.")
        return redirect("cap_nhat_tai_khoan")

    return render(request, "quanlytour/customer/doi_mat_khau.html")
 

client = OpenAI(api_key="YOUR_API_KEY_HERE")

def chatbox_view(request):
    if request.method == "POST":
        user_message = request.POST.get("message", "")

        # Lấy danh sách tour trong DB
        tours = Tour.objects.all()
        tour_list = "\n".join(
            [f"- {t.ten_tour}, giá {t.gia_tour} VND, {t.so_ngay_di} ngày" for t in tours]
        )

        # Ghép thông tin tour vào prompt
        prompt = f"""
        Bạn là một tư vấn viên du lịch. 
        Đây là các tour hiện có trong hệ thống:
        {tour_list}

        Người dùng hỏi: {user_message}
        Hãy phân tích và gợi ý tour phù hợp nhất.
        """

        # Gọi API GPT
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Bạn là chuyên gia tư vấn tour du lịch."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300
        )

        ai_reply = response.choices[0].message.content.strip()
        return JsonResponse({"reply": ai_reply})

    return JsonResponse({"error": "Chỉ hỗ trợ POST request"})