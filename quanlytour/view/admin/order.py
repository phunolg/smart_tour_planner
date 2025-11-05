from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Case, When
from django.views.decorators.csrf import csrf_exempt

from quanlytour.models import DatTour
from .forms import OrderForm
from quanlytour.view.admin.utils import admin_required

User = get_user_model()


@admin_required
def order_list(request):
    status_order = Case(
        When(trang_thai='cho_xac_nhan', then=1),
        When(trang_thai='da_xac_nhan', then=2),
        When(trang_thai='da_huy', then=3),
        When(trang_thai='hoan_thanh', then=4),
        default=5
    )
    orders = DatTour.objects.select_related('id_nguoi_dung', 'id_tour').all().annotate(
        status_order=status_order
    ).order_by('status_order', 'id_dat_tour')
    return render(request, 'quanlytour/admin/order_list.html', {'orders': orders})

@admin_required
def order_create(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_order_list')
    else:
        form = OrderForm()
    return render(request, 'quanlytour/admin/order_form.html', {'form': form})

@admin_required
def order_update(request, order_id):
    order = get_object_or_404(DatTour, pk=order_id)
    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            return redirect('admin_order_list')
    else:
        form = OrderForm(instance=order)
    return render(request, 'quanlytour/admin/order_form.html', {'form': form})

@admin_required
def order_delete(request, order_id):
    order = get_object_or_404(DatTour, pk=order_id)
    if request.method == 'POST':
        order.delete()
        return redirect('admin_order_list')
    return render(request, 'quanlytour/admin/order_confirm_delete.html', {'order': order})


@csrf_exempt
@admin_required
def confirm_order(request, order_id):
    try:
        print(f"confirm_order called with method: {request.method}")
        print(f"Request user: {request.user}, is_anonymous: {request.user.is_anonymous}")
        print(f"Session data: user_id={request.session.get('user_id')}, user_role={request.session.get('user_role')}")
        
        if request.method == 'POST':
            order = get_object_or_404(DatTour, pk=order_id)
            print(f"Order found: {order}, status: {order.trang_thai}")
            
            if order.trang_thai == 'cho_xac_nhan':
                order.trang_thai = 'da_xac_nhan'
                
                # Get or create Django User for the logged-in NguoiDung
                user_id = request.session.get('user_id')
                if user_id:
                    from quanlytour.models import NguoiDung
                    try:
                        nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=user_id)
                        # Get or create corresponding Django User
                        django_user, created = User.objects.get_or_create(
                            username=nguoi_dung.email,
                            defaults={
                                'email': nguoi_dung.email,
                                'first_name': nguoi_dung.ho_va_ten,
                                'is_staff': True if nguoi_dung.vai_tro == 'admin' else False,
                                'is_active': True
                            }
                        )
                        current_user = django_user
                    except NguoiDung.DoesNotExist:
                        # Fallback
                        current_user, created = User.objects.get_or_create(
                            username='admin',
                            defaults={'is_staff': True, 'is_superuser': True}
                        )
                else:
                    # Fallback
                    current_user, created = User.objects.get_or_create(
                        username='admin',
                        defaults={'is_staff': True, 'is_superuser': True}
                    )
                
                order.nguoi_xac_nhan = current_user
                order.ngay_xac_nhan = timezone.now()
                order.save(update_fields=['trang_thai', 'nguoi_xac_nhan', 'ngay_xac_nhan'])

                response_data = {
                    'status': 'success',
                    'new_status': 'Đã xác nhận',
                    'action_by': str(order.nguoi_xac_nhan),
                    'action_at': order.ngay_xac_nhan.strftime('%H:%M:%S %d/%m/%Y'),
                    'message': 'Đã xác nhận đơn hàng.'
                }
                print(f"Returning success response: {response_data}")
                return JsonResponse(response_data)
            else:
                print(f"Order status is not 'cho_xac_nhan': {order.trang_thai}")
                return JsonResponse({'status': 'error', 'message': f'Đơn hàng đang ở trạng thái: {order.trang_thai}'}, status=400)
                
        print("Method is not POST")
        return JsonResponse({'status': 'error', 'message': 'Only POST method allowed.'}, status=405)
        
    except Exception as e:
        print(f"Exception in confirm_order: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'status': 'error', 'message': f'Server error: {str(e)}'}, status=500)


@csrf_exempt
@admin_required
def complete_order(request, order_id):
    try:
        print(f"complete_order called with method: {request.method}")
        print(f"Session data: user_id={request.session.get('user_id')}, user_role={request.session.get('user_role')}")
        
        if request.method == 'POST':
            order = get_object_or_404(DatTour, pk=order_id)
            print(f"Order found: {order}, status: {order.trang_thai}")
            
            if order.trang_thai == 'da_xac_nhan':
                order.trang_thai = 'hoan_thanh'
                
                # Get or create Django User for the logged-in NguoiDung
                user_id = request.session.get('user_id')
                if user_id:
                    from quanlytour.models import NguoiDung
                    try:
                        nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=user_id)
                        # Get or create corresponding Django User
                        django_user, created = User.objects.get_or_create(
                            username=nguoi_dung.email,
                            defaults={
                                'email': nguoi_dung.email,
                                'first_name': nguoi_dung.ho_va_ten,
                                'is_staff': True if nguoi_dung.vai_tro == 'admin' else False,
                                'is_active': True
                            }
                        )
                        current_user = django_user
                    except NguoiDung.DoesNotExist:
                        # Fallback
                        current_user, created = User.objects.get_or_create(
                            username='admin',
                            defaults={'is_staff': True, 'is_superuser': True}
                        )
                else:
                    # Fallback
                    current_user, created = User.objects.get_or_create(
                        username='admin',
                        defaults={'is_staff': True, 'is_superuser': True}
                    )
                
                order.nguoi_hoan_thanh = current_user
                order.ngay_hoan_thanh = timezone.now()
                order.save(update_fields=['trang_thai', 'nguoi_hoan_thanh', 'ngay_hoan_thanh'])

                return JsonResponse({
                    'status': 'success',
                    'new_status': 'Hoàn thành',
                    'action_by': str(order.nguoi_hoan_thanh),
                    'action_at': order.ngay_hoan_thanh.strftime('%H:%M:%S %d/%m/%Y'),
                    'message': 'Đã hoàn thành đơn hàng.'
                })
            else:
                return JsonResponse({'status': 'error', 'message': 'Đơn hàng phải được xác nhận trước.'}, status=400)
                
        return JsonResponse({'status': 'error', 'message': 'Only POST method allowed.'}, status=405)
        
    except Exception as e:
        print(f"Exception in complete_order: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'status': 'error', 'message': f'Server error: {str(e)}'}, status=500)


@csrf_exempt
@admin_required
def cancel_order(request, order_id):
    try:
        print(f"cancel_order called with method: {request.method}")
        print(f"Session data: user_id={request.session.get('user_id')}, user_role={request.session.get('user_role')}")
        
        if request.method == 'POST':
            order = get_object_or_404(DatTour, pk=order_id)
            ly_do_huy = request.POST.get('reason', '')
            print(f"Order found: {order}, status: {order.trang_thai}, reason: {ly_do_huy}")
            
            if order.trang_thai in ['cho_xac_nhan', 'da_xac_nhan']:
                order.trang_thai = 'da_huy'
                order.ly_do_huy = ly_do_huy
                
                # Get or create Django User for the logged-in NguoiDung
                user_id = request.session.get('user_id')
                if user_id:
                    from quanlytour.models import NguoiDung
                    try:
                        nguoi_dung = NguoiDung.objects.get(id_nguoi_dung=user_id)
                        # Get or create corresponding Django User
                        django_user, created = User.objects.get_or_create(
                            username=nguoi_dung.email,
                            defaults={
                                'email': nguoi_dung.email,
                                'first_name': nguoi_dung.ho_va_ten,
                                'is_staff': True if nguoi_dung.vai_tro == 'admin' else False,
                                'is_active': True
                            }
                        )
                        current_user = django_user
                    except NguoiDung.DoesNotExist:
                        # Fallback
                        current_user, created = User.objects.get_or_create(
                            username='admin',
                            defaults={'is_staff': True, 'is_superuser': True}
                        )
                else:
                    # Fallback
                    current_user, created = User.objects.get_or_create(
                        username='admin',
                        defaults={'is_staff': True, 'is_superuser': True}
                    )
                
                order.nguoi_huy = current_user
                order.ngay_huy = timezone.now()
                order.save(update_fields=['trang_thai', 'nguoi_huy', 'ngay_huy', 'ly_do_huy'])

                return JsonResponse({
                    'status': 'success',
                    'new_status': 'Đã hủy',
                    'action_by': str(order.nguoi_huy),
                    'action_at': order.ngay_huy.strftime('%H:%M:%S %d/%m/%Y'),
                    'message': f'Đã hủy đơn hàng. Lý do: {ly_do_huy or "Không có lý do cụ thể"}'
                })
            else:
                return JsonResponse({'status': 'error', 'message': 'Đơn hàng không thể hủy.'}, status=400)
                
        return JsonResponse({'status': 'error', 'message': 'Only POST method allowed.'}, status=405)
        
    except Exception as e:
        print(f"Exception in cancel_order: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'status': 'error', 'message': f'Server error: {str(e)}'}, status=500)


@admin_required
def get_order_action_details(request, order_id):
    try:
        order = get_object_or_404(DatTour, pk=order_id)
        
        # Get the latest action based on order status
        if order.trang_thai == 'da_xac_nhan' and order.nguoi_xac_nhan:
            details = {
                'user': str(order.nguoi_xac_nhan),
                'time': order.ngay_xac_nhan.strftime('%H:%M:%S %d/%m/%Y') if order.ngay_xac_nhan else '',
                'message': 'Đã xác nhận đơn hàng.'
            }
        elif order.trang_thai == 'hoan_thanh' and order.nguoi_hoan_thanh:
            details = {
                'user': str(order.nguoi_hoan_thanh),
                'time': order.ngay_hoan_thanh.strftime('%H:%M:%S %d/%m/%Y') if order.ngay_hoan_thanh else '',
                'message': 'Đã hoàn thành đơn hàng.'
            }
        elif order.trang_thai == 'da_huy' and order.nguoi_huy:
            details = {
                'user': str(order.nguoi_huy),
                'time': order.ngay_huy.strftime('%H:%M:%S %d/%m/%Y') if order.ngay_huy else '',
                'message': f'Đã hủy đơn hàng. Lý do: {order.ly_do_huy or "Không có lý do cụ thể"}'
            }
        else:
            details = {'error': 'Không tìm thấy lịch sử cho đơn hàng này.'}
        
        return JsonResponse(details)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)