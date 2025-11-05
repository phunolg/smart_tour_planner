from django.shortcuts import render
from quanlytour.models import Tour, LoaiTour, DiaDiem

def tour_list(request):
    query = request.GET.get('q', '')
    tours = Tour.objects.all()
    if query:
        tours = tours.filter(ten_tour__icontains=query)
    loai_tours = LoaiTour.objects.all()
    dia_diems = DiaDiem.objects.all()
    context = {
        'tours': tours,
        'query': query,
        'loai_tours': loai_tours,
        'dia_diems': dia_diems,
    }
    return render(request, 'quanlytour/common/tour_list.html', context)