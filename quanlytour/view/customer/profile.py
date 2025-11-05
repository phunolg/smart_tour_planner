from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from ...models import NguoiDung
from ...utils import login_required_custom, role_required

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