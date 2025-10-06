from django import forms
from ..models import Tour, LoaiTour, DiaDiem, NguoiDung

class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        fields = [
            'ten_tour', 'mo_ta_chi_tiet', 'lich_trinh', 'gia_tour',
            'so_ngay_di', 'ngay_khoi_hanh', 'so_cho_toi_da', 
            'url_hinh_anh', 'id_loai_tour', 'id_dia_diem'
        ]
        widgets = {
            'ten_tour': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên tour'
            }),
            'mo_ta_chi_tiet': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Mô tả chi tiết về tour'
            }),
            'lich_trinh': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Lịch trình tour theo từng ngày'
            }),
            'gia_tour': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Giá tour (VNĐ)'
            }),
            'so_ngay_di': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Số ngày đi tour'
            }),
            'ngay_khoi_hanh': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'so_cho_toi_da': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Số chỗ tối đa'
            }),
            'url_hinh_anh': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'URL hình ảnh tour'
            }),
            'id_loai_tour': forms.Select(attrs={
                'class': 'form-control'
            }),
            'id_dia_diem': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'ten_tour': 'Tên tour',
            'mo_ta_chi_tiet': 'Mô tả chi tiết',
            'lich_trinh': 'Lịch trình',
            'gia_tour': 'Giá tour (VNĐ)',
            'so_ngay_di': 'Số ngày đi',
            'ngay_khoi_hanh': 'Ngày khởi hành',
            'so_cho_toi_da': 'Số chỗ tối đa',
            'url_hinh_anh': 'URL hình ảnh',
            'id_loai_tour': 'Loại tour',
            'id_dia_diem': 'Địa điểm',
        }

    def clean_gia_tour(self):
        gia_tour = self.cleaned_data.get('gia_tour')
        if gia_tour and gia_tour <= 0:
            raise forms.ValidationError('Giá tour phải lớn hơn 0')
        return gia_tour

    def clean_so_ngay_di(self):
        so_ngay_di = self.cleaned_data.get('so_ngay_di')
        if so_ngay_di and so_ngay_di <= 0:
            raise forms.ValidationError('Số ngày đi phải lớn hơn 0')
        return so_ngay_di

    def clean_so_cho_toi_da(self):
        so_cho_toi_da = self.cleaned_data.get('so_cho_toi_da')
        if so_cho_toi_da and so_cho_toi_da <= 0:
            raise forms.ValidationError('Số chỗ tối đa phải lớn hơn 0')
        return so_cho_toi_da

class LoaiTourForm(forms.ModelForm):
    class Meta:
        model = LoaiTour
        fields = ['ten_loai_tour', 'mo_ta']
        widgets = {
            'ten_loai_tour': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên loại tour'
            }),
            'mo_ta': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Mô tả về loại tour này'
            }),
        }
        labels = {
            'ten_loai_tour': 'Tên loại tour',
            'mo_ta': 'Mô tả',
        }

class DiaDiemForm(forms.ModelForm):
    class Meta:
        model = DiaDiem
        fields = ['ten_dia_diem', 'quoc_gia']
        widgets = {
            'ten_dia_diem': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên địa điểm'
            }),
            'quoc_gia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên quốc gia'
            }),
        }
        labels = {
            'ten_dia_diem': 'Tên địa điểm',
            'quoc_gia': 'Quốc gia',
        }

class UserForm(forms.ModelForm):
    class Meta:
        model = NguoiDung
        fields = ['ho_va_ten', 'email', 'so_dien_thoai', 'vai_tro']
        widgets = {
            'ho_va_ten': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Họ và tên'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email'
            }),
            'so_dien_thoai': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Số điện thoại'
            }),
            'vai_tro': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'ho_va_ten': 'Họ và tên',
            'email': 'Email',
            'so_dien_thoai': 'Số điện thoại',
            'vai_tro': 'Vai trò',
        }