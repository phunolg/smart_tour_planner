from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.core.paginator import Paginator
from datetime import datetime, timedelta
import json
from ..models import Tour, DatTour, NguoiDung, LoaiTour, DiaDiem, DanhGia, LichSuChat
from ..utils.decorators import admin_required
from ..forms.admin_forms import TourForm, LoaiTourForm, DiaDiemForm

@login_required
@admin_required
def admin_dashboard(request):
    """Dashboard admin với thống kê tổng quan"""
    # Thống kê cơ bản
    total_tours = Tour.objects.count()
    total_users = NguoiDung.objects.filter(vai_tro='khach_hang').count()
    total_bookings = DatTour.objects.count()
    pending_bookings = DatTour.objects.filter(trang_thai='cho_xac_nhan').count()
    
    # Doanh thu
    total_revenue = DatTour.objects.filter(
        trang_thai='da_xac_nhan'
    ).aggregate(total=Sum('tong_thanh_tien'))['total'] or 0
    
    # Thống kê theo tháng (6 tháng gần nhất)
    monthly_stats = []
    now = timezone.now()
    
    for i in range(6):
        month_start = (now - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i == 0:
            month_end = now
        else:
            month_end = month_start.replace(day=28) + timedelta(days=4)
            month_end = month_end - timedelta(days=month_end.day)
        
        bookings_count = DatTour.objects.filter(
            ngay_dat__range=[month_start, month_end]
        ).count()
        
        revenue = DatTour.objects.filter(
            ngay_dat__range=[month_start, month_end],
            trang_thai='da_xac_nhan'
        ).aggregate(total=Sum('tong_thanh_tien'))['total'] or 0
        
        monthly_stats.append({
            'month': f"{month_start.month}/{month_start.year}",
            'bookings': bookings_count,
            'revenue': float(revenue)
        })
    
    monthly_stats.reverse()
    
    # Top 5 tour được đặt nhiều nhất
    top_tours = Tour.objects.annotate(
        booking_count=Count('dattour')
    ).order_by('-booking_count')[:5]
    
    # Đơn hàng gần đây
    recent_bookings = DatTour.objects.select_related(
        'id_nguoi_dung', 'id_tour'
    ).order_by('-ngay_dat')[:5]
    
    context = {
        'total_tours': total_tours,
        'total_users': total_users,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'total_revenue': total_revenue,
        'monthly_stats': json.dumps(monthly_stats),
        'top_tours': top_tours,
        'recent_bookings': recent_bookings,
    }
    return render(request, 'quanlytour/admin/dashboard.html', context)

@login_required
@admin_required
def quan_ly_tour(request):
    """Quản lý tour với tìm kiếm và phân trang"""
    tours = Tour.objects.all().select_related('id_loai_tour', 'id_dia_diem')
    
    # Tìm kiếm
    search = request.GET.get('search', '')
    if search:
        tours = tours.filter(
            Q(ten_tour__icontains=search) |
            Q(id_dia_diem__ten_dia_diem__icontains=search) |
            Q(id_loai_tour__ten_loai_tour__icontains=search)
        )
    
    # Lọc theo loại tour
    loai_tour_filter = request.GET.get('loai_tour', '')
    if loai_tour_filter:
        tours = tours.filter(id_loai_tour_id=loai_tour_filter)
    
    # Lọc theo địa điểm
    dia_diem_filter = request.GET.get('dia_diem', '')
    if dia_diem_filter:
        tours = tours.filter(id_dia_diem_id=dia_diem_filter)
    
    # Phân trang
    paginator = Paginator(tours, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Data cho filter
    loai_tours = LoaiTour.objects.all()
    dia_diems = DiaDiem.objects.all()
    
    context = {
        'page_obj': page_obj,
        'loai_tours': loai_tours,
        'dia_diems': dia_diems,
        'search': search,
        'loai_tour_filter': loai_tour_filter,
        'dia_diem_filter': dia_diem_filter,
    }
    return render(request, 'quanlytour/admin/manage_tours.html', context)

@login_required
@admin_required
def them_tour(request):
    """Thêm tour mới"""
    if request.method == 'POST':
        form = TourForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm tour thành công!')
            return redirect('admin_quan_ly_tour')
        else:
            messages.error(request, 'Có lỗi trong form. Vui lòng kiểm tra lại!')
    else:
        form = TourForm()
    
    context = {'form': form}
    return render(request, 'quanlytour/admin/add_tour.html', context)

@login_required
@admin_required
def sua_tour(request, tour_id):
    """Sửa thông tin tour"""
    tour = get_object_or_404(Tour, id_tour=tour_id)
    
    if request.method == 'POST':
        form = TourForm(request.POST, instance=tour)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật tour thành công!')
            return redirect('admin_quan_ly_tour')
        else:
            messages.error(request, 'Có lỗi trong form. Vui lòng kiểm tra lại!')
    else:
        form = TourForm(instance=tour)
    
    context = {'form': form, 'tour': tour}
    return render(request, 'quanlytour/admin/edit_tour.html', context)

@login_required
@admin_required
def xoa_tour(request, tour_id):
    """Xóa tour"""
    if request.method == 'POST':
        tour = get_object_or_404(Tour, id_tour=tour_id)
        
        # Kiểm tra xem có đơn đặt tour nào không
        if DatTour.objects.filter(id_tour=tour).exists():
            return JsonResponse({
                'success': False, 
                'message': 'Không thể xóa tour đã có người đặt!'
            })
        
        tour_name = tour.ten_tour
        tour.delete()
        return JsonResponse({
            'success': True, 
            'message': f'Đã xóa tour "{tour_name}" thành công!'
        })
    
    return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'})

@login_required
@admin_required
def quan_ly_don_hang(request):
    """Quản lý đơn hàng với filter và tìm kiếm"""
    don_hangs = DatTour.objects.select_related(
        'id_nguoi_dung', 'id_tour'
    ).order_by('-ngay_dat')
    
    # Filter theo trạng thái
    status_filter = request.GET.get('status', '')
    if status_filter:
        don_hangs = don_hangs.filter(trang_thai=status_filter)
    
    # Tìm kiếm
    search = request.GET.get('search', '')
    if search:
        don_hangs = don_hangs.filter(
            Q(id_nguoi_dung__ho_va_ten__icontains=search) |
            Q(id_tour__ten_tour__icontains=search) |
            Q(id_dat_tour__icontains=search)
        )
    
    # Filter theo ngày
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        don_hangs = don_hangs.filter(ngay_dat__gte=date_from)
    if date_to:
        don_hangs = don_hangs.filter(ngay_dat__lte=date_to)
    
    # Phân trang
    paginator = Paginator(don_hangs, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search': search,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'quanlytour/admin/manage_bookings.html', context)

@login_required
@admin_required
def cap_nhat_trang_thai_don_hang(request, don_hang_id):
    """Cập nhật trạng thái đơn hàng"""
    if request.method == 'POST':
        don_hang = get_object_or_404(DatTour, id_dat_tour=don_hang_id)
        trang_thai_moi = request.POST.get('trang_thai')
        
        if trang_thai_moi in ['cho_xac_nhan', 'da_xac_nhan', 'da_huy', 'hoan_thanh']:
            don_hang.trang_thai = trang_thai_moi
            don_hang.save()
            return JsonResponse({
                'success': True, 
                'message': 'Cập nhật trạng thái thành công!'
            })
    
    return JsonResponse({'success': False, 'message': 'Dữ liệu không hợp lệ'})

@login_required
@admin_required
def chi_tiet_don_hang(request, don_hang_id):
    """Xem chi tiết đơn hàng"""
    don_hang = get_object_or_404(
        DatTour.objects.select_related('id_nguoi_dung', 'id_tour'), 
        id_dat_tour=don_hang_id
    )
    
    context = {'don_hang': don_hang}
    return render(request, 'quanlytour/admin/booking_detail.html', context)

@login_required
@admin_required
def quan_ly_nguoi_dung(request):
    """Quản lý người dùng"""
    nguoi_dungs = NguoiDung.objects.all().order_by('-ngay_tao')
    
    # Tìm kiếm
    search = request.GET.get('search', '')
    if search:
        nguoi_dungs = nguoi_dungs.filter(
            Q(ho_va_ten__icontains=search) |
            Q(email__icontains=search) |
            Q(so_dien_thoai__icontains=search)
        )
    
    # Filter theo vai trò
    role_filter = request.GET.get('role', '')
    if role_filter:
        nguoi_dungs = nguoi_dungs.filter(vai_tro=role_filter)
    
    # Phân trang
    paginator = Paginator(nguoi_dungs, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'role_filter': role_filter,
    }
    return render(request, 'quanlytour/admin/manage_users.html', context)

@login_required
@admin_required
def cap_nhat_vai_tro_nguoi_dung(request, nguoi_dung_id):
    """Cập nhật vai trò người dùng"""
    if request.method == 'POST':
        nguoi_dung = get_object_or_404(NguoiDung, id_nguoi_dung=nguoi_dung_id)
        vai_tro_moi = request.POST.get('vai_tro')
        
        if vai_tro_moi in ['khach_hang', 'quan_tri_vien']:
            nguoi_dung.vai_tro = vai_tro_moi
            nguoi_dung.save()
            return JsonResponse({
                'success': True, 
                'message': 'Cập nhật vai trò thành công!'
            })
    
    return JsonResponse({'success': False, 'message': 'Dữ liệu không hợp lệ'})

@login_required
@admin_required
def chi_tiet_nguoi_dung(request, nguoi_dung_id):
    """Xem chi tiết người dùng"""
    nguoi_dung = get_object_or_404(NguoiDung, id_nguoi_dung=nguoi_dung_id)
    
    # Lịch sử đặt tour
    dat_tours = DatTour.objects.filter(
        id_nguoi_dung=nguoi_dung
    ).select_related('id_tour').order_by('-ngay_dat')
    
    # Đánh giá đã viết
    danh_gias = DanhGia.objects.filter(
        id_nguoi_dung=nguoi_dung
    ).select_related('id_tour').order_by('-ngay_danh_gia')
    
    context = {
        'nguoi_dung': nguoi_dung,
        'dat_tours': dat_tours,
        'danh_gias': danh_gias,
    }
    return render(request, 'quanlytour/admin/user_detail.html', context)

@login_required
@admin_required
def bao_cao_thong_ke(request):
    """Báo cáo thống kê chi tiết"""
    # Thống kê tổng quan
    total_tours = Tour.objects.count()
    total_users = NguoiDung.objects.filter(vai_tro='khach_hang').count()
    total_bookings = DatTour.objects.count()
    total_revenue = DatTour.objects.filter(
        trang_thai='da_xac_nhan'
    ).aggregate(total=Sum('tong_thanh_tien'))['total'] or 0
    
    # Top tours theo doanh thu
    top_revenue_tours = Tour.objects.annotate(
        total_revenue=Sum('dattour__tong_thanh_tien', 
                         filter=Q(dattour__trang_thai='da_xac_nhan'))
    ).order_by('-total_revenue')[:10]
    
    # Top tours theo lượt đặt
    top_booking_tours = Tour.objects.annotate(
        booking_count=Count('dattour')
    ).order_by('-booking_count')[:10]
    
    # Thống kê theo tháng (12 tháng gần nhất)
    monthly_stats = []
    now = timezone.now()
    
    for i in range(12):
        month_start = (now - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i == 0:
            month_end = now
        else:
            month_end = month_start.replace(day=28) + timedelta(days=4)
            month_end = month_end - timedelta(days=month_end.day)
        
        bookings_count = DatTour.objects.filter(
            ngay_dat__range=[month_start, month_end]
        ).count()
        
        revenue = DatTour.objects.filter(
            ngay_dat__range=[month_start, month_end],
            trang_thai='da_xac_nhan'
        ).aggregate(total=Sum('tong_thanh_tien'))['total'] or 0
        
        new_users = NguoiDung.objects.filter(
            ngay_tao__range=[month_start, month_end]
        ).count()
        
        monthly_stats.append({
            'month': f"{month_start.month}/{month_start.year}",
            'bookings': bookings_count,
            'revenue': float(revenue),
            'new_users': new_users
        })
    
    monthly_stats.reverse()
    
    # Thống kê theo trạng thái đơn hàng
    booking_status_stats = DatTour.objects.values('trang_thai').annotate(
        count=Count('id_dat_tour'),
        total_amount=Sum('tong_thanh_tien')
    )
    
    # Thống kê theo loại tour
    tour_type_stats = LoaiTour.objects.annotate(
        tour_count=Count('tour'),
        booking_count=Count('tour__dattour'),
        revenue=Sum('tour__dattour__tong_thanh_tien', 
                   filter=Q(tour__dattour__trang_thai='da_xac_nhan'))
    )
    
    context = {
        'total_tours': total_tours,
        'total_users': total_users,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'top_revenue_tours': top_revenue_tours,
        'top_booking_tours': top_booking_tours,
        'monthly_stats': json.dumps(monthly_stats),
        'booking_status_stats': booking_status_stats,
        'tour_type_stats': tour_type_stats,
    }
    return render(request, 'quanlytour/admin/reports.html', context)

# Quản lý danh mục
@login_required
@admin_required
def quan_ly_loai_tour(request):
    """Quản lý loại tour"""
    loai_tours = LoaiTour.objects.annotate(
        tour_count=Count('tour')
    ).order_by('ten_loai_tour')
    
    context = {'loai_tours': loai_tours}
    return render(request, 'quanlytour/admin/manage_tour_types.html', context)

@login_required
@admin_required
def them_loai_tour(request):
    """Thêm loại tour mới"""
    if request.method == 'POST':
        form = LoaiTourForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm loại tour thành công!')
            return redirect('admin_quan_ly_loai_tour')
    else:
        form = LoaiTourForm()
    
    context = {'form': form}
    return render(request, 'quanlytour/admin/add_tour_type.html', context)

@login_required
@admin_required
def quan_ly_dia_diem(request):
    """Quản lý địa điểm"""
    dia_diems = DiaDiem.objects.annotate(
        tour_count=Count('tour')
    ).order_by('ten_dia_diem')
    
    context = {'dia_diems': dia_diems}
    return render(request, 'quanlytour/admin/manage_locations.html', context)

@login_required
@admin_required
def them_dia_diem(request):
    """Thêm địa điểm mới"""
    if request.method == 'POST':
        form = DiaDiemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm địa điểm thành công!')
            return redirect('admin_quan_ly_dia_diem')
    else:
        form = DiaDiemForm()
    
    context = {'form': form}
    return render(request, 'quanlytour/admin/add_location.html', context)

# Quản lý đánh giá
@login_required
@admin_required
def quan_ly_danh_gia(request):
    """Quản lý đánh giá"""
    danh_gias = DanhGia.objects.select_related(
        'id_nguoi_dung', 'id_tour'
    ).order_by('-ngay_danh_gia')
    
    # Filter theo điểm đánh giá
    rating_filter = request.GET.get('rating', '')
    if rating_filter:
        danh_gias = danh_gias.filter(diem_danh_gia=rating_filter)
    
    # Tìm kiếm
    search = request.GET.get('search', '')
    if search:
        danh_gias = danh_gias.filter(
            Q(id_tour__ten_tour__icontains=search) |
            Q(id_nguoi_dung__ho_va_ten__icontains=search)
        )
    
    # Phân trang
    paginator = Paginator(danh_gias, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'rating_filter': rating_filter,
        'search': search,
    }
    return render(request, 'quanlytour/admin/manage_reviews.html', context)

@login_required
@admin_required
def xoa_danh_gia(request, danh_gia_id):
    """Xóa đánh giá"""
    if request.method == 'POST':
        danh_gia = get_object_or_404(DanhGia, id_danh_gia=danh_gia_id)
        danh_gia.delete()
        return JsonResponse({
            'success': True, 
            'message': 'Đã xóa đánh giá thành công!'
        })
    
    return JsonResponse({'success': False, 'message': 'Phương thức không hợp lệ'})