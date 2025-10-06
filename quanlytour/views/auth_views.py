from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from ..utils.decorators import admin_required

def admin_login(request):
    """Admin login view"""
    # Nếu user đã đăng nhập và có quyền admin
    if request.user.is_authenticated:
        if hasattr(request.user, 'vai_tro'):
            # Custom NguoiDung model
            if request.user.vai_tro == 'quan_tri_vien':
                return redirect('admin_dashboard')
        else:
            # Django default User model
            if request.user.is_superuser:
                return redirect('admin_dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Thử authenticate với Django default User model
        user = authenticate(request, username=email, password=password)
        if user and user.is_superuser:
            login(request, user)
            messages.success(request, 'Đăng nhập thành công!')
            return redirect('admin_dashboard')
        
        # Nếu thất bại, thử với email làm username cho superuser
        if not user:
            # Thử tìm user theo email  
            from django.contrib.auth.models import User
            try:
                django_user = User.objects.get(email=email)
                user = authenticate(request, username=django_user.username, password=password)
                if user and user.is_superuser:
                    login(request, user)
                    messages.success(request, 'Đăng nhập thành công!')
                    return redirect('admin_dashboard')
            except User.DoesNotExist:
                pass
        
        # Thử với custom NguoiDung model
        try:
            from ..models import NguoiDung
            user = NguoiDung.objects.get(email=email)
            if user.check_password(password) and user.vai_tro == 'quan_tri_vien':
                login(request, user)
                messages.success(request, 'Đăng nhập thành công!')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Email hoặc mật khẩu không đúng, hoặc bạn không có quyền admin!')
        except:
            messages.error(request, 'Email hoặc mật khẩu không đúng!')
    
    return render(request, 'quanlytour/admin/login.html')

@login_required
@admin_required
def admin_logout(request):
    """Admin logout view"""
    logout(request)
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('admin_login')