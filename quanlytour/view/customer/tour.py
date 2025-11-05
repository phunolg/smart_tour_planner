from django.shortcuts import render, get_object_or_404
from ...models import Tour

def danh_sach_tour_view(request):
    tours = Tour.objects.all()
    return render(request, "quanlytour/customer/danh_sach_tour.html", {"tours": tours})

def chi_tiet_tour_view(request, tour_id):
    tour = get_object_or_404(Tour, id_tour=tour_id)
    return render(request, "quanlytour/customer/chi_tiet_tour.html", {"tour": tour})
