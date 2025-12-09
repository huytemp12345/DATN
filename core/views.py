from .models import Department, Class, Subject, Teacher, Student, Course, Grade, User, Attendance, Program, ProgramSubject
from .forms import DepartmentForm, ClassForm, SubjectForm, TeacherForm, StudentForm, CourseForm, GradeForm, ProgramForm, ProgramSubjectForm, ImportStudentsForm

from datetime import date, datetime
from django.db.models import F

import pandas as pd
import io

from django.core.validators import validate_email
from django.core.exceptions import ValidationError
import re

from django.db.models.functions import Concat
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Value, CharField, Count

from datetime import date as dt_date
from collections import defaultdict


# View Đăng nhập
def login_view(request):
    """
    Xử lý đăng nhập - TỰ ĐỘNG NHẬN DIỆN ROLE
    Không cần chọn role, hệ thống tự động redirect theo role của user
    """
    # Nếu đã đăng nhập, chuyển đến dashboard
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Validate input
        if not username or not password:
            messages.error(request, 'Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!')
            return render(request, 'core/login.html')

        # Xác thực user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Đăng nhập thành công
            login(request, user)

            # Hiển thị thông báo chào mừng theo role
            role_display = user.get_role_display()
            messages.success(request, f'Chào mừng {role_display} {user.get_full_name()}!')

            # Redirect về dashboard (sẽ tự động phân loại theo role)
            return redirect('core:dashboard')
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')

    return render(request, 'core/login.html')

# View đăng xuất
def logout_view(request):
    """Đăng xuất"""
    logout(request)
    messages.info(request, 'Bạn đã đăng xuất thành công!')
    return redirect('core:login')

# View Dashboard
@login_required(login_url='core:login')
def dashboard(request):
    """
    Dashboard dựa theo role:
    - Admin: Thống kê tổng quan
    - Teacher: Lớp dạy, lịch giảng dạy
    - Student: Điểm, lịch học
    """
    user = request.user
    context = {'user': user}

    if user.role == 'admin':
        # Dashboard Admin
        context.update({
            'total_departments': Department.objects.count(),
            'total_programs': Program.objects.count(),
            'total_classes': Class.objects.count(),
            'total_teachers': Teacher.objects.count(),
            'total_students': Student.objects.count(),
            'total_subjects': Subject.objects.count(),
            'total_courses': Course.objects.count(),
        })
        return render(request, 'core/dashboards/admin.html', context)

    elif user.role == 'teacher':
        # Dashboard Teacher
        try:
            teacher = user.teacher_profile
            courses = teacher.courses.filter(
                    semester=Concat(Value('Kỳ '),
                    F('class_assigned__current_semester'),
                    output_field=CharField())
                    ).select_related('subject', 'class_assigned').order_by('subject__name')
            total_subjects = courses.values('subject').distinct().count()
            context.update({
                'teacher': teacher,
                # 'courses': teacher.courses.all()[:5],  # 5 lớp gần nhất
                'courses': courses[:5],
                # 'total_courses': teacher.courses.count(),
                'total_courses': len(courses),
                'total_subjects': total_subjects,
            })
        except:
            messages.warning(request, 'Chưa có thông tin giảng viên!')
        return render(request, 'core/dashboards/teacher.html', context)

    elif user.role == 'student':
        # Dashboard Student
        try:
            student = user.student_profile
            grades = student.grades.select_related('course__subject').all()
            courses = Course.objects.filter(
                class_assigned=student.class_assigned
            ).select_related('subject', 'teacher')

            gpa_4 = 0
            if grades.exists():
                # Lấy các môn đã có điểm
                grades_with_total = [g for g in grades if g.total is not None]
                if grades_with_total:
                    # Tính tổng tín chỉ
                    total_credits = sum(g.course.subject.credits for g in grades_with_total)
                    if total_credits > 0:
                        # Tính tổng (GPA_4 * tín chỉ)
                        weighted_sum_4 = sum(g.get_gpa_4() * g.course.subject.credits for g in grades_with_total)
                        gpa_4 = weighted_sum_4 / total_credits
            context.update({
                'student': student,
                'grades': grades,
                'gpa_4': round(gpa_4, 2),
                'total_subjects': courses.count(),
            })
        except Student.DoesNotExist:
            messages.error(request, 'Chưa có thông tin sinh viên! Vui lòng liên hệ admin.')
        except Exception as e:
            messages.error(request, f'Có lỗi xảy ra: {str(e)}')

        return render(request, 'core/dashboards/student.html', context)

    else:
        messages.error(request, 'Vai trò không hợp lệ!')
        return redirect('core:login')


# ==================== DECORATOR KIỂM TRA QUYỀN ====================

def admin_required(function):
    """Decorator yêu cầu user phải là admin"""

    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == 'admin':
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'Bạn không có quyền truy cập chức năng này!')
            return redirect('core:dashboard')

    return wrap




# ==================== CHỨC NĂNG ADMIN ====================

@login_required
@admin_required
def department_list(request):
    """Danh sách khoa"""
    # Tìm kiếm
    search_query = request.GET.get('search', '')
    departments = Department.objects.all()

    if search_query:
        departments = departments.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        )

    departments = departments.order_by('name')

    context = {
        'departments': departments,
        'search_query': search_query,
    }
    return render(request, 'core/admin/departments/list.html', context)

@login_required
@admin_required
def department_create(request):
    """Thêm khoa mới"""
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm khoa thành công!')
            return redirect('core:department_list')
    else:
        form = DepartmentForm()

    context = {
        'form': form,
        'title': 'Thêm khoa mới',
        'button_text': 'Thêm khoa',
    }
    return render(request, 'core/admin/departments/form.html', context)

@login_required
@admin_required
def department_update(request, pk):
    """Sửa thông tin khoa"""
    department = get_object_or_404(Department, pk=pk)

    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật khoa thành công!')
            return redirect('core:department_list')
    else:
        form = DepartmentForm(instance=department)

    context = {
        'form': form,
        'title': f'Sửa khoa: {department.name}',
        'button_text': 'Cập nhật',
        'department': department,
    }
    return render(request, 'core/admin/departments/form.html', context)

@login_required
@admin_required
def department_delete(request, pk):
    """Xóa khoa"""
    department = get_object_or_404(Department, pk=pk)

    # Kiểm tra ràng buộc
    if department.classes.exists():
        messages.error(request,
                       f'Không thể xóa khoa "{department.name}" vì còn {department.classes.count()} lớp liên quan!')
        return redirect('core:department_list')

    if department.teachers.exists():
        messages.error(request,
                       f'Không thể xóa khoa "{department.name}" vì còn {department.teachers.count()} giảng viên liên quan!')
        return redirect('core:department_list')

    if department.subjects.exists():
        messages.error(request,
                       f'Không thể xóa khoa "{department.name}" vì còn {department.subjects.count()} môn học liên quan!')
        return redirect('core:department_list')

    department_name = department.name
    department.delete()
    messages.success(request, f'Đã xóa khoa "{department_name}"!')
    return redirect('core:department_list')


@login_required
@admin_required
def program_list(request):
    """Danh sách chương trình đào tạo"""
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    programs = Program.objects.select_related('department').all()

    if search_query:
        programs = programs.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        )

    if department_filter:
        programs = programs.filter(department_id=department_filter)

    programs = programs.order_by('department__name', 'name')
    departments = Department.objects.all()

    context = {
        'programs': programs,
        'departments': departments,
        'search_query': search_query,
        'department_filter': department_filter,
    }
    return render(request, 'core/admin/programs/list.html', context)

@login_required
@admin_required
def program_create(request):
    """Thêm chương trình đào tạo mới"""
    if request.method == 'POST':
        form = ProgramForm(request.POST)
        if form.is_valid():
            try:
                program = form.save()
                messages.success(request, f'Thêm chương trình "{program.name}" thành công!')
                return redirect('core:program_detail', pk=program.pk)
            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = ProgramForm()

    context = {
        'form': form,
        'title': 'Thêm chương trình đào tạo mới',
        'button_text': 'Thêm chương trình',
    }
    return render(request, 'core/admin/programs/form.html', context)

@login_required
@admin_required
def program_detail(request, pk):
    """Chi tiết chương trình đào tạo"""
    program = get_object_or_404(
        Program.objects.select_related('department'),
        pk=pk
    )

    # Lấy danh sách môn học theo từng kỳ
    subjects_by_semester = {}
    for i in range(1, 9):
        subjects = program.program_subjects.filter(semester=i).select_related('subject')
        if subjects.exists():
            subjects_by_semester[i] = subjects

    # Tính tổng tín chỉ
    total_credits = program.get_total_credits()

    context = {
        'program': program,
        'subjects_by_semester': subjects_by_semester,
        'total_credits': total_credits,
    }
    return render(request, 'core/admin/programs/detail.html', context)

@login_required
@admin_required
def program_update(request, pk):
    """Sửa thông tin chương trình đào tạo"""
    program = get_object_or_404(Program, pk=pk)

    if request.method == 'POST':
        form = ProgramForm(request.POST, instance=program)
        if form.is_valid():
            try:
                program = form.save()
                messages.success(request, f'Cập nhật chương trình "{program.name}" thành công!')
                return redirect('core:program_detail', pk=program.pk)
            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = ProgramForm(instance=program)

    context = {
        'form': form,
        'title': f'Sửa chương trình: {program.name}',
        'button_text': 'Cập nhật',
        'program': program,
    }
    return render(request, 'core/admin/programs/form.html', context)

@login_required
@admin_required
def program_delete(request, pk):
    """Xóa chương trình đào tạo"""
    program = get_object_or_404(Program, pk=pk)

    # Kiểm tra ràng buộc
    if program.classes.exists():
        messages.error(request,
                       f'Không thể xóa chương trình "{program.name}" vì có {program.classes.count()} lớp đang sử dụng!')
        return redirect('core:program_list')

    program_name = program.name
    program.delete()
    messages.success(request, f'Đã xóa chương trình "{program_name}"!')
    return redirect('core:program_list')

