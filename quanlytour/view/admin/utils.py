from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.models import User
from quanlytour.models import NguoiDung

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.session.get('user_role') != 'admin':
            messages.error(request, 'Bạn không có quyền truy cập chức năng này!')
            return redirect('login')
        
        # Ensure request.user is set properly for admin users
        if hasattr(request, 'user') and request.user.is_anonymous:
            # Get the user from session if available
            user_id = request.session.get('user_id')
            if user_id:
                try:
                    # First get NguoiDung, then find corresponding Django User
                    nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=user_id)
                    django_user = User.objects.get(username=nguoi_dung.email)
                    request.user = django_user
                except (NguoiDung.DoesNotExist, User.DoesNotExist):
                    pass
        
        return view_func(request, *args, **kwargs)
    return wrapper