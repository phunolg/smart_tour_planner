# HƯỚNG DẪN SỬ DỤNG HỆ THỐNG QUẢN LÝ TOUR

## 📋 Tổng Quan
Dự án **Smart Tour Planner** đã được gộp thành công với tất cả các chức năng từ 2 folder:
- **Admin**: Quản lý tour, đơn đặt, người dùng, báo cáo
- **Khách hàng**: Xem tour, đặt tour, quản lý tài khoản, lịch sử đặt tour

## 🚀 Cài Đặt và Chạy

### 1. Cài đặt dependencies
```cmd
cd e:\Python_prj\smart_tour_planner
pip install django python-dotenv
```

### 2. Chạy migrations
```cmd
python manage.py migrate
```

### 3. Tạo superuser (Admin)
```cmd
python manage.py createsuperuser
```

### 4. Khởi động server
```cmd
python manage.py runserver
```

## 🔗 DANH SÁCH CÁC URL

### 🏠 Common (Chung)
- **Trang chủ**: `http://localhost:8000/`
- **Đăng nhập**: `http://localhost:8000/login/`
- **Đăng ký**: `http://localhost:8000/register/`
- **Đăng xuất**: `http://localhost:8000/logout/`
- **Danh sách tour (common)**: `http://localhost:8000/tours/`

### 👨‍💼 Admin (Quản lý)
**Prefix: `/manage/`**

#### Dashboard
- **Dashboard chính**: `http://localhost:8000/manage/`
- **Báo cáo**: `http://localhost:8000/manage/reports/`

#### Quản lý Tour
- **Danh sách tour**: `http://localhost:8000/manage/tours/`
- **Tạo tour mới**: `http://localhost:8000/manage/tours/create/`
- **Sửa tour**: `http://localhost:8000/manage/tours/<id>/edit/`
- **Xóa tour**: `http://localhost:8000/manage/tours/<id>/delete/`

#### Quản lý Đơn Đặt Tour
- **Danh sách đơn**: `http://localhost:8000/manage/orders/`
- **Tạo đơn mới**: `http://localhost:8000/manage/orders/create/`
- **Sửa đơn**: `http://localhost:8000/manage/orders/<id>/edit/`
- **Xóa đơn**: `http://localhost:8000/manage/orders/<id>/delete/`
- **Xác nhận đơn**: `http://localhost:8000/manage/orders/<id>/confirm/`
- **Hoàn thành đơn**: `http://localhost:8000/manage/orders/<id>/complete/`
- **Hủy đơn**: `http://localhost:8000/manage/orders/<id>/cancel/`

#### Quản lý Người Dùng
- **Danh sách người dùng**: `http://localhost:8000/manage/users/`
- **Tạo người dùng mới**: `http://localhost:8000/manage/users/create/`
- **Sửa người dùng**: `http://localhost:8000/manage/users/<id>/edit/`
- **Xóa người dùng**: `http://localhost:8000/manage/users/<id>/delete/`

### 👥 Customer (Khách hàng)
**Prefix: `/customer/`**

#### Tour
- **Danh sách tour**: `http://localhost:8000/customer/tours/`
- **Chi tiết tour**: `http://localhost:8000/customer/tour/<id>/`

#### Đặt Tour
- **Đặt tour**: `http://localhost:8000/customer/dat/`
- **Hóa đơn**: `http://localhost:8000/customer/hoa-don/<id>/`
- **Lịch sử tour**: `http://localhost:8000/customer/tai-khoan/lich-su/`

#### Tài Khoản
- **Cập nhật tài khoản**: `http://localhost:8000/customer/tai-khoan/cap-nhat/`
- **Đổi mật khẩu**: `http://localhost:8000/customer/tai-khoan/doi-mat-khau/`

## 👤 Vai Trò Người Dùng

### Admin
- **Vai trò**: `admin`
- **Quyền**: Quản lý toàn bộ hệ thống
- **Sau khi login**: Chuyển đến `/manage/`

### Khách hàng
- **Vai trò**: `khach_hang`
- **Quyền**: Xem tour, đặt tour, quản lý tài khoản
- **Sau khi login**: Chuyển đến `/customer/tours/`

## 🔐 Bảo Mật

