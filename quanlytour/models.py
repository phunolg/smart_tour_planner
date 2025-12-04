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
# This model is no longer used for authentication, Django's built-in User model is used instead.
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
    TRANG_THAI_CHOICES = [
        ('cho_xac_nhan', 'Chờ xác nhận'),
        ('da_xac_nhan', 'Đã xác nhận'),
        ('hoan_thanh', 'Hoàn thành'),
        ('da_huy', 'Đã hủy'),
    ]

    PHUONG_THUC_THANH_TOAN_CHOICES = [
        ('tien_mat', 'Thanh toán trực tiếp tại văn phòng'),
        ('chuyen_khoan', 'Chuyển khoản ngân hàng'),
        ('the_tin_dung', 'Thẻ tín dụng/Ghi nợ'),
        ('vi_dien_tu', 'Ví điện tử (Momo, ZaloPay, VNPay,...)'),
    ]

    TRANG_THAI_THANH_TOAN_CHOICES = [
        ('cho_thanh_toan', 'Chờ thanh toán'),
        ('dat_coc', 'Đã đặt cọc'),
        ('da_thanh_toan', 'Đã thanh toán toàn bộ'),
    ]

    id_dat_tour = models.AutoField(primary_key=True)
    id_nguoi_dung = models.ForeignKey(NguoiDung, on_delete=models.CASCADE, db_column='id_nguoi_dung')
    id_tour = models.ForeignKey(Tour, on_delete=models.CASCADE, db_column='id_tour')
    ngay_dat = models.DateTimeField(auto_now_add=True)
    so_luong_khach = models.IntegerField()
    tong_thanh_tien = models.DecimalField(max_digits=14, decimal_places=0)
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='cho_xac_nhan')
    phuong_thuc_thanh_toan = models.CharField(max_length=30, choices=PHUONG_THUC_THANH_TOAN_CHOICES, default='chuyen_khoan')
    trang_thai_thanh_toan = models.CharField(max_length=30, choices=TRANG_THAI_THANH_TOAN_CHOICES, default='cho_thanh_toan')
    ma_giao_dich = models.CharField(max_length=100, blank=True, null=True)
    ghi_chu_thanh_toan = models.CharField(max_length=255, blank=True, null=True)

    # New fields for tracking actions - using Django's built-in User model for admin actions
    nguoi_xac_nhan = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='don_hang_xac_nhan')
    ngay_xac_nhan = models.DateTimeField(null=True, blank=True)
    nguoi_hoan_thanh = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='don_hang_hoan_thanh')
    ngay_hoan_thanh = models.DateTimeField(null=True, blank=True)
    ly_do_huy = models.CharField(max_length=255, blank=True, null=True)
    nguoi_huy = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='don_hang_huy')
    ngay_huy = models.DateTimeField(null=True, blank=True)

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