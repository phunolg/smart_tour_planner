from django.db import models

# Bảng `loai_tour`
class LoaiTour(models.Model):
    id_loai_tour = models.AutoField(primary_key=True)
    ten_loai_tour = models.CharField(max_length=100, unique=True)
    mo_ta = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.ten_loai_tour

# Bảng `dia_diem`
class DiaDiem(models.Model):
    id_dia_diem = models.AutoField(primary_key=True)
    ten_dia_diem = models.CharField(max_length=100)
    quoc_gia = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.ten_dia_diem

# Bảng `nguoi_dung`
class NguoiDung(models.Model):
    id_nguoi_dung = models.AutoField(primary_key=True)
    ho_va_ten = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    mat_khau_hash = models.CharField(max_length=255)
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True)
    vai_tro = models.CharField(max_length=20, default='khach_hang') # ENUM sẽ được xử lý tốt hơn sau
    ngay_tao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ho_va_ten

# Bảng `tour`
class Tour(models.Model):
    id_tour = models.AutoField(primary_key=True)
    ten_tour = models.CharField(max_length=255)
    mo_ta_chi_tiet = models.TextField(blank=True, null=True)
    lich_trinh = models.TextField(blank=True, null=True)
    gia_tour = models.DecimalField(max_digits=12, decimal_places=0) # Sửa decimal_places=0 để khớp với giá tiền VNĐ
    so_ngay_di = models.IntegerField()
    ngay_khoi_hanh = models.DateField(blank=True, null=True)
    so_cho_toi_da = models.IntegerField(blank=True, null=True)
    url_hinh_anh = models.CharField(max_length=255, blank=True, null=True)
    # Khóa ngoại
    id_loai_tour = models.ForeignKey(LoaiTour, on_delete=models.SET_NULL, null=True, db_column='id_loai_tour')
    id_dia_diem = models.ForeignKey(DiaDiem, on_delete=models.SET_NULL, null=True, db_column='id_dia_diem')

    def __str__(self):
        return self.ten_tour

# Bảng `dat_tour`
class DatTour(models.Model):
    id_dat_tour = models.AutoField(primary_key=True)
    id_nguoi_dung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, db_column='id_nguoi_dung')
    id_tour = models.ForeignKey(Tour, on_delete=models.CASCADE, db_column='id_tour')
    ngay_dat = models.DateTimeField(auto_now_add=True)
    so_luong_khach = models.IntegerField()
    tong_thanh_tien = models.DecimalField(max_digits=14, decimal_places=0)
    trang_thai = models.CharField(max_length=20, default='cho_xac_nhan')

    def __str__(self):
        return f"Đơn #{self.id_dat_tour} của {self.id_nguoi_dung.ho_va_ten}"

# Bảng `danh_gia`
class DanhGia(models.Model):
    id_danh_gia = models.AutoField(primary_key=True)
    id_nguoi_dung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, db_column='id_nguoi_dung')
    id_tour = models.ForeignKey(Tour, on_delete=models.CASCADE, db_column='id_tour')
    diem_danh_gia = models.IntegerField()
    noi_dung_binh_luan = models.TextField(blank=True, null=True)
    ngay_danh_gia = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Đánh giá cho {self.id_tour.ten_tour}"

# Bảng `lich_su_chat`
class LichSuChat(models.Model):
    id_chat = models.AutoField(primary_key=True)
    id_phien_chat = models.CharField(max_length=100)
    id_nguoi_dung = models.ForeignKey(NguoiDung, on_delete=models.SET_NULL, blank=True, null=True, db_column='id_nguoi_dung')
    nguoi_gui = models.CharField(max_length=20)
    noi_dung_tin_nhan = models.TextField()
    thoi_gian_gui = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Tin nhắn trong phiên {self.id_phien_chat}"