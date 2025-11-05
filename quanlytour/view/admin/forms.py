from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User
from quanlytour.models import Tour, LoaiTour, DiaDiem, DatTour, NguoiDung

class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        fields = [
            'ten_tour', 'mo_ta_chi_tiet', 'lich_trinh', 'gia_tour', 
            'so_ngay_di', 'ngay_khoi_hanh', 'so_cho_toi_da', 'url_hinh_anh',
            'id_loai_tour', 'id_dia_diem'
        ]
        widgets = {
            'ten_tour': forms.TextInput(attrs={'class': 'form-control'}),
            'mo_ta_chi_tiet': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'lich_trinh': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'gia_tour': forms.NumberInput(attrs={'class': 'form-control'}),
            'so_ngay_di': forms.NumberInput(attrs={'class': 'form-control'}),
            'ngay_khoi_hanh': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'so_cho_toi_da': forms.NumberInput(attrs={'class': 'form-control'}),
            'url_hinh_anh': forms.URLInput(attrs={'class': 'form-control'}),
            'id_loai_tour': forms.Select(attrs={'class': 'form-select'}),
            'id_dia_diem': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'ten_tour': 'Tên Tour',
            'mo_ta_chi_tiet': 'Mô tả chi tiết',
            'lich_trinh': 'Lịch trình',
            'gia_tour': 'Giá Tour',
            'so_ngay_di': 'Số ngày đi',
            'ngay_khoi_hanh': 'Ngày khởi hành',
            'so_cho_toi_da': 'Số chỗ tối đa',
            'url_hinh_anh': 'URL Hình ảnh',
            'id_loai_tour': 'Loại Tour',
            'id_dia_diem': 'Địa điểm',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['id_loai_tour'].queryset = LoaiTour.objects.all()
        self.fields['id_dia_diem'].queryset = DiaDiem.objects.all()
        self.fields['id_loai_tour'].empty_label = "-- Chọn loại tour --"
        self.fields['id_dia_diem'].empty_label = "-- Chọn địa điểm --"


class UserAdminCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class UserAdminChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
        self.fields['username'].widget.attrs['readonly'] = True


class OrderForm(forms.ModelForm):
    class Meta:
        model = DatTour
        fields = ['id_nguoi_dung', 'id_tour', 'so_luong_khach', 'tong_thanh_tien', 'trang_thai']
        widgets = {
            'id_nguoi_dung': forms.Select(attrs={'class': 'form-select'}),
            'id_tour': forms.Select(attrs={'class': 'form-select'}),
            'so_luong_khach': forms.NumberInput(attrs={'class': 'form-control'}),
            'tong_thanh_tien': forms.NumberInput(attrs={'class': 'form-control'}),
            'trang_thai': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'id_nguoi_dung': 'Khách hàng',
            'id_tour': 'Tour',
            'so_luong_khach': 'Số lượng khách',
            'tong_thanh_tien': 'Tổng thành tiền',
            'trang_thai': 'Trạng thái',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['id_nguoi_dung'].queryset = NguoiDung.objects.all()
        self.fields['id_tour'].queryset = Tour.objects.all()
        self.fields['id_nguoi_dung'].label_from_instance = lambda obj: f"{obj.ho_va_ten} ({obj.email})"
        self.fields['id_tour'].label_from_instance = lambda obj: obj.ten_tour
        self.fields['trang_thai'].widget.choices = [
            ('cho_xac_nhan', 'Chờ xác nhận'),
            ('da_xac_nhan', 'Đã xác nhận'),
            ('da_huy', 'Đã hủy'),
        ]
