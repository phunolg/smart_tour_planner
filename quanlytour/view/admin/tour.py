from django.shortcuts import render, get_object_or_404, redirect
from quanlytour.models import Tour
from .forms import TourForm
from quanlytour.view.admin.utils import admin_required

@admin_required
def tour_list(request):
    tours = Tour.objects.all().order_by('-id_tour')
    return render(request, 'quanlytour/admin/tour_list.html', {'tours': tours})


@admin_required
def tour_catalog(request):
    """Hiển thị lưới tour theo phong cách khách hàng để admin dễ preview."""
    tours = Tour.objects.all().order_by('ngay_khoi_hanh', 'ten_tour')
    context = {
        'tours': tours,
    }
    return render(request, 'quanlytour/admin/tour_catalog.html', context)

@admin_required
def tour_create(request):
    if request.method == 'POST':
        form = TourForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_tour_list')
    else:
        form = TourForm()
    return render(request, 'quanlytour/admin/tour_form.html', {'form': form})

@admin_required
def tour_update(request, tour_id):
    tour = get_object_or_404(Tour, pk=tour_id)
    if request.method == 'POST':
        form = TourForm(request.POST, instance=tour)
        if form.is_valid():
            form.save()
            return redirect('admin_tour_list')
    else:
        form = TourForm(instance=tour)
    return render(request, 'quanlytour/admin/tour_form.html', {'form': form})

@admin_required
def tour_delete(request, tour_id):
    tour = get_object_or_404(Tour, pk=tour_id)
    if request.method == 'POST':
        tour.delete()
        return redirect('admin_tour_list')
    return render(request, 'quanlytour/admin/tour_confirm_delete.html', {'tour': tour})