@login_required
@admin_required
def program_add_subject(request, pk):
    """Thêm môn học vào chương trình"""
    program = get_object_or_404(Program, pk=pk)

    if request.method == 'POST':
        form = ProgramSubjectForm(request.POST)
        if form.is_valid():
            try:
                subject = form.cleaned_data['subject']
                semester = form.cleaned_data['semester']

                # Kiểm tra trùng
                if ProgramSubject.objects.filter(
                        program=program,
                        subject=subject,
                        semester=semester
                ).exists():
                    messages.error(request, f'Môn "{subject.name}" đã có trong Kỳ {semester}!')
                else:
                    ProgramSubject.objects.create(
                        program=program,
                        subject=subject,
                        semester=semester
                    )
                    messages.success(request, f'Đã thêm môn "{subject.name}" vào Kỳ {semester}!')

                return redirect('core:program_detail', pk=program.pk)
            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = ProgramSubjectForm()

    context = {
        'form': form,
        'program': program,
        'title': f'Thêm môn học vào {program.name}',
        'button_text': 'Thêm môn học',
    }
    return render(request, 'core/admin/programs/add_subject.html', context)

@login_required
@admin_required
def program_remove_subject(request, pk, subject_id):
    """Xóa môn học khỏi chương trình"""
    program = get_object_or_404(Program, pk=pk)
    program_subject = get_object_or_404(ProgramSubject, pk=subject_id, program=program)

    subject_name = program_subject.subject.name
    semester = program_subject.semester
    program_subject.delete()

    messages.success(request, f'Đã xóa môn "{subject_name}" khỏi Kỳ {semester}!')
    return redirect('core:program_detail', pk=program.pk)


@login_required
@admin_required
def class_list(request):
    """Danh sách lớp"""
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    classes = Class.objects.select_related('department').all()

    if search_query:
        classes = classes.filter(Q(name__icontains=search_query))

    if department_filter:
        classes = classes.filter(department_id=department_filter)

    classes = classes.order_by('-year', 'name')
    departments = Department.objects.all()

    context = {
        'classes': classes,
        'departments': departments,
        'search_query': search_query,
        'department_filter': department_filter,
    }
    return render(request, 'core/admin/classes/list.html', context)

@login_required
@admin_required
def class_detail(request, pk):
    """Chi tiết lớp và danh sách sinh viên"""
    class_obj = get_object_or_404(
        Class.objects.select_related('department', 'program'),
        pk=pk
    )

    # Lấy danh sách sinh viên trong lớp
    students = Student.objects.filter(
        class_assigned=class_obj
    ).select_related('user').order_by('student_id')

    # Thống kê
    total_students = students.count()
    male_count = students.filter(user__first_name__icontains='Văn').count()  # Ước lượng
    female_count = total_students - male_count

    context = {
        'class_obj': class_obj,
        'students': students,
        'total_students': total_students,
        'male_count': male_count,
        'female_count': female_count,
    }
    return render(request, 'core/admin/classes/detail.html', context)

@login_required
@admin_required
def class_create(request):
    """Thêm lớp mới"""
    if request.method == 'POST':
        form = ClassForm(request.POST)
        if form.is_valid():
            # Lưu lớp mới
            new_class = form.save()

            # Tự động tạo lớp học phần cho kỳ hiện tại
            try:
                # Lấy danh sách môn học trong kỳ hiện tại
                program_subjects = ProgramSubject.objects.filter(
                    program=new_class.program,
                    semester=new_class.current_semester
                ).select_related('subject')

                # Tạo các Course
                created_count = 0
                for ps in program_subjects:
                    Course.objects.create(
                        subject=ps.subject,
                        class_assigned=new_class,
                        semester=f'Kỳ {new_class.current_semester}',
                        teacher=None,  # Để trống
                        schedule='',  # Để trống
                        room=''  # Để trống
                    )
                    created_count += 1

                # Thông báo thành công
                if created_count > 0:
                    messages.success(
                        request,
                        f'Thêm lớp "{new_class.name}" thành công! '
                        f'Đã tạo {created_count} lớp học phần cho Kỳ {new_class.current_semester}.'
                    )
                else:
                    messages.warning(
                        request,
                        f'Thêm lớp "{new_class.name}" thành công, '
                        f'nhưng chương trình đào tạo chưa có môn học nào trong Kỳ {new_class.current_semester}!'
                    )

            except Exception as e:
                messages.error(request, f'Lớp đã được tạo nhưng có lỗi khi tạo lớp học phần: {str(e)}')

            return redirect('core:class_list')
    else:
        form = ClassForm()

    context = {
        'form': form,
        'title': 'Thêm lớp mới',
        'button_text': 'Thêm lớp',
    }
    return render(request, 'core/admin/classes/form.html', context)

@login_required
@admin_required
def class_update(request, pk):
    """Sửa thông tin lớp"""
    class_obj = get_object_or_404(Class, pk=pk)

    if request.method == 'POST':
        form = ClassForm(request.POST, instance=class_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật lớp thành công!')
            return redirect('core:class_list')
    else:
        form = ClassForm(instance=class_obj)

    context = {
        'form': form,
        'title': f'Sửa lớp: {class_obj.name}',
        'button_text': 'Cập nhật',
        'class_obj': class_obj,
    }
    return render(request, 'core/admin/classes/form.html', context)

@login_required
@admin_required
def class_delete(request, pk):
    """Xóa lớp"""
    class_obj = get_object_or_404(Class, pk=pk)

    # Kiểm tra ràng buộc
    if class_obj.students.exists():
        messages.error(request, f'Không thể xóa lớp "{class_obj.name}" vì còn {class_obj.students.count()} sinh viên!')
        return redirect('core:class_list')

    if class_obj.courses.exists():
        messages.error(request,
                       f'Không thể xóa lớp "{class_obj.name}" vì còn {class_obj.courses.count()} lớp học liên quan!')
        return redirect('core:class_list')

    class_name = class_obj.name
    class_obj.delete()
    messages.success(request, f'Đã xóa lớp "{class_name}"!')
    return redirect('core:class_list')


@login_required
@admin_required
def class_advance_semester(request, pk):
    """Chuyển kỳ cho một lớp cụ thể"""
    class_obj = get_object_or_404(Class, pk=pk)

    # Kiểm tra có thể chuyển kỳ không
    if not class_obj.can_advance_semester():
        messages.error(request, f'Lớp "{class_obj.name}" đã ở Kỳ 8 (kỳ cuối), không thể chuyển kỳ!')
        return redirect('core:class_list')

    # Kiểm tra có chương trình đào tạo không
    if not class_obj.program:
        messages.error(request, f'Lớp "{class_obj.name}" chưa được gán chương trình đào tạo!')
        return redirect('core:class_list')

    if request.method == 'POST':
        try:
            # Tăng học kỳ
            old_semester = class_obj.current_semester
            class_obj.current_semester += 1
            new_semester = class_obj.current_semester
            class_obj.save()

            # Lấy danh sách môn học trong kỳ mới
            program_subjects = ProgramSubject.objects.filter(
                program=class_obj.program,
                semester=new_semester
            ).select_related('subject')

            if not program_subjects.exists():
                messages.warning(request,
                                 f'Đã chuyển lớp "{class_obj.name}" lên Kỳ {new_semester}, nhưng không có môn học nào trong kỳ này!')
                return redirect('core:class_list')

            # Tạo các Course mới
            created_count = 0
            for ps in program_subjects:
                # Kiểm tra xem Course đã tồn tại chưa
                if not Course.objects.filter(
                        subject=ps.subject,
                        class_assigned=class_obj,
                        semester=f'Kỳ {new_semester}'
                ).exists():
                    Course.objects.create(
                        subject=ps.subject,
                        class_assigned=class_obj,
                        semester=f'Kỳ {new_semester}',
                        teacher=None,  # Để trống
                        schedule='',  # Để trống
                        room=''  # Để trống
                    )
                    created_count += 1

            messages.success(request,
                             f'Đã chuyển lớp "{class_obj.name}" từ Kỳ {old_semester} lên Kỳ {new_semester}! '
                             f'Đã tạo {created_count} lớp học phần mới.')
            return redirect('core:class_list')

        except Exception as e:
            messages.error(request, f'Có lỗi xảy ra: {str(e)}')
            return redirect('core:class_list')

    # GET request - Hiển thị trang xác nhận
    context = {
        'class_obj': class_obj,
        'new_semester': class_obj.current_semester + 1,
    }
    return render(request, 'core/admin/classes/advance_semester_confirm.html', context)


@login_required
@admin_required
def advance_all_semesters(request):
    """Chuyển kỳ cho TẤT CẢ các lớp"""
    if request.method == 'POST':
        try:
            # Lấy tất cả các lớp có thể chuyển kỳ
            classes = Class.objects.filter(
                current_semester__lt=8,
                program__isnull=False
            )

            if not classes.exists():
                messages.warning(request, 'Không có lớp nào có thể chuyển kỳ!')
                return redirect('core:class_list')

            total_classes = 0
            total_courses = 0

            for class_obj in classes:
                old_semester = class_obj.current_semester
                class_obj.current_semester += 1
                new_semester = class_obj.current_semester
                class_obj.save()
                total_classes += 1

                # Lấy danh sách môn học trong kỳ mới
                program_subjects = ProgramSubject.objects.filter(
                    program=class_obj.program,
                    semester=new_semester
                ).select_related('subject')

                # Tạo các Course mới
                for ps in program_subjects:
                    if not Course.objects.filter(
                            subject=ps.subject,
                            class_assigned=class_obj,
                            semester=f'Kỳ {new_semester}'
                    ).exists():
                        Course.objects.create(
                            subject=ps.subject,
                            class_assigned=class_obj,
                            semester=f'Kỳ {new_semester}',
                            teacher=None,
                            schedule='',
                            room=''
                        )
                        total_courses += 1

            messages.success(request,
                             f'Đã chuyển {total_classes} lớp lên kỳ mới! '
                             f'Tạo tổng cộng {total_courses} lớp học phần mới.')
            return redirect('core:class_list')

        except Exception as e:
            messages.error(request, f'Có lỗi xảy ra: {str(e)}')
            return redirect('core:class_list')

    # GET request - Hiển thị trang xác nhận
    classes = Class.objects.filter(
        current_semester__lt=8,
        program__isnull=False
    )

    context = {
        'classes': classes,
        'total_classes': classes.count(),
    }
    return render(request, 'core/admin/classes/advance_all_confirm.html', context)


@login_required
@admin_required
def class_complete(request, pk):
    """Đánh dấu lớp đã hoàn thành chương trình"""
    class_obj = get_object_or_404(Class, pk=pk)

    # Kiểm tra có thể hoàn thành không
    if not class_obj.can_complete():
        if class_obj.is_completed():
            messages.warning(request, f'Lớp "{class_obj.name}" đã được đánh dấu hoàn thành trước đó!')
        else:
            messages.error(request, f'Lớp "{class_obj.name}" chưa ở Kỳ 8, không thể đánh dấu hoàn thành!')
        return redirect('core:class_list')

    # Kiểm tra có chương trình đào tạo không
    if not class_obj.program:
        messages.error(request, f'Lớp "{class_obj.name}" chưa được gán chương trình đào tạo!')
        return redirect('core:class_list')

    if request.method == 'POST':
        try:
            # Đánh dấu hoàn thành bằng cách set current_semester = 9
            old_semester = class_obj.current_semester
            class_obj.current_semester = 9
            class_obj.save()

            messages.success(request,
                             f'Đã đánh dấu lớp "{class_obj.name}" hoàn thành chương trình học! '
                             f'Lớp này sẽ không còn hiển thị trong danh sách lớp học phần của giảng viên.')
            return redirect('core:class_list')

        except Exception as e:
            messages.error(request, f'Có lỗi xảy ra: {str(e)}')
            return redirect('core:class_list')

    # GET request - Hiển thị trang xác nhận
    context = {
        'class_obj': class_obj,
    }
    return render(request, 'core/admin/classes/complete_confirm.html', context)


@login_required
@admin_required
def subject_list(request):
    """Danh sách môn học"""
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    subjects = Subject.objects.select_related('department').all()

    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        )

    if department_filter:
        subjects = subjects.filter(department_id=department_filter)

    subjects = subjects.order_by('name')
    departments = Department.objects.all()

    context = {
        'subjects': subjects,
        'departments': departments,
        'search_query': search_query,
        'department_filter': department_filter,
    }
    return render(request, 'core/admin/subjects/list.html', context)

