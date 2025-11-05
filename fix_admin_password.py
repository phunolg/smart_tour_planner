"""
Script để sửa/kiểm tra mật khẩu admin
Chạy: python fix_admin_password.py
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tour_planner.settings')
django.setup()

from quanlytour.models import NguoiDung
from django.contrib.auth.hashers import make_password, check_password

def fix_admin_password():
    print("=" * 50)
    print("KIỂM TRA VÀ SỬA MẬT KHẨU ADMIN")
    print("=" * 50)
    
    # Lấy danh sách admin
    admins = NguoiDung.objects.filter(vai_tro='admin')
    
    if not admins.exists():
        print("\n❌ Không tìm thấy tài khoản admin nào!")
        print("\n📝 Tạo tài khoản admin mới:")
        
        email = input("Email admin: ").strip()
        ho_va_ten = input("Họ và tên: ").strip()
        mat_khau = input("Mật khẩu: ").strip()
        so_dien_thoai = input("Số điện thoại (optional): ").strip() or None
        
        admin = NguoiDung.objects.create(
            email=email,
            ho_va_ten=ho_va_ten,
            mat_khau_hash=make_password(mat_khau),
            so_dien_thoai=so_dien_thoai,
            vai_tro='admin'
        )
        print(f"\n✅ Đã tạo admin: {admin.email}")
        return
    
    print(f"\n📋 Tìm thấy {admins.count()} tài khoản admin:\n")
    
    for idx, admin in enumerate(admins, 1):
        print(f"{idx}. Email: {admin.email}")
        print(f"   Họ tên: {admin.ho_va_ten}")
        print(f"   ID: {admin.id_nguoi_dung}")
        
        # Kiểm tra xem mật khẩu đã hash chưa
        if admin.mat_khau_hash.startswith('pbkdf2_sha256$') or \
           admin.mat_khau_hash.startswith('argon2') or \
           admin.mat_khau_hash.startswith('bcrypt'):
            print(f"   ✅ Mật khẩu đã được hash")
        else:
            print(f"   ⚠️  Mật khẩu CHƯA được hash (có thể là plain text)")
        print()
    
    # Chọn admin để sửa
    if admins.count() == 1:
        admin = admins.first()
        print(f"\n🔧 Đang xử lý admin: {admin.email}")
    else:
        choice = input(f"\nChọn admin để sửa mật khẩu (1-{admins.count()}): ").strip()
        try:
            admin = list(admins)[int(choice) - 1]
        except (ValueError, IndexError):
            print("❌ Lựa chọn không hợp lệ!")
            return
    
    print(f"\n🔑 Đổi mật khẩu cho: {admin.email}")
    print("\nChọn cách sửa:")
    print("1. Nhập mật khẩu mới")
    print("2. Test mật khẩu hiện tại")
    print("3. Hash lại mật khẩu hiện tại (nếu đang là plain text)")
    
    option = input("\nChọn (1/2/3): ").strip()
    
    if option == '1':
        mat_khau_moi = input("Nhập mật khẩu mới: ").strip()
        admin.mat_khau_hash = make_password(mat_khau_moi)
        admin.save()
        print(f"✅ Đã đổi mật khẩu thành công cho {admin.email}")
        print(f"🔐 Mật khẩu mới: {mat_khau_moi}")
        
    elif option == '2':
        mat_khau_test = input("Nhập mật khẩu để test: ").strip()
        if check_password(mat_khau_test, admin.mat_khau_hash):
            print("✅ Mật khẩu ĐÚNG!")
        else:
            # Thử kiểm tra plain text
            if admin.mat_khau_hash == mat_khau_test:
                print("⚠️  Mật khẩu đúng NHƯNG đang ở dạng PLAIN TEXT!")
                fix = input("Bạn có muốn hash lại mật khẩu này không? (y/n): ").strip().lower()
                if fix == 'y':
                    admin.mat_khau_hash = make_password(mat_khau_test)
                    admin.save()
                    print("✅ Đã hash lại mật khẩu thành công!")
            else:
                print("❌ Mật khẩu SAI!")
                
    elif option == '3':
        print(f"⚠️  Mật khẩu hiện tại (plain text): {admin.mat_khau_hash}")
        confirm = input("Hash lại mật khẩu này? (y/n): ").strip().lower()
        if confirm == 'y':
            old_password = admin.mat_khau_hash
            admin.mat_khau_hash = make_password(old_password)
            admin.save()
            print(f"✅ Đã hash mật khẩu thành công!")
            print(f"🔐 Mật khẩu: {old_password}")
    
    print("\n" + "=" * 50)
    print("HOÀN THÀNH!")
    print("=" * 50)

if __name__ == '__main__':
    fix_admin_password()
