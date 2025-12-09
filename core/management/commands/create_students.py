import pandas as pd
import random
import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import unicodedata

User = get_user_model()


class Command(BaseCommand):
    def handle(self, *args, **options):
        # Hàm xóa dấu tiếng Việt và chuyển đ -> d
        def xoa_dau(text):
            # Chuyển đ -> d trước
            text = text.replace('đ', 'd').replace('Đ', 'D')

            # Xóa dấu
            text = unicodedata.normalize('NFD', text)
            text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')

            return text.lower()

        # Danh sách họ và tên
        ho = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Vũ', 'Đặng', 'Bùi', 'Ngô', 'Đỗ',
              'Hồ', 'Mai', 'Cao', 'Lý', 'Kiều', 'Lâm', 'Nghiêm', 'Phan', 'Võ', 'Đinh']

        ten_dem = ['Văn', 'Thị', 'Xuân', 'Minh', 'Hoàng', 'Thanh', 'Quốc', 'Hữu', 'Công', 'Đức']

        ten = ['An', 'Bình', 'Cường', 'Dung', 'Đức', 'En', 'Phong', 'Giang', 'Hung', 'Hoa',
               'Huong', 'Khai', 'Lan', 'Minh', 'Nga', 'Phu', 'Quyen', 'Son', 'Trang', 'Thanh',
               'Uyen', 'Viet', 'Xuan', 'Yen', 'Anh', 'Bao', 'Chau', 'Duy', 'Gam', 'Hai',
               'Khang', 'Linh', 'My', 'Nhi', 'Oanh', 'Phuc', 'Quan', 'Sang', 'Tu', 'Vinh']

        tinh_thanh = ['Hà Nội', 'TP.HCM', 'Đà Nẵng', 'Hải Phòng', 'Cần Thơ', 'Quảng Ninh',
                      'Thái Nguyên', 'Nghệ An', 'Thanh Hóa', 'Hà Nam', 'Hải Dương', 'Bắc Ninh',
                      'Bình Dương', 'Đồng Nai', 'Vũng Tàu', 'Long An', 'Tiền Giang', 'An Giang',
                      'Kiên Giang', 'Cà Mau', 'Bến Tre', 'Trà Vinh', 'Sóc Trăng', 'Bạc Liêu',
                      'Đắk Lắk', 'Gia Lai', 'Kon Tum', 'Lâm Đồng', 'Phú Yên', 'Khánh Hòa']

        # Tạo dữ liệu 100 sinh viên
        data = []
        emails_da_su_dung = set()

        for i in range(1, 101):
            ma_sv = f"2024{i:03d}"
            ho_chon = random.choice(ho)
            ten_dem_chon = random.choice(ten_dem)
            ten_chon = random.choice(ten)

            # Xóa dấu hoàn toàn
            ho_khong_dau = xoa_dau(ho_chon)
            ten_khong_dau = xoa_dau(ten_chon)

            # Tạo email: ten.ho@student.edu.vn
            base_email = f"{ten_khong_dau}.{ho_khong_dau}"
            email = f"{base_email}@student.edu.vn"

            # Nếu email trùng, thêm số
            counter = 1
            while email in emails_da_su_dung:
                email = f"{base_email}{counter}@student.edu.vn"
                counter += 1

            emails_da_su_dung.add(email)

            # Số điện thoại
            so_dt = f"09{random.randint(10000000, 99999999)}"

            # Ngày sinh
            nam_sinh = random.randint(2004, 2006)
            thang_sinh = random.randint(1, 12)
            ngay_sinh = random.randint(1, 28)
            ngay_sinh_str = f"{thang_sinh:02d}/{ngay_sinh:02d}/{nam_sinh}"

            dia_chi = random.choice(tinh_thanh)

            data.append({
                'Mã SV': ma_sv,
                'Họ': ho_chon,
                'Tên': f"{ten_dem_chon} {ten_chon}",
                'Email': email,
                'Số điện thoại': so_dt,
                'Ngày sinh': ngay_sinh_str,
                'Địa chỉ': dia_chi,
                'Lớp': 'CNTT07'
            })

        # Tạo DataFrame
        df = pd.DataFrame(data)

        # In đường dẫn
        print(f"📁 Thư mục hiện tại: {os.getcwd()}")

        # Lưu file Excel
        with pd.ExcelWriter('danh_sach_100_sinh_vien.xlsx', engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Sinh viên', index=False)

            # Auto-adjust column widths
            worksheet = writer.sheets['Sinh viên']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                worksheet.column_dimensions[column_letter].width = adjusted_width

        print("✅ Đã tạo file 'danh_sach_100_sinh_vien.xlsx' thành công!")
        print(f"📊 Tổng số sinh viên: {len(data)}")
        print("🏫 Lớp: CNTT07")
        print("📧 Email KHÔNG DẤU: an.nguyen@student.edu.vn")