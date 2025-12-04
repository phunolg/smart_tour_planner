from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.shortcuts import redirect, render

from ...utils import login_required_custom, role_required
from ..common.auth import get_current_user
from .forms import CustomerProfileForm, CustomerPasswordChangeForm

@login_required_custom
@role_required(["khach_hang"])
def cap_nhat_tai_khoan_view(request):
    """Cho phép khách hàng cập nhật thông tin cá nhân với kiểm tra dữ liệu chặt chẽ"""
    current_user = get_current_user(request)
    if current_user is None:
        messages.error(request, "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.")
        return redirect("dang_nhap")

    if request.method == "POST":
        form = CustomerProfileForm(request.POST, instance=current_user)
        if form.is_valid():
            form.save()
            messages.success(request, "Thông tin cá nhân đã được cập nhật.")
            return redirect("cap_nhat_tai_khoan")
    else:
        form = CustomerProfileForm(instance=current_user)

    return render(
        request,
        "quanlytour/customer/cap_nhat_tai_khoan.html",
        {
            "form": form,
            "current_user": current_user,
        },
    )

@login_required_custom
def doi_mat_khau_view(request):
    current_user = get_current_user(request)
    if current_user is None:
        messages.error(request, "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.")
        return redirect("dang_nhap")

    if request.method == "POST":
        form = CustomerPasswordChangeForm(current_user, request.POST)
        if form.is_valid():
            new_password = form.cleaned_data["new_password"]
            current_user.mat_khau_hash = make_password(new_password)
            current_user.save(update_fields=["mat_khau_hash"])
            messages.success(request, "Đổi mật khẩu thành công.")
            return redirect("cap_nhat_tai_khoan")
    else:
        form = CustomerPasswordChangeForm(current_user)

    return render(
        request,
        "quanlytour/customer/doi_mat_khau.html",
        {
            "form": form,
            "current_user": current_user,
        },
    )