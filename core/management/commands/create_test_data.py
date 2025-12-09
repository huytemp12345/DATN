from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Department, Class, Student, Teacher, Course, Grade, Attendance
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Tạo dữ liệu test: 100 sinh viên + 10 giảng viên'

    def handle(self, *args, **kwargs):
        self.stdout.write('🚀 BẮT ĐẦU TẠO DỮ LIỆU TEST...\n')

        # ==================== 1. TẠO THÊM 7 GIẢNG VIÊN ====================
        self.stdout.write('📚 Tạo thêm 7 giảng viên...')

        dept_cntt = Department.objects.get(code='CNTT')
        dept_kt = Department.objects.get(code='KT')
        dept_nn = Department.objects.get(code='NN')

        teachers_data = [
            ('teacher4', 'Phạm Văn', 'D', 'teacher4@edu.vn', '0111222444', dept_cntt),
            ('teacher5', 'Hoàng Thị', 'E', 'teacher5@edu.vn', '0222333444', dept_cntt),
            ('teacher6', 'Vũ Văn', 'F', 'teacher6@edu.vn', '0333444555', dept_kt),
            ('teacher7', 'Đỗ Thị', 'G', 'teacher7@edu.vn', '0444555666', dept_kt),
            ('teacher8', 'Bùi Văn', 'H', 'teacher8@edu.vn', '0555666777', dept_nn),
            ('teacher9', 'Lý Thị', 'I', 'teacher9@edu.vn', '0666777888', dept_nn),
            ('teacher10', 'Ngô Văn', 'K', 'teacher10@edu.vn', '0777888999', dept_cntt),
        ]

        created_teachers = []
        for username, last_name, first_name, email, phone, dept in teachers_data:
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    password='teacher123',
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    role='teacher',
                    phone=phone
                )
                teacher = Teacher.objects.create(
                    user=user,
                    department=dept,
                    bio=f'Giảng viên khoa {dept.name}'
                )
                created_teachers.append(teacher)

        self.stdout.write(self.style.SUCCESS(f'✅ Đã tạo {len(created_teachers)} giảng viên mới'))

        # ==================== 2. TẠO THÊM 95 SINH VIÊN ====================
        self.stdout.write('\n👨‍🎓 Tạo thêm 95 sinh viên...')

        # Lấy các lớp hiện có
        classes = Class.objects.all()

        if not classes.exists():
            self.stdout.write(self.style.ERROR('❌ Không có lớp nào trong hệ thống!'))
            return

        # Tạo danh sách họ và tên Việt Nam
        ho_list = [
            'Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Vũ', 'Võ', 'Đặng',
            'Bùi', 'Đỗ', 'Hồ', 'Ngô', 'Dương', 'Lý', 'Đinh', 'Đào', 'Mai', 'Lưu'
        ]

        ten_dem = ['Văn', 'Thị', 'Minh', 'Hoàng', 'Anh', 'Hữu', 'Đức', 'Quốc', 'Công', 'Tuấn']

        ten_list = [
            'An', 'Bình', 'Cường', 'Dũng', 'Em', 'Giang', 'Hùng', 'Khoa', 'Linh', 'Mai',
            'Nam', 'Oanh', 'Phúc', 'Quân', 'Sơn', 'Tú', 'Uyên', 'Vân', 'Yến', 'Hạnh',
            'Nhân', 'Phương', 'Thảo', 'Trinh', 'Long', 'Hải', 'Thành', 'Hiếu', 'Khánh', 'Minh'
        ]

        created_students = 0
        student_id_counter = 2024006  # Bắt đầu từ SV006 (đã có SV001-SV005)

        # Phân bổ sinh viên đều cho các lớp (95 / số lớp)
        students_per_class = 95 // classes.count()
        remaining = 95 % classes.count()

        for idx, class_obj in enumerate(classes):
            # Số sinh viên cho lớp này
            num_students = students_per_class + (1 if idx < remaining else 0)

            for i in range(num_students):
                student_id = f'SV{student_id_counter:06d}'
                username = f'sv{student_id_counter}'

                # Random họ tên
                ho = random.choice(ho_list)
                ten_dem_random = random.choice(ten_dem)
                ten = random.choice(ten_list)

                last_name = f'{ho} {ten_dem_random}'
                first_name = ten

                email = f'{username}@edu.vn'
                phone = f'0{random.randint(100000000, 999999999)}'

                # Kiểm tra trùng
                if User.objects.filter(username=username).exists():
                    student_id_counter += 1
                    continue

                try:
                    # Tạo User
                    user = User.objects.create_user(
                        username=username,
                        password='student123',
                        email=email,
                        first_name=first_name,
                        last_name=last_name,
                        role='student',
                        phone=phone
                    )

                    # Tạo Student
                    Student.objects.create(
                        user=user,
                        student_id=student_id,
                        class_assigned=class_obj,
                        date_of_birth=date(2005, random.randint(1, 12), random.randint(1, 28)),
                        address=f'{random.randint(1, 999)} Đường ABC, Quận {random.randint(1, 12)}, TP.HCM'
                    )

                    created_students += 1
                    student_id_counter += 1

                    # Hiển thị tiến độ
                    if created_students % 10 == 0:
                        self.stdout.write(f'  ⏳ Đã tạo {created_students}/95 sinh viên...')

                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'⚠️ Lỗi tạo {username}: {str(e)}'))
                    student_id_counter += 1
                    continue

        self.stdout.write(self.style.SUCCESS(f'✅ Đã tạo {created_students} sinh viên mới'))

        # ==================== 3. PHÂN CÔNG GIẢNG VIÊN CHO LỚP HỌC PHẦN ====================
        self.stdout.write('\n📋 Phân công giảng viên cho lớp học phần...')

        all_teachers = list(Teacher.objects.all())
        courses_without_teacher = Course.objects.filter(teacher__isnull=True)

        assigned_count = 0
        for course in courses_without_teacher:
            # Random giảng viên cùng khoa (nếu có)
            dept_teachers = [t for t in all_teachers if t.department == course.subject.department]

            if dept_teachers:
                teacher = random.choice(dept_teachers)
            else:
                teacher = random.choice(all_teachers)

            course.teacher = teacher

            # Random lịch học
            days = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6']
            times = ['7:30-9:30', '9:30-11:30', '13:30-15:30', '15:30-17:30']
            course.schedule = f'{random.choice(days)}, {random.choice(times)}'

            # Random phòng
            course.room = f'{random.randint(1, 5)}{random.randint(0, 9)}{random.randint(1, 9)}'

            course.save()
            assigned_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Đã phân công {assigned_count} lớp học phần'))

        # ==================== 4. TẠO ĐIỂM CHO MỘT SỐ SINH VIÊN ====================
        self.stdout.write('\n⭐ Tạo điểm cho sinh viên...')

        students = Student.objects.all()
        courses = Course.objects.filter(teacher__isnull=False)

        grade_count = 0
        for student in students:
            # Lấy các lớp học phần của lớp sinh viên
            student_courses = courses.filter(class_assigned=student.class_assigned)

            # Tạo điểm cho 50% số môn (random)
            for course in student_courses:
                if random.random() < 0.5:  # 50% chance
                    if not Grade.objects.filter(student=student, course=course).exists():
                        midterm = round(random.uniform(4.0, 10.0), 1)
                        final = round(random.uniform(4.0, 10.0), 1)

                        Grade.objects.create(
                            student=student,
                            course=course,
                            midterm=midterm,
                            final=final
                        )
                        grade_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Đã tạo {grade_count} bản ghi điểm'))

        # ==================== 5. TẠO ĐIỂM DANH ====================
        self.stdout.write('\n📝 Tạo điểm danh cho sinh viên...')

        attendance_count = 0
        today = date.today()

        for course in courses[:10]:  # Chỉ tạo cho 10 lớp đầu
            students_in_class = Student.objects.filter(class_assigned=course.class_assigned)

            # Tạo điểm danh cho 5 buổi học gần đây
            for days_ago in range(0, 15, 3):  # 0, 3, 6, 9, 12 ngày trước
                attendance_date = today - timedelta(days=days_ago)

                for student in students_in_class:
                    if not Attendance.objects.filter(
                            course=course,
                            student=student,
                            date=attendance_date
                    ).exists():
                        # Random trạng thái (80% có mặt, 15% vắng có phép, 5% vắng không phép)
                        rand = random.random()
                        if rand < 0.8:
                            status = 'present'
                        elif rand < 0.95:
                            status = 'excused'
                        else:
                            status = 'absent'

                        Attendance.objects.create(
                            course=course,
                            student=student,
                            date=attendance_date,
                            status=status
                        )
                        attendance_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Đã tạo {attendance_count} bản ghi điểm danh'))

        # ==================== THỐNG KÊ CUỐI ====================
        self.stdout.write('\n' + '=' * 60)
        self.stdout.write(self.style.SUCCESS('✅ HOÀN THÀNH TẠO DỮ LIỆU TEST!'))
        self.stdout.write('=' * 60)

        self.stdout.write(f'\n📊 THỐNG KÊ:')
        self.stdout.write(f'  - Tổng Giảng viên: {Teacher.objects.count()}')
        self.stdout.write(f'  - Tổng Sinh viên: {Student.objects.count()}')
        self.stdout.write(f'  - Tổng Lớp: {Class.objects.count()}')
        self.stdout.write(f'  - Tổng Lớp học phần: {Course.objects.count()}')
        self.stdout.write(f'  - Lớp học phần đã có GV: {Course.objects.filter(teacher__isnull=False).count()}')
        self.stdout.write(f'  - Tổng bản ghi điểm: {Grade.objects.count()}')
        self.stdout.write(f'  - Tổng bản ghi điểm danh: {Attendance.objects.count()}')

        self.stdout.write('\n💡 HƯỚNG DẪN:')
        self.stdout.write('  - Username GV: teacher / teacher2 / ... / teacher10')
        self.stdout.write('  - Password GV: teacher123')
        self.stdout.write('  - Username SV: sv2024001 / sv2024002 / ... / sv2024100')
        self.stdout.write('  - Password SV: student123')

        self.stdout.write('\n' + '=' * 60 + '\n')