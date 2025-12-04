from django.db.models import Q
from django.shortcuts import render, get_object_or_404

from ...models import Tour, DiaDiem, LoaiTour

def danh_sach_tour_view(request):
    tour_queryset = Tour.objects.select_related("id_loai_tour", "id_dia_diem")
    dia_diems = list(DiaDiem.objects.order_by("ten_dia_diem"))
    loai_tours = list(LoaiTour.objects.order_by("ten_loai_tour"))
    keyword = request.GET.get("q", "").strip()
    location_id = request.GET.get("location", "").strip()
    type_id = request.GET.get("tour_type", "").strip()

    filters = []
    if keyword:
        keyword_filter = (
            Q(id_dia_diem__ten_dia_diem__icontains=keyword)
            | Q(id_loai_tour__ten_loai_tour__icontains=keyword)
            | Q(ten_tour__icontains=keyword)
        )
        filters.append(keyword_filter)

    selected_location = None
    if location_id.isdigit():
        filters.append(Q(id_dia_diem_id=int(location_id)))
        selected_location = next(
            (item for item in dia_diems if str(item.id_dia_diem) == location_id),
            None,
        )

    selected_type = None
    if type_id.isdigit():
        filters.append(Q(id_loai_tour_id=int(type_id)))
        selected_type = next(
            (item for item in loai_tours if str(item.id_loai_tour) == type_id),
            None,
        )

    for condition in filters:
        tour_queryset = tour_queryset.filter(condition)

    tours = tour_queryset.order_by("ngay_khoi_hanh", "ten_tour")
    results_count = tours.count()
    has_filters = bool(keyword or selected_location or selected_type)

    applied_filters = []
    if keyword:
        applied_filters.append({"label": f'Từ khóa: "{keyword}"'})
    if selected_location:
        applied_filters.append({"label": f"Địa điểm: {selected_location.ten_dia_diem}"})
    if selected_type:
        applied_filters.append({"label": f"Loại tour: {selected_type.ten_loai_tour}"})

    context = {
        "tours": tours,
        "keyword": keyword,
        "selected_location_id": location_id if location_id.isdigit() else "",
        "selected_type_id": type_id if type_id.isdigit() else "",
        "dia_diems": dia_diems,
        "loai_tours": loai_tours,
        "results_count": results_count,
        "has_filters": has_filters,
        "applied_filters": applied_filters,
    }

    return render(request, "quanlytour/customer/danh_sach_tour.html", context)

def chi_tiet_tour_view(request, tour_id):
    tour = get_object_or_404(Tour, id_tour=tour_id)
    return render(request, "quanlytour/customer/chi_tiet_tour.html", {"tour": tour})
