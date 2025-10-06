-- ====================================================================================
-- SCRIPT SQL TẠO CƠ SỞ DỮ LIỆU CHO DỰ ÁN ĐẶT TOUR DU LỊCH
-- Tên CSDL: db_tour_booking
-- Ngôn ngữ: Tiếng Việt
-- LƯU Ý: Script này không xóa CSDL đã tồn tại.
-- ====================================================================================

-- 1. TẠO CƠ SỞ DỮ LIỆU (NẾU CHƯA CÓ) VÀ CHỌN ĐỂ SỬ DỤNG
CREATE DATABASE IF NOT EXISTS db_tour_booking CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE db_tour_booking;

-- -----------------------------------------------------
-- BẢNG `nguoi_dung`
-- Lưu trữ thông tin tài khoản của khách hàng và quản trị viên
-- -----------------------------------------------------
CREATE TABLE nguoi_dung (
    id_nguoi_dung INT AUTO_INCREMENT PRIMARY KEY,
    ho_va_ten VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    mat_khau_hash VARCHAR(255) NOT NULL,
    so_dien_thoai VARCHAR(20),
    vai_tro ENUM('khach_hang', 'quan_tri_vien') NOT NULL DEFAULT 'khach_hang',
    ngay_tao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- BẢNG `loai_tour`
-- Phân loại tour du lịch (ví dụ: Nghỉ dưỡng, Mạo hiểm...)
-- -----------------------------------------------------
CREATE TABLE loai_tour (
    id_loai_tour INT AUTO_INCREMENT PRIMARY KEY,
    ten_loai_tour VARCHAR(100) NOT NULL UNIQUE,
    mo_ta TEXT
);

-- -----------------------------------------------------
-- BẢNG `dia_diem`
-- Lưu trữ các địa điểm, thành phố, quốc gia
-- -----------------------------------------------------
CREATE TABLE dia_diem (
    id_dia_diem INT AUTO_INCREMENT PRIMARY KEY,
    ten_dia_diem VARCHAR(100) NOT NULL,
    quoc_gia VARCHAR(100)
);

-- -----------------------------------------------------
-- BẢNG `tour`
-- Bảng trung tâm, lưu thông tin chi tiết của mỗi tour
-- -----------------------------------------------------
CREATE TABLE tour (
    id_tour INT AUTO_INCREMENT PRIMARY KEY,
    ten_tour VARCHAR(255) NOT NULL,
    mo_ta_chi_tiet TEXT,
    lich_trinh TEXT,
    gia_tour DECIMAL(12, 2) NOT NULL,
    so_ngay_di INT NOT NULL,
    ngay_khoi_hanh DATE,
    so_cho_toi_da INT,
    url_hinh_anh VARCHAR(255),
    id_loai_tour INT,
    id_dia_diem INT,
    FOREIGN KEY (id_loai_tour) REFERENCES loai_tour(id_loai_tour),
    FOREIGN KEY (id_dia_diem) REFERENCES dia_diem(id_dia_diem)
);

-- -----------------------------------------------------
-- BẢNG `dat_tour`
-- Ghi lại thông tin mỗi lần khách hàng đặt một tour
-- -----------------------------------------------------
CREATE TABLE dat_tour (
    id_dat_tour INT AUTO_INCREMENT PRIMARY KEY,
    id_nguoi_dung INT NOT NULL,
    id_tour INT NOT NULL,
    ngay_dat TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    so_luong_khach INT NOT NULL,
    tong_thanh_tien DECIMAL(14, 2) NOT NULL,
    trang_thai ENUM('cho_xac_nhan', 'da_xac_nhan', 'da_huy') NOT NULL DEFAULT 'cho_xac_nhan',
    FOREIGN KEY (id_nguoi_dung) REFERENCES nguoi_dung(id_nguoi_dung),
    FOREIGN KEY (id_tour) REFERENCES tour(id_tour)
);

-- -----------------------------------------------------
-- BẢNG `danh_gia`
-- Lưu trữ các bình luận và điểm đánh giá của khách hàng
-- -----------------------------------------------------
CREATE TABLE danh_gia (
    id_danh_gia INT AUTO_INCREMENT PRIMARY KEY,
    id_nguoi_dung INT NOT NULL,
    id_tour INT NOT NULL,
    diem_danh_gia TINYINT NOT NULL CHECK (diem_danh_gia >= 1 AND diem_danh_gia <= 5),
    noi_dung_binh_luan TEXT,
    ngay_danh_gia TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_nguoi_dung) REFERENCES nguoi_dung(id_nguoi_dung),
    FOREIGN KEY (id_tour) REFERENCES tour(id_tour)
);

-- -----------------------------------------------------
-- BẢNG `lich_su_chat`
-- Ghi lại lịch sử các cuộc hội thoại với chatbot
-- -----------------------------------------------------
CREATE TABLE lich_su_chat (
    id_chat INT AUTO_INCREMENT PRIMARY KEY,
    id_phien_chat VARCHAR(100) NOT NULL,
    id_nguoi_dung INT, -- Có thể NULL vì khách vãng lai cũng chat được
    nguoi_gui ENUM('nguoi_dung', 'chatbot') NOT NULL,
    noi_dung_tin_nhan TEXT,
    thoi_gian_gui TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_nguoi_dung) REFERENCES nguoi_dung(id_nguoi_dung) ON DELETE SET NULL
);

-- ====================================================================================
-- KẾT THÚC SCRIPT TẠO CƠ SỞ DỮ LIỆU
-- ====================================================================================