@login_required
@admin_required
def subject_create(request):
    """Thêm môn học mới"""
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm môn học thành công!')
            return redirect('core:subject_list')
    else:
        form = SubjectForm()

    context = {
        'form': form,
        'title': 'Thêm môn học mới',
        'button_text': 'Thêm môn học',
    }
    return render(request, 'core/admin/subjects/form.html', context)

@login_required
@admin_required
def subject_update(request, pk):
    """Sửa thông tin môn học"""
    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật môn học thành công!')
            return redirect('core:subject_list')
    else:
        form = SubjectForm(instance=subject)

    context = {
        'form': form,
        'title': f'Sửa môn học: {subject.name}',
        'button_text': 'Cập nhật',
        'subject': subject,
    }
    return render(request, 'core/admin/subjects/form.html', context)

@login_required
@admin_required
def subject_delete(request, pk):
    """Xóa môn học"""
    subject = get_object_or_404(Subject, pk=pk)

    # Kiểm tra ràng buộc
    if subject.courses.exists():
        messages.error(request,
                       f'Không thể xóa môn "{subject.name}" vì còn {subject.courses.count()} lớp học đang dạy môn này!')
        return redirect('core:subject_list')

    subject_name = subject.name
    subject.delete()
    messages.success(request, f'Đã xóa môn học "{subject_name}"!')
    return redirect('core:subject_list')


@login_required
@admin_required
def teacher_list(request):
    """Danh sách giảng viên"""
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')

    teachers = Teacher.objects.select_related('user', 'department').annotate(
        full_name=Concat('user__last_name', Value(' '), 'user__first_name', output_field=CharField()),
        current_courses_count=Count(
            'courses',
            filter=Q(
                courses__semester=Concat(
                    Value('Kỳ '),
                    F('courses__class_assigned__current_semester'),
                    output_field=CharField()
                )
            )
        )
    )

    if search_query:
        teachers = teachers.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(full_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__username__icontains=search_query)
        )

    if department_filter:
        teachers = teachers.filter(department_id=department_filter)

    teachers = teachers.order_by('user__first_name', 'user__last_name')
    departments = Department.objects.all()

    context = {
        'teachers': teachers,
        'departments': departments,
        'search_query': search_query,
        'department_filter': department_filter,
    }
    return render(request, 'core/admin/teachers/list.html', context)

