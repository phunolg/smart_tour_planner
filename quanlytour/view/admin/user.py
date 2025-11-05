from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from .forms import UserAdminCreationForm, UserAdminChangeForm
from quanlytour.view.admin.utils import admin_required

@admin_required
def user_list(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'quanlytour/admin/user_list.html', {'users': users})

@admin_required
def user_create(request):
    if request.method == 'POST':
        form = UserAdminCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_user_list')
    else:
        form = UserAdminCreationForm()
    return render(request, 'quanlytour/admin/user_form.html', {'form': form})

@admin_required
def user_update(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = UserAdminChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('admin_user_list')
    else:
        form = UserAdminChangeForm(instance=user)
    return render(request, 'quanlytour/admin/user_form.html', {'form': form})

@admin_required
def user_delete(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        user.delete()
        return redirect('admin_user_list')
    return render(request, 'quanlytour/admin/user_confirm_delete.html', {'user': user})