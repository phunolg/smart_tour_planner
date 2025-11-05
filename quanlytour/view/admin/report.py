from django.shortcuts import render
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.contrib.auth.models import User
from quanlytour.models import Tour, DatTour
from quanlytour.view.admin.utils import admin_required
import json
from datetime import datetime

@admin_required
def report_dashboard(request):
    # General Stats
    total_tours = Tour.objects.count()
    total_orders = DatTour.objects.count()
    total_users = User.objects.filter(is_staff=False).count()
    total_revenue = DatTour.objects.filter(trang_thai='da_xac_nhan').aggregate(total=Sum('tong_thanh_tien'))['total'] or 0

    # Order Status Stats for Pie Chart
    status_stats = DatTour.objects.values('trang_thai').annotate(count=Count('id_dat_tour')).order_by('trang_thai')
    status_labels = [s['trang_thai'] for s in status_stats]
    status_counts = [s['count'] for s in status_stats]

    # Monthly Revenue for Bar Chart (current year)
    current_year = datetime.now().year
    revenue_by_month = DatTour.objects.filter(ngay_dat__year=current_year, trang_thai='da_xac_nhan') \
        .annotate(month=TruncMonth('ngay_dat')) \
        .values('month') \
        .annotate(total_revenue=Sum('tong_thanh_tien')) \
        .order_by('month')

    revenue_labels = [r['month'].strftime('%b') for r in revenue_by_month]
    revenue_data = [float(r['total_revenue']) for r in revenue_by_month]


    context = {
        'total_tours': total_tours,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_counts),
        'revenue_labels': json.dumps(revenue_labels),
        'revenue_data': json.dumps(revenue_data),
    }
    return render(request, 'quanlytour/admin/report_dashboard.html', context)