### Hash Password
Hệ thống đã được cập nhật để sử dụng Django password hashing:
- Sử dụng `make_password()` khi tạo/cập nhật mật khẩu
- Sử dụng `check_password()` khi xác thực đăng nhập

### Session Keys
Hệ thống hỗ trợ cả 2 bộ session keys:
- `user_id` / `nguoi_dung_id`: ID người dùng
- `user_role` / `vai_tro`: Vai trò người dùng

### Decorators
- `@login_required_custom`: Bắt buộc đăng nhập
- `@role_required(["admin"])`: Chỉ admin mới truy cập được
- `@role_required(["khach_hang"])`: Chỉ khách hàng mới truy cập được

## 📁 Cấu Trúc Thư Mục

```
smart_tour_planner/
├── quanlytour/
│   ├── view/
│   │   ├── admin/          # Views cho admin
│   │   ├── common/         # Views chung (auth, tour list)
│   │   └── customer/       # Views cho khách hàng
│   │       ├── booking.py  # Đặt tour, hóa đơn, lịch sử
│   │       ├── profile.py  # Quản lý tài khoản, đổi mật khẩu
│   │       └── tour.py     # Danh sách tour, chi tiết tour
│   ├── templates/
│   │   └── quanlytour/
│   │       ├── admin/      # Templates admin
│   │       ├── common/     # Templates chung
│   │       └── customer/   # Templates khách hàng
│   ├── urls.py             # URL chính
│   ├── urls_admin.py       # URLs cho admin
│   ├── urls_common.py      # URLs chung
│   ├── urls_customer.py    # URLs cho khách hàng
│   ├── utils.py            # Decorators và helpers
│   └── models.py           # Database models
└── tour_planner/
    ├── settings.py
    └── urls.py
```

## 🎯 Các Chức Năng Đã Gộp

### ✅ Từ folder `smart` (Khách hàng)
- [x] Đăng ký / Đăng nhập với hash password
- [x] Xem danh sách tour
- [x] Xem chi tiết tour
- [x] Đặt tour
- [x] Xem hóa đơn
- [x] Xem lịch sử đặt tour
- [x] Cập nhật tài khoản
- [x] Đổi mật khẩu

### ✅ Từ folder `smart_tour_planner` (Admin)
- [x] Dashboard quản lý
- [x] Báo cáo thống kê
- [x] Quản lý tour (CRUD)
- [x] Quản lý đơn đặt tour (CRUD + xác nhận/hủy/hoàn thành)
- [x] Quản lý người dùng (CRUD)
- [x] Đăng nhập admin

## 🧪 Test Hệ Thống

### 1. Test với Khách Hàng
```
1. Truy cập: http://localhost:8000/register/
2. Đăng ký tài khoản mới với vai trò "khach_hang"
3. Đăng nhập tại: http://localhost:8000/login/
4. Xem danh sách tour tại: http://localhost:8000/customer/tours/
5. Đặt tour và xem hóa đơn
```

### 2. Test với Admin
```
1. Tạo superuser: python manage.py createsuperuser
2. Đăng nhập tại: http://localhost:8000/login/
3. Truy cập dashboard: http://localhost:8000/manage/
4. Test các chức năng quản lý
```

## 📝 Lưu Ý

1. **Session Keys**: Hệ thống hỗ trợ cả 2 bộ session keys để tương thích
2. **Password**: Đã cập nhật để hash password an toàn
3. **URLs**: Có thể sử dụng cả tên tiếng Việt (`dang_nhap`) và tiếng Anh (`login`)
4. **Templates**: Tất cả templates customer đã được giữ nguyên từ folder smart

## 🐛 Xử Lý Lỗi

### Lỗi đăng nhập
- Kiểm tra email và mật khẩu đã đúng chưa
- Kiểm tra vai trò người dùng trong database

### Lỗi không có quyền truy cập
- Kiểm tra decorator `@role_required` trong view
- Đảm bảo session có `vai_tro` hoặc `user_role`

### Lỗi template không tìm thấy
- Kiểm tra đường dẫn template trong view
- Đảm bảo file template tồn tại trong thư mục templates

## 📞 Hỗ Trợ
Nếu gặp vấn đề, kiểm tra:
1. Log trong terminal khi chạy server
2. Messages hiển thị trên UI
3. Session data trong browser developer tools
