from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("quanlytour", "0002_dattour_ly_do_huy_dattour_ngay_hoan_thanh_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="dattour",
            name="ghi_chu_thanh_toan",
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
        migrations.AddField(
            model_name="dattour",
            name="ma_giao_dich",
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name="dattour",
            name="phuong_thuc_thanh_toan",
            field=models.CharField(
                choices=[
                    ("tien_mat", "Thanh toán trực tiếp tại văn phòng"),
                    ("chuyen_khoan", "Chuyển khoản ngân hàng"),
                    ("the_tin_dung", "Thẻ tín dụng/Ghi nợ"),
                    ("vi_dien_tu", "Ví điện tử (Momo, ZaloPay, VNPay,...)")
                ],
                default="chuyen_khoan",
                max_length=30,
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="dattour",
            name="trang_thai_thanh_toan",
            field=models.CharField(
                choices=[
                    ("cho_thanh_toan", "Chờ thanh toán"),
                    ("dat_coc", "Đã đặt cọc"),
                    ("da_thanh_toan", "Đã thanh toán toàn bộ"),
                ],
                default="cho_thanh_toan",
                max_length=30,
            ),
        ),
    ]
