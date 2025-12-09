from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Department, Program, ProgramSubject, Class, Subject, Teacher, Student, Course, Grade
from datetime import date

User = get_user_model()


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho hệ thống'

    def handle(self, *args, **kwargs):
        self.stdout.write('Đang tạo dữ liệu mẫu...')

        # 1. Tạo departments
        self.stdout.write('Tạo khoa...')
        dept_cntt = Department.objects.create(
            name='Công nghệ Thông tin',
            code='CNTT',
            description='Khoa Công nghệ Thông tin'
        )
        dept_kt = Department.objects.create(
            name='Kinh tế',
            code='KT',
            description='Khoa Kinh tế'
        )
        dept_nn = Department.objects.create(
            name='Ngoại ngữ',
            code='NN',
            description='Khoa Ngoại ngữ'
        )

        # 2. Tạo subjects
        self.stdout.write('Tạo môn học...')

        # Môn học CNTT
        subject_ltw = Subject.objects.create(
            name='Lập trình Web',
            code='LTW001',
            credits=3,
            department=dept_cntt
        )
        subject_csdl = Subject.objects.create(
            name='Cơ sở dữ liệu',
            code='CSDL001',
            credits=3,
            department=dept_cntt
        )
        subject_lthdt = Subject.objects.create(
            name='Lập trình hướng đối tượng',
            code='LTHDT001',
            credits=3,
            department=dept_cntt
        )
        subject_ctdl = Subject.objects.create(
            name='Cấu trúc dữ liệu và giải thuật',
            code='CTDL001',
            credits=3,
            department=dept_cntt
        )
        subject_mmtpt = Subject.objects.create(
            name='Mạng máy tính và phân tán',
            code='MMT001',
            credits=3,
            department=dept_cntt
        )
        subject_pttkht = Subject.objects.create(
            name='Phân tích thiết kế hệ thống',
            code='PTTKHT001',
            credits=3,
            department=dept_cntt
        )
        subject_attp = Subject.objects.create(
            name='An toàn thông tin',
            code='ATTP001',
            credits=3,
            department=dept_cntt
        )
        subject_ai = Subject.objects.create(
            name='Trí tuệ nhân tạo',
            code='AI001',
            credits=3,
            department=dept_cntt
        )

        # Môn học Kinh tế
        subject_kvm = Subject.objects.create(
            name='Kinh tế vi mô',
            code='KVM001',
            credits=2,
            department=dept_kt
        )
        subject_ktvm = Subject.objects.create(
            name='Kinh tế vĩ mô',
            code='KTVM001',
            credits=2,
            department=dept_kt
        )
        subject_qtkt = Subject.objects.create(
            name='Quản trị kinh doanh',
            code='QTKT001',
            credits=3,
            department=dept_kt
        )
        subject_marketing = Subject.objects.create(
            name='Marketing căn bản',
            code='MKT001',
            credits=3,
            department=dept_kt
        )

        # 3. Tạo chương trình đào tạo
        self.stdout.write('Tạo chương trình đào tạo...')

        program_cntt = Program.objects.create(
            name='Chương trình Công nghệ Thông tin 2023',
            code='CTDT-CNTT-2023',
            department=dept_cntt,
            description='Chương trình đào tạo cử nhân CNTT 4 năm'
        )

        program_kt = Program.objects.create(
            name='Chương trình Kinh tế 2023',
            code='CTDT-KT-2023',
            department=dept_kt,
            description='Chương trình đào tạo cử nhân Kinh tế 4 năm'
        )

        # 4. Thêm môn học vào chương trình CNTT (8 kỳ)
        self.stdout.write('Thêm môn học vào chương trình...')

        # Kỳ 1
        ProgramSubject.objects.create(program=program_cntt, subject=subject_lthdt, semester=1)
        ProgramSubject.objects.create(program=program_cntt, subject=subject_ctdl, semester=1)

        # Kỳ 2
        ProgramSubject.objects.create(program=program_cntt, subject=subject_csdl, semester=2)

        # Kỳ 3
        ProgramSubject.objects.create(program=program_cntt, subject=subject_ltw, semester=3)

        # Kỳ 4
        ProgramSubject.objects.create(program=program_cntt, subject=subject_mmtpt, semester=4)

        # Kỳ 5
        ProgramSubject.objects.create(program=program_cntt, subject=subject_pttkht, semester=5)

        # Kỳ 6
        ProgramSubject.objects.create(program=program_cntt, subject=subject_attp, semester=6)

        # Kỳ 7
        ProgramSubject.objects.create(program=program_cntt, subject=subject_ai, semester=7)

        # Thêm môn học vào chương trình Kinh tế
        ProgramSubject.objects.create(program=program_kt, subject=subject_kvm, semester=1)
        ProgramSubject.objects.create(program=program_kt, subject=subject_ktvm, semester=2)
        ProgramSubject.objects.create(program=program_kt, subject=subject_qtkt, semester=3)
        ProgramSubject.objects.create(program=program_kt, subject=subject_marketing, semester=4)

        # 5. Tạo classes
        self.stdout.write('Tạo lớp...')
        class_cntt = Class.objects.create(
            name='CNTT-K65A',
            department=dept_cntt,
            program=program_cntt,
            year=2023,
            student_count=45,
            current_semester=1
        )
        class_cntt2 = Class.objects.create(
            name='CNTT-K65B',
            department=dept_cntt,
            program=program_cntt,
            year=2023,
            student_count=40,
            current_semester=1
        )
        class_kt = Class.objects.create(
            name='KT-K65A',
            department=dept_kt,
            program=program_kt,
            year=2023,
            student_count=40,
            current_semester=1
        )
        class_nn = Class.objects.create(
            name='NN-K65C',
            department=dept_nn,
            program=None,  # Chưa có chương trình
            year=2023,
            student_count=35,
            current_semester=1
        )

        # 6. Tạo users và teachers
        self.stdout.write('Tạo giảng viên...')

        # Teacher 1 - Nam
        user_teacher1 = User.objects.create_user(
            username='teacher',
            password='teacher123',
            email='teacher@edu.vn',
            first_name='Văn A',
            last_name='Nguyễn',
            role='teacher',
            phone='0123456789',
            gender='male'  # ✅ THÊM MỚI
        )
        teacher1 = Teacher.objects.create(
            user=user_teacher1,
            department=dept_cntt,
            bio='Giảng viên khoa CNTT'
        )

        # Teacher 2 - Nữ
        user_teacher2 = User.objects.create_user(
            username='teacher2',
            password='teacher123',
            email='teacher2@edu.vn',
            first_name='Thị B',
            last_name='Trần',
            role='teacher',
            phone='0987654321',
            gender='female'  # ✅ THÊM MỚI
        )
        teacher2 = Teacher.objects.create(
            user=user_teacher2,
            department=dept_kt,
            bio='Giảng viên khoa Kinh tế'
        )

        # Teacher 3 - Nam
        user_teacher3 = User.objects.create_user(
            username='teacher3',
            password='teacher123',
            email='teacher3@edu.vn',
            first_name='Văn C',
            last_name='Lê',
            role='teacher',
            phone='0111222333',
            gender='male'  # ✅ THÊM MỚI
        )
        teacher3 = Teacher.objects.create(
            user=user_teacher3,
            department=dept_cntt,
            bio='Giảng viên khoa CNTT'
        )

        # 7. Tạo students
        self.stdout.write('Tạo sinh viên...')

        students_data = [
            ('student', 'student123', 'SV001', 'Văn D', 'Phạm', 'student1@edu.vn', '0111222333', 'male', class_cntt),
            ('student2', 'student123', 'SV002', 'Thị E', 'Hoàng', 'student2@edu.vn', '0444555666', 'female', class_cntt),
            ('student3', 'student123', 'SV003', 'Văn F', 'Võ', 'student3@edu.vn', '0777888999', 'male', class_cntt),
            ('student4', 'student123', 'SV004', 'Thị G', 'Đỗ', 'student4@edu.vn', '0222333444', 'female', class_cntt2),
            ('student5', 'student123', 'SV005', 'Văn H', 'Bùi', 'student5@edu.vn', '0555666777', 'male', class_kt),
        ]

        students = []
        for username, password, student_id, first_name, last_name, email, phone, gender, class_obj in students_data:
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email,
                first_name=first_name,
                last_name=last_name,
                role='student',
                phone=phone,
                gender=gender  # ✅ THÊM MỚI
            )
            student = Student.objects.create(
                user=user,
                student_id=student_id,
                class_assigned=class_obj,
                date_of_birth=date(2005, 1, 1)
            )
            students.append(student)

        # 8. Tạo courses cho Kỳ 1 (tự động theo chương trình)
        self.stdout.write('Tạo lớp học phần cho Kỳ 1...')

        # Lấy môn học Kỳ 1 của chương trình CNTT
        ps_ky1_cntt = ProgramSubject.objects.filter(program=program_cntt, semester=1)
        for ps in ps_ky1_cntt:
            # Tạo course cho lớp CNTT-K65A
            Course.objects.create(
                subject=ps.subject,
                teacher=teacher1,
                class_assigned=class_cntt,
                semester='Kỳ 1',
                schedule='Thứ 2, 7:30-9:30',
                room='301'
            )
            # Tạo course cho lớp CNTT-K65B
            Course.objects.create(
                subject=ps.subject,
                teacher=teacher3,
                class_assigned=class_cntt2,
                semester='Kỳ 1',
                schedule='Thứ 3, 13:30-15:30',
                room='302'
            )

        # Lấy môn học Kỳ 1 của chương trình Kinh tế
        ps_ky1_kt = ProgramSubject.objects.filter(program=program_kt, semester=1)
        for ps in ps_ky1_kt:
            Course.objects.create(
                subject=ps.subject,
                teacher=teacher2,
                class_assigned=class_kt,
                semester='Kỳ 1',
                schedule='Thứ 4, 7:30-9:30',
                room='201'
            )

        # 9. Tạo grades cho một số sinh viên
        self.stdout.write('Tạo điểm...')

        # Lấy các course của lớp CNTT-K65A
        courses_cntt = Course.objects.filter(class_assigned=class_cntt)

        for course in courses_cntt:
            # Tạo điểm cho 3 sinh viên đầu
            Grade.objects.create(
                student=students[0],
                course=course,
                midterm=8.5,
                final=9.0
            )
            Grade.objects.create(
                student=students[1],
                course=course,
                midterm=7.5,
                final=8.0
            )
            Grade.objects.create(
                student=students[2],
                course=course,
                midterm=6.5,
                final=7.0
            )

        # 10. Tạo admin user
        self.stdout.write('Tạo admin...')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                password='admin123',
                email='admin@edu.vn',
                first_name='Admin',
                last_name='System',
                role='admin',
                gender='male'  # ✅ THÊM MỚI
            )

        # Thống kê
        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60))
        self.stdout.write(self.style.SUCCESS('✅ TẠO DỮ LIỆU MẪU THÀNH CÔNG!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))

        self.stdout.write('\n📊 THỐNG KÊ:')
        self.stdout.write(f'  - Khoa: {Department.objects.count()}')
        self.stdout.write(f'  - Chương trình đào tạo: {Program.objects.count()}')
        self.stdout.write(f'  - Môn học: {Subject.objects.count()}')
        self.stdout.write(f'  - Môn trong chương trình: {ProgramSubject.objects.count()}')
        self.stdout.write(f'  - Lớp: {Class.objects.count()}')
        self.stdout.write(f'  - Giảng viên: {Teacher.objects.count()}')
        self.stdout.write(f'  - Sinh viên: {Student.objects.count()}')
        self.stdout.write(f'  - Lớp học phần: {Course.objects.count()}')
        self.stdout.write(f'  - Điểm số: {Grade.objects.count()}')

        self.stdout.write('\n👥 TÀI KHOẢN:')
        self.stdout.write('  📌 Admin:')
        self.stdout.write('     Username: admin')
        self.stdout.write('     Password: admin123')
        self.stdout.write('  📌 Giảng viên:')
        self.stdout.write('     Username: teacher / teacher2 / teacher3')
        self.stdout.write('     Password: teacher123')
        self.stdout.write('  📌 Sinh viên:')
        self.stdout.write('     Username: student / student2 / student3 / student4 / student5')
        self.stdout.write('     Password: student123')

        self.stdout.write('\n💡 GỢI Ý:')
        self.stdout.write('  1. Đăng nhập với tài khoản admin để quản lý hệ thống')
        self.stdout.write('  2. Vào "Quản lý Chương trình" để xem chi tiết chương trình đào tạo')
        self.stdout.write('  3. Vào "Quản lý Lớp" để thử chức năng "Chuyển kỳ"')
        self.stdout.write('  4. Tất cả lớp hiện đang ở Kỳ 1')
        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60 + '\n'))