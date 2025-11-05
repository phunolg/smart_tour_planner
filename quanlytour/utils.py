from django.shortcuts import redirect
from django.contrib import messages

def login_required_custom(view_func):
    """Decorator: bắt buộc đăng nhập mới truy cập"""
    def wrapper(request, *args, **kwargs):
        # Hỗ trợ cả 2 tên session key
        if "nguoi_dung_id" not in request.session and "user_id" not in request.session:
            messages.error(request, "Bạn cần đăng nhập trước.")
            return redirect("login")  # hoặc "dang_nhap"
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(allowed_roles):
    """Decorator: chỉ cho phép các vai trò nhất định truy cập"""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            # Hỗ trợ cả 2 tên session key
            vai_tro = request.session.get("vai_tro") or request.session.get("user_role")
            
            if not vai_tro:
                messages.error(request, "Bạn chưa đăng nhập.")
                return redirect("login")

            if vai_tro not in allowed_roles:
                messages.error(request, "Bạn không có quyền truy cập trang này.")
                return redirect("danh_sach_tour")

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

