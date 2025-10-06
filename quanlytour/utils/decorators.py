from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_required(view_func):
    """Decorator kiểm tra quyền admin"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('admin_login')
        
        # Kiểm tra xem user có phải là NguoiDung model không
        if hasattr(request.user, 'vai_tro'):
            # Sử dụng custom NguoiDung model
            if request.user.vai_tro != 'quan_tri_vien':
                messages.error(request, 'Bạn không có quyền truy cập admin!')
                return redirect('admin_login')
        else:
            # Sử dụng Django default User model - kiểm tra superuser
            if not request.user.is_superuser:
                messages.error(request, 'Bạn không có quyền truy cập admin!')
                return redirect('admin_login')
        
        return view_func(request, *args, **kwargs)
    return wrapper

def customer_required(view_func):
    """Decorator kiểm tra quyền khách hàng"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('admin_login')
        
        # Kiểm tra xem user có phải là NguoiDung model không
        if hasattr(request.user, 'vai_tro'):
            if request.user.vai_tro not in ['khach_hang', 'quan_tri_vien']:
                messages.error(request, 'Bạn không có quyền truy cập!')
                return redirect('admin_login')
        else:
            # Django default user - cho phép staff và superuser
            if not (request.user.is_staff or request.user.is_superuser):
                messages.error(request, 'Bạn không có quyền truy cập!')
                return redirect('admin_login')
        
        return view_func(request, *args, **kwargs)
    return wrapper