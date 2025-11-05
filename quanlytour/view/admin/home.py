from django.shortcuts import render
from django.db.models import Sum
from django.contrib.auth.models import User
from quanlytour.models import Tour, DatTour
from quanlytour.view.admin.utils import admin_required

@admin_required
def admin_home(request):
    total_tours = Tour.objects.count()
    total_orders = DatTour.objects.count()
    total_users = User.objects.filter(is_staff=False).count()
    # Assuming 'tong_thanh_tien' is the field for total price in DatTour model
    total_revenue = DatTour.objects.aggregate(total=Sum('tong_thanh_tien'))['total'] or 0

    context = {
        'total_tours': total_tours,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
    }
    return render(request, 'quanlytour/admin/admin_home.html', context)

