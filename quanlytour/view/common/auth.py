from django.shortcuts import render, redirect
from django.contrib import messages
from quanlytour.models import NguoiDung
from django.contrib.sessions.backends.db import SessionStore
from django.contrib.auth.hashers import make_password, check_password

def get_current_user(request):
    """Helper function: lấy thông tin user đang đăng nhập"""
    user_id = request.session.get("user_id") or request.session.get("nguoi_dung_id")
    if user_id:
        try:
            return NguoiDung.objects.get(id_nguoi_dung=user_id)
        except NguoiDung.DoesNotExist:
            return None
    return None

def register(request):
    if request.method == 'POST':
        ho_va_ten = request.POST.get('ho_va_ten')
        email = request.POST.get('email')
        mat_khau = request.POST.get('mat_khau')
        so_dien_thoai = request.POST.get('so_dien_thoai')
        vai_tro = request.POST.get('vai_tro', 'khach_hang')
        
        if NguoiDung.objects.filter(email=email).exists():
            messages.error(request, 'Email đã tồn tại!')
        else:
            NguoiDung.objects.create(
                ho_va_ten=ho_va_ten,
                email=email,
                mat_khau_hash=make_password(mat_khau),  # Hash mật khẩu
                so_dien_thoai=so_dien_thoai,
                vai_tro=vai_tro
            )
            messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
            return redirect('login')
    return render(request, 'quanlytour/common/register.html')

def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        mat_khau = request.POST.get('mat_khau')
        try:
            user = NguoiDung.objects.get(email=email)
            if check_password(mat_khau, user.mat_khau_hash):
                request.session['user_id'] = user.id_nguoi_dung
                request.session['nguoi_dung_id'] = user.id_nguoi_dung  # Thêm cho tương thích
                request.session['user_role'] = user.vai_tro
                request.session['vai_tro'] = user.vai_tro  # Thêm cho tương thích
                
                # Chuyển hướng dựa trên vai trò
                if user.vai_tro == 'admin':
                    messages.success(request, f"Xin chào {user.ho_va_ten}!")
                    return redirect('admin_home')  
                else:
                    messages.success(request, f"Xin chào {user.ho_va_ten}!")
                    return redirect('danh_sach_tour')
            else:
                messages.error(request, 'Mật khẩu không đúng!')
        except NguoiDung.DoesNotExist:
            messages.error(request, 'Email không tồn tại!')
    
    # Xóa các thông báo cũ khi load trang đăng nhập
    storage = messages.get_messages(request)
    for message in storage:
        pass  # Xóa tất cả messages
    return render(request, 'quanlytour/common/login.html')

def logout(request):
    request.session.flush()
    messages.success(request, "Bạn đã đăng xuất.")
    return redirect('login')

# Alias cho các tên khác
dang_ky_view = register
dang_nhap_view = login
dang_xuat_view = logout