@login_required
@admin_required
def teacher_create(request):
    """Thêm giảng viên mới"""
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            try:
                # Kiểm tra username đã tồn tại chưa
                username = form.cleaned_data['username']
                if User.objects.filter(username=username).exists():
                    messages.error(request, f'Tên đăng nhập "{username}" đã tồn tại!')
                    return render(request, 'core/admin/teachers/form.html', {
                        'form': form,
                        'title': 'Thêm giảng viên mới',
                        'button_text': 'Thêm giảng viên',
                    })

                # Tạo User
                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data['password'],
                    email=form.cleaned_data['email'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    phone=form.cleaned_data.get('phone', ''),
                    gender=form.cleaned_data['gender'],
                    role='teacher'
                )

                # Tạo Teacher
                teacher = form.save(commit=False)
                teacher.user = user
                teacher.save()

                messages.success(request, f'Thêm giảng viên "{user.get_full_name()}" thành công!')
                return redirect('core:teacher_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = TeacherForm()

    context = {
        'form': form,
        'title': 'Thêm giảng viên mới',
        'button_text': 'Thêm giảng viên',
    }
    return render(request, 'core/admin/teachers/form.html', context)

@login_required
@admin_required
def teacher_update(request, pk):
    """Sửa thông tin giảng viên"""
    teacher = get_object_or_404(Teacher, pk=pk)

    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            try:
                # Cập nhật User
                user = teacher.user
                user.first_name = form.cleaned_data['first_name']
                user.last_name = form.cleaned_data['last_name']
                user.email = form.cleaned_data['email']
                user.phone = form.cleaned_data.get('phone', '')
                user.gender = form.cleaned_data['gender']

                # Cập nhật password nếu có
                new_password = form.cleaned_data.get('password')
                if new_password:
                    user.set_password(new_password)

                user.save()

                # Cập nhật Teacher
                form.save()

                messages.success(request, f'Cập nhật giảng viên "{user.get_full_name()}" thành công!')
                return redirect('core:teacher_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = TeacherForm(instance=teacher)

    context = {
        'form': form,
        'title': f'Sửa giảng viên: {teacher.user.get_full_name()}',
        'button_text': 'Cập nhật',
        'teacher': teacher,
    }
    return render(request, 'core/admin/teachers/form.html', context)

@login_required
@admin_required
def teacher_delete(request, pk):
    """Xóa giảng viên"""
    teacher = get_object_or_404(Teacher, pk=pk)

    # Kiểm tra ràng buộc
    if teacher.courses.exists():
        messages.error(request,
                       f'Không thể xóa giảng viên "{teacher.user.get_full_name()}" vì đang dạy {teacher.courses.count()} lớp học!')
        return redirect('core:teacher_list')

    teacher_name = teacher.user.get_full_name()
    user = teacher.user

    # Xóa Teacher và User
    teacher.delete()
    user.delete()

    messages.success(request, f'Đã xóa giảng viên "{teacher_name}"!')
    return redirect('core:teacher_list')


@login_required
@admin_required
def student_list(request):
    """Danh sách sinh viên"""
    search_query = request.GET.get('search', '')
    class_filter = request.GET.get('class', '')

    from django.db.models.functions import Concat
    from django.db.models import Value, CharField

    students = Student.objects.select_related('user', 'class_assigned').annotate(
        full_name=Concat('user__last_name', Value(' '), 'user__first_name', output_field=CharField())
    )

    if search_query:
        students = students.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(full_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(student_id__icontains=search_query)
        )

    if class_filter:
        students = students.filter(class_assigned_id=class_filter)

    students = students.order_by('student_id')
    classes = Class.objects.all()

    context = {
        'students': students,
        'classes': classes,
        'search_query': search_query,
        'class_filter': class_filter,
    }
    return render(request, 'core/admin/students/list.html', context)

@login_required
@admin_required
def student_detail(request, pk):
    """Chi tiết sinh viên và bảng điểm"""
    student = get_object_or_404(
        Student.objects.select_related('user', 'class_assigned__department', 'class_assigned__program'),
        pk=pk
    )

    # Lấy tất cả điểm của sinh viên
    grades = Grade.objects.filter(
        student=student
    ).select_related(
        'course__subject',
        'course__teacher__user',
        'course__class_assigned'
    ).order_by('-course__semester', 'course__subject__name')

    # Tính GPA và thống kê
    grades_with_total = [g for g in grades if g.total is not None]

    if grades_with_total:
        # Tính GPA thang 10
        total_credits = sum([g.course.subject.credits for g in grades_with_total])
        weighted_sum = sum([g.total * g.course.subject.credits for g in grades_with_total])
        gpa_10 = weighted_sum / total_credits if total_credits > 0 else 0

        # Tính GPA thang 4.0
        weighted_sum_4 = sum([g.get_gpa_4() * g.course.subject.credits for g in grades_with_total])
        gpa_4 = weighted_sum_4 / total_credits if total_credits > 0 else 0

        # Đếm số môn theo xếp loại
        excellent = len([g for g in grades_with_total if g.total >= 8.5])
        good = len([g for g in grades_with_total if 7.0 <= g.total < 8.5])
        average = len([g for g in grades_with_total if 5.5 <= g.total < 7.0])
        below_average = len([g for g in grades_with_total if 4.0 <= g.total < 5.5])
        weak = len([g for g in grades_with_total if g.total < 4.0])
    else:
        gpa_10 = 0
        gpa_4 = 0
        total_credits = 0
        excellent = good = average = below_average = weak = 0

    context = {
        'student': student,
        'grades': grades,
        'gpa_10': round(gpa_10, 2),
        'gpa_4': round(gpa_4, 2),
        'total_credits': total_credits,
        'excellent': excellent,
        'good': good,
        'average': average,
        'below_average': below_average,
        'weak': weak,
        'total_subjects': grades.count(),
        'graded_subjects': len(grades_with_total),
    }
    return render(request, 'core/admin/students/detail.html', context)

@login_required
@admin_required
def student_create(request):
    """Thêm sinh viên mới"""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            try:
                # Kiểm tra username đã tồn tại chưa
                username = form.cleaned_data['username']
                if User.objects.filter(username=username).exists():
                    messages.error(request, f'Tên đăng nhập "{username}" đã tồn tại!')
                    return render(request, 'core/admin/students/form.html', {
                        'form': form,
                        'title': 'Thêm sinh viên mới',
                        'button_text': 'Thêm sinh viên',
                    })

                # Kiểm tra student_id đã tồn tại chưa
                student_id = form.cleaned_data['student_id']
                if Student.objects.filter(student_id=student_id).exists():
                    messages.error(request, f'Mã sinh viên "{student_id}" đã tồn tại!')
                    return render(request, 'core/admin/students/form.html', {
                        'form': form,
                        'title': 'Thêm sinh viên mới',
                        'button_text': 'Thêm sinh viên',
                    })

                # Kiểm tra sĩ số lớp
                selected_class = form.cleaned_data.get('class_assigned')
                print('So sinh vien:', selected_class.students.count(), 'Si so', selected_class.student_count)
                if selected_class:
                    if selected_class.students.count() >= selected_class.student_count:
                        messages.error(request, f'Lớp {selected_class.name} đã đầy, không thể thêm sinh viên!')
                        return render(request, 'core/admin/students/form.html', {
                            'form': form,
                            'title': 'Thêm sinh viên mới',
                            'button_text': 'Thêm sinh viên',
                        })

                # Tạo User
                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data['password'],
                    email=form.cleaned_data['email'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    phone=form.cleaned_data.get('phone', ''),
                    gender=form.cleaned_data['gender'],
                    role='student'
                )

                # Tạo Student
                student = form.save(commit=False)
                student.user = user
                student.save()

                messages.success(request,
                                 f'Thêm sinh viên "{user.get_full_name()}" (Mã: {student.student_id}) thành công!')
                return redirect('core:student_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = StudentForm()

    context = {
        'form': form,
        'title': 'Thêm sinh viên mới',
        'button_text': 'Thêm sinh viên',
    }
    return render(request, 'core/admin/students/form.html', context)

@login_required
@admin_required
def student_update(request, pk):
    """Sửa thông tin sinh viên"""
    student = get_object_or_404(Student, pk=pk)
    old_class = student.class_assigned  # Lưu lớp cũ

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            try:
                # Kiểm tra sĩ số lớp nếu admin thay đổi lớp
                selected_class = form.cleaned_data.get('class_assigned')
                if selected_class:
                    # Nếu lớp mới khác lớp hiện tại
                    if old_class != selected_class:
                        if selected_class.students.count() >= selected_class.student_count:
                            messages.error(
                                request,
                                f'Lớp {selected_class.name} đã đầy, không thể chuyển sinh viên vào lớp này!'
                            )
                            return render(request, 'core/admin/students/form.html', {
                                'form': form,
                                'title': f'Sửa sinh viên: {student.user.get_full_name()}',
                                'button_text': 'Cập nhật',
                                'student': student,
                            })

                # Cập nhật User
                user = student.user
                user.first_name = form.cleaned_data['first_name']
                user.last_name = form.cleaned_data['last_name']
                user.email = form.cleaned_data['email']
                user.phone = form.cleaned_data.get('phone', '')
                user.gender = form.cleaned_data['gender']

                # Cập nhật password nếu có
                new_password = form.cleaned_data.get('password')
                if new_password:
                    user.set_password(new_password)

                user.save()

                # Cập nhật Student
                form.save()

                messages.success(request, f'Cập nhật sinh viên "{user.get_full_name()}" thành công!')
                return redirect('core:student_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = StudentForm(instance=student)

    context = {
        'form': form,
        'title': f'Sửa sinh viên: {student.user.get_full_name()}',
        'button_text': 'Cập nhật',
        'student': student,
    }
    return render(request, 'core/admin/students/form.html', context)

@login_required
@admin_required
def student_delete(request, pk):
    """Xóa sinh viên"""
    student = get_object_or_404(Student, pk=pk)

    # Kiểm tra ràng buộc
    if student.grades.exists():
        messages.error(request,
                       f'Không thể xóa sinh viên "{student.user.get_full_name()}" vì đã có {student.grades.count()} bản ghi điểm!')
        return redirect('core:student_list')

    student_name = student.user.get_full_name()
    student_id = student.student_id
    user = student.user

    # Xóa Student và User
    student.delete()
    user.delete()

    messages.success(request, f'Đã xóa sinh viên "{student_name}" (Mã: {student_id})!')
    return redirect('core:student_list')


@login_required
@admin_required
def student_import(request):
    """
    VIEW 1: Form upload file Excel/CSV
    URL: /students/import/
    """
    if request.method == 'POST':
        form = ImportStudentsForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                file = request.FILES['file']
                file_name = file.name.lower()

                # Đọc file theo định dạng
                if file_name.endswith('.csv'):
                    df = pd.read_csv(file, encoding='utf-8-sig')
                else:  # Excel (.xlsx, .xls)
                    df = pd.read_excel(file)

                # Chuẩn hóa tên cột (bỏ khoảng trắng thừa)
                df.columns = df.columns.str.strip()

                # Kiểm tra các cột bắt buộc
                required_columns = ['Mã SV', 'Họ', 'Tên', 'Email', 'Lớp']
                missing_columns = [col for col in required_columns if col not in df.columns]

                if missing_columns:
                    messages.error(request, f'File thiếu các cột bắt buộc: {", ".join(missing_columns)}')
                    return render(request, 'core/admin/students/import.html', {'form': form})

                # Lưu dữ liệu vào session để preview
                request.session['import_data'] = df.to_json()
                return redirect('core:student_import_preview')

            except Exception as e:
                messages.error(request, f'Lỗi đọc file: {str(e)}')
    else:
        form = ImportStudentsForm()

    context = {
        'form': form,
        'title': 'Import Sinh viên từ File',
    }
    return render(request, 'core/admin/students/import.html', context)


@login_required
@admin_required
def student_import_preview(request):
    """
    VIEW 2: Xem trước và validate dữ liệu
    URL: /students/import/preview/
    """
    # Lấy dữ liệu từ session
    import_data_json = request.session.get('import_data')

    if not import_data_json:
        messages.error(request, 'Không tìm thấy dữ liệu import!')
        return redirect('core:student_import')

    df = pd.read_json(io.StringIO(import_data_json))

    # Chuẩn bị dữ liệu preview
    preview_data = []
    errors = []

    for index, row in df.iterrows():
        row_num = index + 2  # +2 vì: +1 cho index từ 0, +1 cho dòng header
        row_data = {
            'row_num': row_num,
            'student_id': str(row.get('Mã SV', '')).strip(),
            'last_name': str(row.get('Họ', '')).strip(),
            'first_name': str(row.get('Tên', '')).strip(),
            'email': str(row.get('Email', '')).strip(),
            'phone': str(row.get('Số điện thoại', '')).strip() if pd.notna(row.get('Số điện thoại')) else '',
            'gender': str(row.get('Giới tính', '')).strip(),
            'date_of_birth': row.get('Ngày sinh', ''),
            'address': str(row.get('Địa chỉ', '')).strip() if pd.notna(row.get('Địa chỉ')) else '',
            'class_name': str(row.get('Lớp', '')).strip(),
            'errors': [],
            'warnings': [],
        }

        # === VALIDATION ===

        # 1. Kiểm tra các trường bắt buộc
        if not row_data['student_id']:
            row_data['errors'].append('Thiếu Mã SV')
        if not row_data['last_name']:
            row_data['errors'].append('Thiếu Họ')
        if not row_data['first_name']:
            row_data['errors'].append('Thiếu Tên')
        if not row_data['email']:
            row_data['errors'].append('Thiếu Email')
        if not row_data['class_name']:
            row_data['errors'].append('Thiếu Lớp')
        if not row_data['gender']:
            row_data['errors'].append('Thiếu Giới tính')

        # 2. Validate email
        if row_data['email']:
            try:
                validate_email(row_data['email'])
            except ValidationError:
                row_data['errors'].append('Email không đúng định dạng')

        # 3. Validate giới tính
        if row_data['gender']:
            gender_lower = row_data['gender'].lower()
            if gender_lower not in ['nam', 'nữ', 'male', 'female', 'm', 'f', 'nu']:
                row_data['errors'].append('Giới tính phải là "Nam" hoặc "Nữ"')
            else:
                # Chuẩn hóa giới tính về "Nam" hoặc "Nữ"
                if gender_lower in ['nam', 'male', 'm']:
                    row_data['gender'] = 'Nam'
                elif gender_lower in ['nữ', 'nu', 'female', 'f']:
                    row_data['gender'] = 'Nữ'

        # 4. Kiểm tra mã SV đã tồn tại
        if row_data['student_id']:
            if Student.objects.filter(student_id=row_data['student_id']).exists():
                row_data['warnings'].append('Mã SV đã tồn tại (sẽ bỏ qua)')

        # 5. Kiểm tra username đã tồn tại
        if row_data['student_id']:
            if User.objects.filter(username=row_data['student_id']).exists():
                row_data['warnings'].append('Username đã tồn tại (sẽ bỏ qua)')

        # 6. Kiểm tra lớp có tồn tại không
        if row_data['class_name']:
            if not Class.objects.filter(name=row_data['class_name']).exists():
                row_data['errors'].append('Lớp không tồn tại trong hệ thống')

        # 7. Kiểm tra sĩ số lớp
        if row_data['class_name']:
            class_obj = Class.objects.filter(name=row_data['class_name']).first()
            if class_obj:
                if class_obj.students.count() >= class_obj.student_count:
                    row_data['errors'].append('Lớp đã đầy')

        # 8. Xử lý ngày sinh
        if pd.notna(row_data['date_of_birth']):
            try:
                if isinstance(row_data['date_of_birth'], str):
                    row_data['date_of_birth'] = datetime.strptime(row_data['date_of_birth'], '%m/%d/%Y').date()
                elif isinstance(row_data['date_of_birth'], pd.Timestamp):
                    row_data['date_of_birth'] = row_data['date_of_birth'].date()
            except:
                row_data['date_of_birth'] = None
                row_data['warnings'].append('Ngày sinh không đúng định dạng (sẽ để trống)')
        else:
            row_data['date_of_birth'] = None

        # Xử lý số điện thoại đơn giản
        row_data['phone'] = str(row.get('Số điện thoại', '')).strip().lstrip("'")
        if not row_data['phone'] or row_data['phone'].lower() == 'nan':
            row_data['phone'] = ''

        # Validate số điện thoại (nếu có)
        if row_data['phone'] and not row_data['phone'].startswith('0'):
            row_data['phone'] = '0' + row_data['phone']  # Thêm số 0 nếu bị mất

        # Thêm vào danh sách
        preview_data.append(row_data)

        # Ghi lại các lỗi nghiêm trọng
        if row_data['errors']:
            errors.append(f"Dòng {row_num}: {', '.join(row_data['errors'])}")

    # Đếm số lượng
    total_rows = len(preview_data)
    valid_rows = len([r for r in preview_data if not r['errors'] and not r['warnings']])
    warning_rows = len([r for r in preview_data if r['warnings'] and not r['errors']])
    error_rows = len([r for r in preview_data if r['errors']])

    context = {
        'preview_data': preview_data,
        'total_rows': total_rows,
        'valid_rows': valid_rows,
        'warning_rows': warning_rows,
        'error_rows': error_rows,
        'has_errors': error_rows > 0,
    }

    return render(request, 'core/admin/students/import_preview.html', context)


@login_required
@admin_required
def student_import_confirm(request):
    """Xác nhận và thực hiện import vào database"""
    if request.method != 'POST':
        return redirect('core:student_import')

    import_data_json = request.session.get('import_data')
    if not import_data_json:
        messages.error(request, 'Không tìm thấy dữ liệu import!')
        return redirect('core:student_import')

    df = pd.read_json(io.StringIO(import_data_json))

    success_count = 0
    skip_count = 0
    error_count = 0
    error_details = []

    # Lấy dữ liệu hiện tại
    existing_student_ids = set(Student.objects.values_list('student_id', flat=True))
    existing_usernames = set(User.objects.values_list('username', flat=True))
    existing_classes = {c.name: c for c in Class.objects.all()}

    # Tạm thời lưu sĩ số lớp trong batch import
    class_counts_temp = {c.name: c.students.count() for c in existing_classes.values()}

    users_to_create = []
    students_to_create = []

    for index, row in df.iterrows():
        row_num = index + 2
        try:
            student_id = str(row.get('Mã SV', '')).strip()
            last_name = str(row.get('Họ', '')).strip()
            first_name = str(row.get('Tên', '')).strip()
            email = str(row.get('Email', '')).strip()
            phone = str(row.get('Số điện thoại', '')).strip() if pd.notna(row.get('Số điện thoại')) else ''
            gender_raw = str(row.get('Giới tính', '')).strip()
            address = str(row.get('Địa chỉ', '')).strip() if pd.notna(row.get('Địa chỉ')) else ''
            class_name = str(row.get('Lớp', '')).strip()
            date_of_birth = row.get('Ngày sinh', None)

            # Kiểm tra thông tin bắt buộc
            if not all([student_id, last_name, first_name, email, class_name, gender_raw]):
                error_count += 1
                error_details.append(f"Dòng {row_num}: Thiếu thông tin bắt buộc")
                continue

            # Xử lý giới tính
            gender_lower = gender_raw.lower()
            if gender_lower == 'nam':
                gender = 'male'
            elif gender_lower == 'nữ' or gender_lower == 'nu':
                gender = 'female'
            else:
                error_count += 1
                error_details.append(f"Dòng {row_num}: Giới tính không hợp lệ (phải là Nam hoặc Nữ)")
                continue

            # Kiểm tra trùng lặp
            if student_id in existing_student_ids or student_id in existing_usernames:
                skip_count += 1
                continue

            # Kiểm tra lớp tồn tại
            class_obj = existing_classes.get(class_name)
            if not class_obj:
                error_count += 1
                error_details.append(f"Dòng {row_num}: Lớp '{class_name}' không tồn tại")
                continue

            # Kiểm tra sĩ số lớp tạm thời
            if class_counts_temp[class_name] >= class_obj.student_count:
                skip_count += 1
                error_details.append(f"Dòng {row_num}: Lớp '{class_name}' đã đầy, không thể thêm sinh viên")
                continue

            # Tăng sĩ số tạm thời
            class_counts_temp[class_name] += 1

            # Xử lý ngày sinh
            if pd.notna(date_of_birth):
                try:
                    if isinstance(date_of_birth, str):
                        date_of_birth = datetime.strptime(date_of_birth, '%m/%d/%Y').date()
                    elif isinstance(date_of_birth, pd.Timestamp):
                        date_of_birth = date_of_birth.date()
                except:
                    date_of_birth = None
            else:
                date_of_birth = None

            # Xử lý số điện thoại
            phone = str(row.get('Số điện thoại', '')).strip().lstrip("'")
            if not phone or phone.lower() == 'nan':
                phone = ''
            if phone and not phone.startswith('0'):
                phone = '0' + phone

            # Tạo user object (password hash sau)
            user = User(
                username=student_id,
                password='',
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                gender=gender,
                role='student'
            )
            users_to_create.append(user)

            # Lưu mapping student
            students_to_create.append({
                'username': student_id,
                'student_id': student_id,
                'date_of_birth': date_of_birth,
                'address': address,
                'class_obj': class_obj
            })

        except Exception as e:
            error_count += 1
            error_details.append(f"Dòng {row_num}: {str(e)}")

    # Hash password batch
    from django.contrib.auth.hashers import make_password
    for user in users_to_create:
        user.password = make_password(user.username)  # password = username tạm thời

    # Bulk create với transaction
    from django.db import transaction
    try:
        with transaction.atomic():
            if users_to_create:
                User.objects.bulk_create(users_to_create, batch_size=100)
                success_count = len(users_to_create)

            if students_to_create:
                usernames = [s['username'] for s in students_to_create]
                user_map = {u.username: u for u in User.objects.filter(username__in=usernames)}

                students_objs = []
                for s_data in students_to_create:
                    user = user_map.get(s_data['username'])
                    if user:
                        students_objs.append(Student(
                            user=user,
                            student_id=s_data['student_id'],
                            date_of_birth=s_data['date_of_birth'],
                            address=s_data['address'],
                            class_assigned=s_data['class_obj']
                        ))

                Student.objects.bulk_create(students_objs, batch_size=100)

    except Exception as e:
        messages.error(request, f'Lỗi khi import: {str(e)}')
        return redirect('core:student_import')

    # Xóa session
    del request.session['import_data']

    # Hiển thị kết quả
    messages.success(request, f'✅ Thành công: {success_count} sinh viên')
    if skip_count > 0:
        messages.warning(request, f'⚠️ Bỏ qua: {skip_count} sinh viên (đã tồn tại hoặc lớp đầy)')
    if error_count > 0:
        messages.error(request, f'❌ Lỗi: {error_count} sinh viên')
        for error in error_details[:10]:
            messages.error(request, error)
        if len(error_details) > 10:
            messages.error(request, f'... và {len(error_details) - 10} lỗi khác')

    return redirect('core:student_list')


@login_required
@admin_required
def course_list(request):
    """Danh sách lớp học"""
    search_query = request.GET.get('search', '')
    semester_filter = request.GET.get('semester', '')
    teacher_filter = request.GET.get('teacher', '')
    class_filter = request.GET.get('class', '')
    unassigned_filter = request.GET.get('unassigned', '')

    # courses = Course.objects.filter(
    #     semester=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
    # ).select_related('subject', 'class_assigned', 'teacher__user').annotate(
    #     teacher_full_name=Concat(
    #         'teacher__user__last_name',
    #         Value(' '),
    #         'teacher__user__first_name',
    #         output_field=CharField()
    #     )
    # )
    courses = Course.objects.select_related(
        'subject', 'class_assigned', 'teacher__user'
    ).annotate(
        teacher_full_name=Concat(
            'teacher__user__last_name',
            Value(' '),
            'teacher__user__first_name',
            output_field=CharField()
        )
    )


    if search_query:
        courses = courses.filter(
            Q(subject__name__icontains=search_query) |
            Q(subject__code__icontains=search_query) |
            Q(teacher__user__first_name__icontains=search_query) |
            Q(teacher__user__last_name__icontains=search_query) |
            Q(teacher_full_name__icontains=search_query)
        )

    if unassigned_filter == 'true':
        courses = courses.filter(
            Q(teacher__isnull=True) |  # Chưa có giảng viên
            Q(schedule__isnull=True) |  # Chưa có lịch học
            Q(room__isnull=True)  # Chưa có phòng học
        ).distinct()

    if semester_filter:
        courses = courses.filter(semester=semester_filter)

    if teacher_filter:
        courses = courses.filter(teacher_id=teacher_filter)

    if class_filter:
        courses = courses.filter(class_assigned_id=class_filter)

    courses = courses.order_by('subject__name')

    # Lấy danh sách unique semesters
    semesters = Course.objects.values_list('semester', flat=True).distinct().order_by('-semester')
    teachers = Teacher.objects.select_related('user').all()
    classes = Class.objects.all()

    context = {
        'courses': courses,
        'semesters': semesters,
        'teachers': teachers,
        'classes': classes,
        'search_query': search_query,
        'semester_filter': semester_filter,
        'teacher_filter': teacher_filter,
        'class_filter': class_filter,
        'unassigned_filter': unassigned_filter,
    }
    return render(request, 'core/admin/courses/list.html', context)

@login_required
@admin_required
def course_create(request):
    """Thêm lớp học mới"""
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            try:
                # Kiểm tra trùng lặp
                subject = form.cleaned_data['subject']
                class_assigned = form.cleaned_data['class_assigned']
                semester = form.cleaned_data['semester']

                if Course.objects.filter(
                        subject=subject,
                        class_assigned=class_assigned,
                        semester=semester
                ).exists():
                    messages.error(request,
                                   f'Lớp học "{subject.name}" cho lớp "{class_assigned.name}" trong học kỳ "{semester}" đã tồn tại!')
                    return render(request, 'core/admin/courses/form.html', {
                        'form': form,
                        'title': 'Thêm lớp học mới',
                        'button_text': 'Thêm lớp học',
                    })

                course = form.save()
                messages.success(request,
                                 f'Thêm lớp học "{course.subject.name} - {course.class_assigned.name}" thành công!')
                return redirect('core:course_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = CourseForm()

    context = {
        'form': form,
        'title': 'Thêm lớp học mới',
        'button_text': 'Thêm lớp học',
    }
    return render(request, 'core/admin/courses/form.html', context)

@login_required
@admin_required
def course_update(request, pk):
    """Sửa thông tin lớp học"""
    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            try:
                form.save()
                messages.success(request,
                                 f'Cập nhật lớp học "{course.subject.name} - {course.class_assigned.name}" thành công!')
                return redirect('core:course_list')

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    else:
        form = CourseForm(instance=course)

    context = {
        'form': form,
        'title': f'Sửa lớp học: {course.subject.name}',
        'button_text': 'Cập nhật',
        'course': course,
    }
    return render(request, 'core/admin/courses/form.html', context)

@login_required
@admin_required
def course_delete(request, pk):
    """Xóa lớp học"""
    course = get_object_or_404(Course, pk=pk)

    # Kiểm tra ràng buộc
    if course.grades.exists():
        messages.error(request,
                       f'Không thể xóa lớp học "{course.subject.name} - {course.class_assigned.name}" vì đã có {course.grades.count()} bản ghi điểm!')
        return redirect('core:course_list')

    course_name = f"{course.subject.name} - {course.class_assigned.name} ({course.semester})"
    course.delete()

    messages.success(request, f'Đã xóa lớp học "{course_name}"!')
    return redirect('core:course_list')

@login_required
@admin_required
def course_detail(request, pk):
    """Chi tiết lớp học và danh sách sinh viên"""
    course = get_object_or_404(
        Course.objects.select_related('subject', 'teacher__user', 'class_assigned'),
        pk=pk
    )

    # Lấy danh sách sinh viên trong lớp
    students = Student.objects.filter(
        class_assigned=course.class_assigned
    ).select_related('user')

    # Lấy điểm của các sinh viên
    grades = Grade.objects.filter(course=course).select_related('student__user')
    grades_dict = {grade.student_id: grade for grade in grades}

    context = {
        'course': course,
        'students': students,
        'grades_dict': grades_dict,
        'total_students': students.count(),
        'graded_students': grades.count(),
    }
    return render(request, 'core/admin/courses/detail.html', context)




# ==================== CHỨC NĂNG GIẢNG VIÊN ====================

def teacher_required(function):
    """Decorator yêu cầu user phải là teacher"""

    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == 'teacher':
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'Bạn không có quyền truy cập chức năng này!')
            return redirect('core:dashboard')

    return wrap


@login_required
@teacher_required
def teacher_courses(request):
    """Danh sách lớp học của giảng viên"""
    try:
        teacher = request.user.teacher_profile
        # courses = teacher.courses.select_related(
        #     'subject',
        #     'class_assigned'
        # ).all().order_by('-semester', 'subject__name')

        # Lọc các course có semester khớp với current_semester của lớp
        courses = teacher.courses.filter(
            semester=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
        ).select_related('subject', 'class_assigned').order_by('subject__name')

        context = {
            'teacher': teacher,
            'courses': courses,
        }
        return render(request, 'core/teacher/courses/list.html', context)
    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')

@login_required
@teacher_required
def teacher_course_detail(request, pk):
    """Chi tiết lớp học của giảng viên"""
    try:
        teacher = request.user.teacher_profile
        # course = get_object_or_404(
        #     Course.objects.select_related('subject', 'class_assigned'),
        #     pk=pk,
        #     teacher=teacher
        # )

        # KIỂM TRA CÓ PHẢI KÌ HIỆN TẠI KHÔNG
        course = get_object_or_404(
            Course.objects.select_related('subject', 'class_assigned').annotate(
                current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
            ),
            pk=pk,
            teacher=teacher,
            semester=F('current_sem')  # CHỈ LẤY KÌ HIỆN TẠI
        )

        # Lấy danh sách sinh viên trong lớp
        students = Student.objects.filter(
            class_assigned=course.class_assigned
        ).select_related('user').order_by('student_id')

        # Lấy điểm
        grades = Grade.objects.filter(course=course).select_related('student__user')
        grades_dict = {grade.student_id: grade for grade in grades}

        context = {
            'course': course,
            'students': students,
            'grades_dict': grades_dict,
        }
        return render(request, 'core/teacher/courses/detail.html', context)
    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')


@login_required
@teacher_required
def teacher_schedule(request):
    """Thời khóa biểu giảng dạy"""
    try:
        teacher = request.user.teacher_profile

        from django.db.models import F
        courses = teacher.courses.filter(
            # Lọc các course có semester khớp với current_semester của lớp
            semester=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
        ).select_related(
            'subject', 'class_assigned'
        ).order_by('schedule')

        weekday = datetime.now().weekday()
        current_day_map = {
            0: 'Thứ 2',
            1: 'Thứ 3',
            2: 'Thứ 4',
            3: 'Thứ 5',
            4: 'Thứ 6',
            5: 'Thứ 7',
            6: 'Chủ nhật'
        }
        current_day = current_day_map.get(weekday, '')

        # Nhóm theo thứ trong tuần
        days = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
        schedule_by_day = []

        for day in days:
            day_courses = [course for course in courses if day in course.schedule]

            if day_courses:
                day_courses_sorted = sorted(day_courses, key=lambda c: parse_time(c.schedule))
            else:
                day_courses_sorted = []

            schedule_by_day.append({
                'day': day,
                'courses': day_courses_sorted,  # ← ĐÃ SORT
                'has_courses': len(day_courses_sorted) > 0
            })

        def sort_key_for_table(course):
            """
            Tạo key để sort: (thứ, giờ)
            VD: Thứ 2, 7:30 -> (0, 730)
                Thứ 2, 15:00 -> (0, 1500)
                Thứ 3, 7:30 -> (1, 730)
            """
            # Tìm thứ trong schedule
            day_priority = 999  # Mặc định (nếu không tìm thấy thứ)
            for idx, day in enumerate(days):
                if day in course.schedule:
                    day_priority = idx
                    break

            # Lấy giờ
            time_priority = parse_time(course.schedule)

            return (day_priority, time_priority)

        courses_sorted = sorted(courses, key=sort_key_for_table)

        # Thống kê
        total_courses = courses.count()
        total_hours = total_courses * 2  # Giả sử mỗi lớp 2 tiết

        context = {
            'teacher': teacher,
            'courses': courses_sorted,  # ← Dùng courses đã sort
            'schedule_by_day': schedule_by_day,
            'total_courses': total_courses,
            'total_hours': total_hours,
            'current_day': current_day,
        }
        return render(request, 'core/teacher/schedule.html', context)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')


@login_required
@teacher_required
def teacher_grading(request):
    """Danh sách lớp để nhập điểm"""
    try:
        teacher = request.user.teacher_profile
        # courses = teacher.courses.select_related('subject', 'class_assigned').all()

        # CHỈ LẤY KÌ HIỆN TẠI
        courses = teacher.courses.filter(
            semester=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
        ).select_related('subject', 'class_assigned').order_by('subject__name')
        context = {
            'courses': courses,
        }
        return render(request, 'core/teacher/grading/list.html', context)
    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')

@login_required
@teacher_required
def teacher_grading_form(request, course_id):
    """Form nhập điểm cho lớp học"""
    try:
        teacher = request.user.teacher_profile
        # course = get_object_or_404(
        #     Course.objects.select_related('subject', 'class_assigned'),
        #     pk=course_id,
        #     teacher=teacher
        # )

        # KIỂM TRA KÌ HIỆN TẠI
        course = get_object_or_404(
            Course.objects.select_related('subject', 'class_assigned').annotate(
                current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
            ),
            pk=course_id,
            teacher=teacher,
            semester=F('current_sem')
        )

        # Lấy danh sách sinh viên
        students = Student.objects.filter(
            class_assigned=course.class_assigned
        ).select_related('user').order_by('student_id')

        # Lấy điểm đã có
        grades = Grade.objects.filter(course=course)
        grades_dict = {grade.student_id: grade for grade in grades}

        if request.method == 'POST':
            try:
                updated_count = 0
                created_count = 0

                for student in students:
                    midterm_str = request.POST.get(f'midterm_{student.id}', '').strip()
                    final_str = request.POST.get(f'final_{student.id}', '').strip()

                    # Chuyển đổi sang float, bỏ qua nếu rỗng
                    midterm = float(midterm_str) if midterm_str else None
                    final = float(final_str) if final_str else None

                    # Validate điểm (0-10)
                    if midterm is not None and (midterm < 0 or midterm > 10):
                        messages.error(request, f'Điểm GK của {student.user.get_full_name()} phải từ 0-10!')
                        continue

                    if final is not None and (final < 0 or final > 10):
                        messages.error(request, f'Điểm CK của {student.user.get_full_name()} phải từ 0-10!')
                        continue

                    if midterm is None and final is None:
                        # Xoá bản ghi nếu không còn điểm nào
                        Grade.objects.filter(student=student, course=course).delete()
                        continue

                    # Chỉ lưu nếu có ít nhất 1 điểm
                    if midterm is not None or final is not None:
                        grade, created = Grade.objects.get_or_create(
                            student=student,
                            course=course,
                            defaults={
                                'midterm': midterm,
                                'final': final,
                            }
                        )

                        if not created:
                            # Update
                            grade.midterm = midterm
                            grade.final = final
                            grade.save()
                            updated_count += 1
                        else:
                            created_count += 1

                messages.success(request,
                                 f'Đã lưu điểm thành công! (Thêm mới: {created_count}, Cập nhật: {updated_count})')
                return redirect('core:teacher_grading_form', course_id=course.pk)

            except ValueError as e:
                messages.error(request, 'Điểm phải là số!')
            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')

        context = {
            'course': course,
            'students': students,
            'grades_dict': grades_dict,
        }
        return render(request, 'core/teacher/grading/form.html', context)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')


@login_required
@teacher_required
def teacher_attendance(request):
    """Danh sách lớp - Thêm trạng thái 'Đã kết thúc'"""
    try:
        teacher = request.user.teacher_profile

        # CHỈ LẤY KỲ HIỆN TẠI
        courses = teacher.courses.filter(
            semester=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
        ).select_related('subject', 'class_assigned').order_by('subject__name')

        # Gắn thêm thông tin trạng thái
        courses_with_status = []
        for course in courses:
            is_finalized = Attendance.objects.filter(
                course=course,
                note__startswith='[VI PHẠM]'
            ).exists()

            courses_with_status.append({
                'course': course,
                'is_finalized': is_finalized
            })

        context = {
            'courses_with_status': courses_with_status,
        }
        return render(request, 'core/teacher/attendance/list.html', context)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')

@login_required
@teacher_required
def teacher_attendance_form(request, course_id):
    """Form điểm danh cho lớp học"""
    try:
        teacher = request.user.teacher_profile
        # course = get_object_or_404(
        #     Course.objects.select_related('subject', 'class_assigned'),
        #     pk=course_id,
        #     teacher=teacher
        # )

        # KIỂM TRA KÌ HIỆN TẠI
        course = get_object_or_404(
            Course.objects.select_related('subject', 'class_assigned').annotate(
                current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
            ),
            pk=course_id,
            teacher=teacher,
            semester=F('current_sem')
        )

        if course.attendance_locked:
            messages.warning(
                request,
                'Điểm danh môn này đã kết thúc. Không thể chỉnh sửa!'
            )
            return redirect('core:teacher_attendance_summary', course_id=course_id)

        # Lấy danh sách sinh viên
        students = Student.objects.filter(
            class_assigned=course.class_assigned
        ).select_related('user').order_by('student_id')

        # Lấy ngày điểm danh (mặc định hôm nay)
        attendance_date = request.GET.get('date', date.today().strftime('%Y-%m-%d'))

        # Lấy điểm danh đã có (nếu có)
        attendances = Attendance.objects.filter(
            course=course,
            date=attendance_date
        )
        attendance_dict = {att.student_id: att for att in attendances}

        if request.method == 'POST':
            try:
                attendance_date = request.POST.get('attendance_date')

                # Xóa điểm danh cũ (nếu có)
                Attendance.objects.filter(
                    course=course,
                    date=attendance_date
                ).delete()

                # Lưu điểm danh mới
                for student in students:
                    status = request.POST.get(f'status_{student.id}', 'present')
                    note = request.POST.get(f'note_{student.id}', '')

                    Attendance.objects.create(
                        course=course,
                        student=student,
                        date=attendance_date,
                        status=status,
                        note=note
                    )

                messages.success(request, f'Đã lưu điểm danh ngày {attendance_date} thành công!')
                return redirect('core:teacher_attendance_form', course_id=course.pk)

            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')

        context = {
            'course': course,
            'students': students,
            'attendance_date': attendance_date,
            'attendance_dict': attendance_dict,
        }
        return render(request, 'core/teacher/attendance/form.html', context)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')

def is_attendance_finalized(course):
    return Attendance.objects.filter(
        course=course,
        note__startswith='[VI PHẠM]'
    ).exists()

# @login_required
# @teacher_required
# def teacher_attendance_summary(request, course_id):
#     """
#     Trang tổng quan điểm danh
#     """
#     try:
#         teacher = request.user.teacher_profile
#
#         # Kiểm tra kỳ hiện tại
#         course = get_object_or_404(
#             Course.objects.select_related('subject', 'class_assigned').annotate(
#                 current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
#             ),
#             pk=course_id,
#             teacher=teacher,
#             semester=F('current_sem')
#         )
#
#         # 1. Lấy danh sách các ngày đã điểm danh (sắp xếp theo thứ tự)
#         attendance_dates = list(
#             Attendance.objects.filter(
#                 course=course,
#                 note__startswith='[VI PHẠM]'  # Loại trừ bản ghi đặc biệt
#             ).exclude(
#                 note__startswith='[VI PHẠM]'
#             ).values_list('date', flat=True).distinct().order_by('date')
#         )
#
#         # Nếu không có ngày nào, lấy tất cả
#         if not attendance_dates:
#             attendance_dates = list(
#                 Attendance.objects.filter(
#                     course=course
#                 ).values_list('date', flat=True).distinct().order_by('date')
#             )
#
#         # 2. Lấy danh sách sinh viên
#         students = Student.objects.filter(
#             class_assigned=course.class_assigned
#         ).select_related('user').order_by('student_id')
#
#         # 3. Tạo ma trận điểm danh
#         attendance_matrix = []
#
#         for student in students:
#             student_row = {
#                 'student': student,
#                 'attendance_by_date': {},
#                 'total_absent': 0,  # Chỉ đếm vắng KHÔNG phép
#                 'total_sessions': len(attendance_dates),
#                 'absent_rate': 0
#             }
#
#             for date in attendance_dates:
#                 try:
#                     att = Attendance.objects.get(
#                         course=course,
#                         student=student,
#                         date=date
#                     )
#                     student_row['attendance_by_date'][date] = att.status
#
#                     # Chỉ đếm vắng KHÔNG phép
#                     if att.status == 'absent':
#                         student_row['total_absent'] += 1
#
#                 except Attendance.DoesNotExist:
#                     student_row['attendance_by_date'][date] = None
#
#             # Tính tỷ lệ vắng (chỉ vắng không phép)
#             if len(attendance_dates) > 0:
#                 student_row['absent_rate'] = (
#                         student_row['total_absent'] / len(attendance_dates) * 100
#                 )
#
#             attendance_matrix.append(student_row)
#
#         # 4. Kiểm tra đã kết thúc chưa
#         is_finalized = Attendance.objects.filter(
#             course=course,
#             note__startswith='[VI PHẠM]'
#         ).exists()
#
#         context = {
#             'course': course,
#             'attendance_dates': attendance_dates,
#             'attendance_matrix': attendance_matrix,
#             'is_finalized': is_finalized,
#             'total_sessions': len(attendance_dates),
#         }
#
#         return render(request, 'core/teacher/attendance/summary.html', context)
#
#     except Teacher.DoesNotExist:
#         messages.error(request, 'Không tìm thấy thông tin giảng viên!')
#         return redirect('core:dashboard')
#
# @login_required
# @teacher_required
# def teacher_attendance_finalize(request, course_id):
#     """
#     Xử lý kết thúc điểm danh:
#     1. Tính số buổi vắng từng sinh viên (chỉ vắng KHÔNG phép)
#     2. Vi phạm > 20% → Set điểm CK = 0
#     3. Tạo bản ghi Attendance đặc biệt với note [VI PHẠM]
#     """
#     if request.method != 'POST':
#         return redirect('core:teacher_attendance_summary', course_id=course_id)
#
#     try:
#         teacher = request.user.teacher_profile
#
#         # Kiểm tra kỳ hiện tại
#         course = get_object_or_404(
#             Course.objects.select_related('subject', 'class_assigned').annotate(
#                 current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
#             ),
#             pk=course_id,
#             teacher=teacher,
#             semester=F('current_sem')
#         )
#
#         # Kiểm tra đã kết thúc chưa
#         if Attendance.objects.filter(course=course, note__startswith='[VI PHẠM]').exists():
#             messages.warning(request, 'Điểm danh đã được kết thúc trước đó!')
#             return redirect('core:teacher_attendance_summary', course_id=course_id)
#
#         # 1. Lấy tất cả buổi điểm danh (loại trừ bản ghi đặc biệt)
#         attendance_dates = Attendance.objects.filter(
#             course=course
#         ).exclude(
#             note__startswith='[VI PHẠM]'
#         ).values('date').distinct().count()
#
#         if attendance_dates == 0:
#             messages.error(request, 'Chưa có buổi điểm danh nào!')
#             return redirect('core:teacher_attendance_summary', course_id=course_id)
#
#         # 2. Lấy danh sách sinh viên
#         students = Student.objects.filter(class_assigned=course.class_assigned)
#
#         from datetime import date as dt_date
#         violations = []
#         # finalized_date = date.today()
#         finalized_date = dt_date(9999, 12, 31)
#
#
#         for student in students:
#             # Đếm số buổi vắng KHÔNG phép (không tính vắng có phép)
#             absent_count = Attendance.objects.filter(
#                 course=course,
#                 student=student,
#                 status='absent'  # Chỉ đếm absent, không đếm excused
#             ).exclude(
#                 note__startswith='[VI PHẠM]'
#             ).count()
#
#             # Tính tỷ lệ
#             absent_rate = (absent_count / attendance_dates * 100) if attendance_dates > 0 else 0
#
#             # Vi phạm?
#             if absent_rate > 20:
#                 violations.append({
#                     'student': student,
#                     'absent_count': absent_count,
#                     'total_sessions': attendance_dates,
#                     'absent_rate': absent_rate
#                 })
#
#                 # Xử lý điểm
#                 grade, created = Grade.objects.get_or_create(
#                     student=student,
#                     course=course
#                 )
#
#                 grade.final = 0
#                 grade.save()  # Điểm TB sẽ tự tính trong save()
#
#                 # Tạo bản ghi Attendance đặc biệt để đánh dấu vi phạm
#                 Attendance.objects.create(
#                     course=course,
#                     student=student,
#                     date=finalized_date,
#                     status='absent',
#                     note=f'[VI PHẠM] Không đủ điều kiện dự thi (vắng {absent_count}/{attendance_dates} buổi = {absent_rate:.1f}%)'
#                 )
#
#         # 3. Thông báo
#         if violations:
#             messages.warning(
#                 request,
#                 f'Đã kết thúc điểm danh và xử lý {len(violations)} sinh viên vi phạm (vắng > 20%)'
#             )
#         else:
#             messages.success(request, 'Đã kết thúc điểm danh thành công!')
#
#         return redirect('core:teacher_attendance_summary', course_id=course_id)
#
#     except Teacher.DoesNotExist:
#         messages.error(request, 'Không tìm thấy thông tin giảng viên!')
#         return redirect('core:dashboard')
#     except Exception as e:
#         messages.error(request, f'Có lỗi xảy ra: {str(e)}')
#         return redirect('core:teacher_attendance_summary', course_id=course_id)

@login_required
@teacher_required
def teacher_attendance_summary(request, course_id):
    """
    Tổng quan điểm danh của lớp học
    Hiển thị bảng điểm danh tổng hợp + nút kết thúc
    """
    try:
        teacher = request.user.teacher_profile

        # Lấy course + check quyền + check kỳ hiện tại
        course = get_object_or_404(
            Course.objects.select_related('subject', 'class_assigned').annotate(
                current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
            ),
            pk=course_id,
            teacher=teacher,
            semester=F('current_sem')
        )

        # Lấy danh sách sinh viên
        students = Student.objects.filter(
            class_assigned=course.class_assigned
        ).select_related('user').order_by('student_id')

        # Lấy tất cả điểm danh của môn này
        attendances = Attendance.objects.filter(
            course=course
        ).select_related('student').order_by('date')

        # Lấy danh sách các ngày đã điểm danh (duy nhất)
        attendance_dates = list(
            attendances.values_list('date', flat=True).distinct().order_by('date')
        )

        total_sessions = len(attendance_dates)

        # Tạo ma trận điểm danh
        attendance_matrix = []

        for student in students:
            # Lấy điểm danh của sinh viên này
            student_attendances = attendances.filter(student=student)

            # Tạo dict: {date: status}
            attendance_by_date = {
                att.date: att.status
                for att in student_attendances
            }

            # Đếm số buổi vắng không phép
            absent_count = student_attendances.filter(status='absent').count()

            # Tính tỷ lệ vắng
            absent_rate = (absent_count / total_sessions * 100) if total_sessions > 0 else 0

            attendance_matrix.append({
                'student': student,
                'attendance_by_date': attendance_by_date,
                'total_absent': absent_count,
                'total_sessions': total_sessions,
                'absent_rate': absent_rate,
            })

        context = {
            'course': course,
            'attendance_dates': attendance_dates,
            'attendance_matrix': attendance_matrix,
            'total_sessions': total_sessions,
        }

        return render(request, 'core/teacher/attendance/summary.html', context)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')


@login_required
@teacher_required
def teacher_attendance_finalize(request, course_id):
    """
    Kết thúc điểm danh môn học
    - Xử lý sinh viên vi phạm (vắng > 20%)
    - Khóa điểm danh (không cho sửa nữa)
    """
    if request.method != 'POST':
        return redirect('core:teacher_attendance_summary', course_id=course_id)

    try:
        teacher = request.user.teacher_profile

        # Lấy course
        course = get_object_or_404(
            Course.objects.select_related('subject', 'class_assigned').annotate(
                current_sem=Concat(Value('Kỳ '), F('class_assigned__current_semester'), output_field=CharField())
            ),
            pk=course_id,
            teacher=teacher,
            semester=F('current_sem')
        )

        # Kiểm tra đã kết thúc chưa
        if course.attendance_locked:
            messages.warning(request, 'Điểm danh đã được kết thúc trước đó!')
            return redirect('core:teacher_attendance_summary', course_id=course_id)

        # Lấy danh sách sinh viên
        students = Student.objects.filter(
            class_assigned=course.class_assigned
        )

        # Lấy điểm danh
        attendances = Attendance.objects.filter(course=course)

        # Đếm số buổi đã điểm danh
        total_sessions = attendances.values('date').distinct().count()

        if total_sessions == 0:
            messages.error(request, 'Chưa có buổi điểm danh nào! Không thể kết thúc.')
            return redirect('core:teacher_attendance_summary', course_id=course_id)

        # Xử lý từng sinh viên
        violations = []

        for student in students:
            # Đếm số buổi vắng không phép
            absent_count = attendances.filter(
                student=student,
                status='absent'
            ).count()

            # Tính tỷ lệ vắng
            absent_rate = (absent_count / total_sessions * 100) if total_sessions > 0 else 0

            # Nếu vắng > 20%
            if absent_rate > 20:
                # Tạo hoặc cập nhật Grade
                grade, created = Grade.objects.get_or_create(
                    student=student,
                    course=course
                )

                # Đặt điểm cuối kỳ = 0
                grade.final = 0

                # Đánh dấu vi phạm
                grade.attendance_violation = True

                # Lưu ghi chú chi tiết
                grade.attendance_note = (
                    f'Vắng {absent_count}/{total_sessions} buổi ({absent_rate:.1f}%). '
                    f'Không đủ điều kiện dự thi theo quy định (vắng > 20%).'
                )

                grade.save()

                violations.append({
                    'student': student,
                    'absent_count': absent_count,
                    'absent_rate': absent_rate
                })

        # Đánh dấu đã kết thúc điểm danh
        course.attendance_locked = True
        course.save()

        # Thông báo
        if violations:
            messages.warning(
                request,
                f'Đã xử lý {len(violations)} sinh viên vi phạm điểm danh (vắng > 20%). '
                f'Điểm cuối kỳ của các sinh viên này đã được đặt = 0.'
            )

        messages.success(
            request,
            f'Đã kết thúc điểm danh môn "{course.subject.name}". '
            f'Không thể sửa điểm danh nữa.'
        )

        return redirect('core:teacher_attendance_summary', course_id=course_id)

    except Teacher.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin giảng viên!')
        return redirect('core:dashboard')





# ==================== CHỨC NĂNG SINH VIÊN ====================

def student_required(function):
    """Decorator yêu cầu user phải là student"""

    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == 'student':
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'Bạn không có quyền truy cập chức năng này!')
            return redirect('core:dashboard')

    return wrap


@login_required
@student_required
def student_schedule(request):
    """Thời khóa biểu của sinh viên"""
    try:
        student = request.user.student_profile

        if not student.class_assigned:
            messages.warning(request, 'Bạn chưa được phân lớp!')
            return redirect('core:dashboard')

        # LẤY CHỈ CÁC COURSE CỦA HỌC KỲ HIỆN TẠI
        current_semester = student.class_assigned.current_semester
        semester_name = f'Kỳ {current_semester}'

        # Lấy tất cả lớp học của lớp sinh viên TRONG KỲ HIỆN TẠI
        courses = Course.objects.filter(
            class_assigned=student.class_assigned,
            semester=semester_name
        ).select_related('subject', 'teacher__user').order_by('schedule')

        # Danh sách các thứ
        days = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']

        # Nhóm theo thứ trong tuần
        schedule_by_day = {}
        for day in days:
            day_courses = [course for course in courses if day in course.schedule]

            # Sắp xếp theo giờ học
            if day_courses:
                day_courses_sorted = sorted(day_courses, key=lambda c: parse_time(c.schedule))
                schedule_by_day[day] = day_courses_sorted

        # Lấy thứ hiện tại
        weekday = datetime.now().weekday()
        current_day_map = {
            0: 'Thứ 2',
            1: 'Thứ 3',
            2: 'Thứ 4',
            3: 'Thứ 5',
            4: 'Thứ 6',
            5: 'Thứ 7',
            6: 'Chủ nhật'
        }
        current_day = current_day_map.get(weekday, '')

        has_incomplete_course = any(
            not course.teacher or not course.room
            for course in courses
        )

        context = {
            'student': student,
            'schedule_by_day': schedule_by_day,
            'days': days,
            'current_semester': current_semester,
            'semester_name': semester_name,
            'total_courses': courses.count(),
            'current_day': current_day,
            'has_incomplete_course': has_incomplete_course,
        }
        return render(request, 'core/student/schedule.html', context)

    except Student.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin sinh viên!')
        return redirect('core:dashboard')

def parse_time(schedule):
    """Helper function để parse giờ từ schedule string"""
    if not schedule:
        return 9999

    pattern = r'(\d{1,2}):(\d{2})'
    match = re.search(pattern, schedule)

    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        return hour * 100 + minute

    return 9999


@login_required
@student_required
def student_grades(request):
    """Xem điểm chi tiết"""
    try:
        student = request.user.student_profile

        if not student.class_assigned:
            messages.warning(request, 'Bạn chưa được phân lớp!')
            return redirect('core:dashboard')

        # LẤY TẤT CẢ CÁC COURSE MÀ SINH VIÊN NÊN HỌC
        # (Tất cả các môn của lớp, từ Kỳ 1 đến Kỳ hiện tại)
        current_semester = student.class_assigned.current_semester

        # Lấy tất cả course của lớp từ Kỳ 1 đến Kỳ hiện tại
        all_courses = Course.objects.filter(
            class_assigned=student.class_assigned
        ).select_related('subject', 'teacher__user').order_by('-semester', 'subject__name')

        # Lấy điểm đã có
        grades_dict = {}
        grades = Grade.objects.filter(student=student).select_related('course')
        for grade in grades:
            grades_dict[grade.course_id] = grade

        # Lấy thông tin vi phạm điểm danh từ Attendance
        violation_notes = {}
        violation_attendances = Attendance.objects.filter(
            student=student,
            note__startswith='[VI PHẠM]'
        ).select_related('course')

        for att in violation_attendances:
            # Parse note để lấy thông tin
            # Note format: "[VI PHẠM] Không đủ điều kiện dự thi (vắng 5/12 buổi = 41.7%)"
            violation_notes[att.course_id] = att.note.replace('[VI PHẠM] ', '')

        # Tạo danh sách kết hợp course + grade + violation
        course_grade_list = []
        for course in all_courses:
            grade = grades_dict.get(course.id, None)
            violation_note = violation_notes.get(course.id, None)

            course_grade_list.append({
                'course': course,
                'grade': grade,
                'has_grade': grade is not None,
                'violation_note': violation_note,
                'has_violation': violation_note is not None
            })

        # Tính thống kê (CHỈ TÍNH TRÊN CÁC MÔN CÓ ĐIỂM)
        grades_with_total = [g for g in grades if g.total is not None]

        if grades_with_total:
            # Tính GPA theo thang 10
            total_credits = sum([g.course.subject.credits for g in grades_with_total])
            weighted_sum = sum([g.total * g.course.subject.credits for g in grades_with_total])
            gpa_10 = weighted_sum / total_credits if total_credits > 0 else 0

            # Tính GPA theo thang 4.0
            weighted_sum_4 = sum([g.get_gpa_4() * g.course.subject.credits for g in grades_with_total])
            gpa_4 = weighted_sum_4 / total_credits if total_credits > 0 else 0

            # Đếm số môn theo xếp loại
            excellent = len([g for g in grades_with_total if g.total >= 8.0])
            good = len([g for g in grades_with_total if 6.5 <= g.total < 8.0])
            average = len([g for g in grades_with_total if 5.0 <= g.total < 6.5])
            below_average = len([g for g in grades_with_total if 4.0 <= g.total < 5.0])
            weak = len([g for g in grades_with_total if g.total < 4.0])
        else:
            gpa_10 = 0
            gpa_4 = 0
            total_credits = 0
            excellent = good = average =below_average = weak = 0

        # Đếm số môn chưa có điểm
        total_courses = all_courses.count()
        graded_courses = len(grades_dict)
        not_graded_courses = total_courses - graded_courses

        context = {
            'student': student,
            'course_grade_list': course_grade_list,  # Danh sách kết hợp
            'gpa_10': round(gpa_10, 2),
            'gpa_4': round(gpa_4, 2),
            'total_credits': total_credits,
            'excellent': excellent,
            'good': good,
            'average': average,
            'below_average': below_average,
            'weak': weak,
            'current_semester': f'Kỳ {current_semester}',
            'total_courses': total_courses,
            'graded_courses': graded_courses,
            'not_graded_courses': not_graded_courses,
        }
        return render(request, 'core/student/grades.html', context)

    except Student.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin sinh viên!')
        return redirect('core:dashboard')

@login_required
@student_required
def student_attendance(request):
    """Xem lịch sử điểm danh"""
    try:
        student = request.user.student_profile

        # Lấy lịch sử điểm danh
        attendances = Attendance.objects.filter(
            student=student
        ).select_related('course__subject').order_by('-date')

        # Thống kê
        total = attendances.count()
        present = attendances.filter(status='present').count()
        excused = attendances.filter(status='excused').count()
        absent = attendances.filter(status='absent').count()

        attendance_rate = (present / total * 100) if total > 0 else 0

        context = {
            'student': student,
            'attendances': attendances,
            'total': total,
            'present': present,
            'excused': excused,
            'absent': absent,
            'attendance_rate': round(attendance_rate, 1),
        }
        return render(request, 'core/student/attendance.html', context)

    except Student.DoesNotExist:
        messages.error(request, 'Không tìm thấy thông tin sinh viên!')
        return redirect('core:dashboard')


















