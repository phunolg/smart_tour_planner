# quanlytour/views.py

from django.shortcuts import render
from .models import Tour  # Import model Tour của bạn

# Create your views here.

# def danh_sach_tour(request):
#     # 1. Lấy tất cả các đối tượng Tour từ CSDL
#     ds_tour = Tour.objects.all()

#     # 2. Tạo một "context" để gửi dữ liệu qua template
#     #    Đây là một dictionary, key là tên biến sẽ dùng trong HTML,
#     #    value là dữ liệu bạn muốn gửi.
#     context = {
#         'danh_sach': ds_tour
#     }

#     # 3. Trả về một file HTML (template) và gửi kèm context
#     return render(request, 'quanlytour/danh_sach_tour.html', context)