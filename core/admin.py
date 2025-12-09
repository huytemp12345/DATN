from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Department, Program, ProgramSubject, Class, Subject,
    Teacher, Student, Course, Grade, Attendance
)


# 1. Cấu hình User Admin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Quản lý User trong admin"""
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'is_staff']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Thông tin bổ sung', {
            'fields': ('role', 'phone')
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Thông tin bổ sung', {
            'fields': ('role', 'phone', 'email', 'first_name', 'last_name')
        }),
    )


# 2. Cấu hình Department Admin
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """Quản lý Khoa trong admin"""
    list_display = ['code', 'name', 'get_program_count', 'get_class_count', 'get_teacher_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'code', 'description')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_program_count(self, obj):
        """Đếm số chương trình đào tạo"""
        return obj.programs.count()
    get_program_count.short_description = 'Số chương trình'

    def get_class_count(self, obj):
        """Đếm số lớp trong khoa"""
        return obj.classes.count()
    get_class_count.short_description = 'Số lớp'

    def get_teacher_count(self, obj):
        """Đếm số giảng viên trong khoa"""
        return obj.teachers.count()
    get_teacher_count.short_description = 'Số giảng viên'


# 3. Cấu hình ProgramSubject Inline
class ProgramSubjectInline(admin.TabularInline):
    """Inline để hiển thị môn học trong chương trình"""
    model = ProgramSubject
    extra = 1
    fields = ['subject', 'semester']
    autocomplete_fields = ['subject']


# 4. Cấu hình Program Admin
@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    """Quản lý Chương trình đào tạo trong admin"""
    list_display = ['code', 'name', 'department', 'get_subject_count', 'get_total_credits', 'created_at']
    list_filter = ['department', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['department', 'name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ProgramSubjectInline]

    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'code', 'department', 'description')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_subject_count(self, obj):
        """Đếm số môn học trong chương trình"""
        return obj.program_subjects.count()
    get_subject_count.short_description = 'Số môn học'

    def get_total_credits(self, obj):
        """Tính tổng số tín chỉ"""
        return obj.get_total_credits()
    get_total_credits.short_description = 'Tổng tín chỉ'


# 5. Cấu hình ProgramSubject Admin
@admin.register(ProgramSubject)
class ProgramSubjectAdmin(admin.ModelAdmin):
    """Quản lý Môn học trong chương trình"""
    list_display = ['program', 'subject', 'semester', 'get_credits']
    list_filter = ['program', 'semester']
    search_fields = ['program__name', 'subject__name', 'subject__code']
    ordering = ['program', 'semester', 'subject__name']

    fieldsets = (
        ('Thông tin', {
            'fields': ('program', 'subject', 'semester')
        }),
    )

    def get_credits(self, obj):
        """Hiển thị số tín chỉ"""
        return obj.subject.credits
    get_credits.short_description = 'Số tín chỉ'


# 6. Cấu hình Class Admin
@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    """Quản lý Lớp trong admin"""
    list_display = ['name', 'department', 'program', 'year', 'current_semester', 'student_count', 'created_at']
    list_filter = ['department', 'program', 'year', 'current_semester', 'created_at']
    search_fields = ['name']
    ordering = ['-year', 'name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'department', 'program', 'year', 'student_count', 'current_semester')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "program":
            # Chỉ hiển thị chương trình của khoa đã chọn
            kwargs["queryset"] = Program.objects.select_related('department').order_by('department__name', 'name')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# 7. Cấu hình Subject Admin
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    """Quản lý Môn học trong admin"""
    list_display = ['code', 'name', 'credits', 'department', 'get_course_count', 'created_at']
    list_filter = ['department', 'credits', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'code', 'credits', 'department', 'description')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_course_count(self, obj):
        """Đếm số lớp học của môn này"""
        return obj.courses.count()
    get_course_count.short_description = 'Số lớp học'


# 8. Cấu hình Teacher Admin
@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    """Quản lý Giảng viên trong admin"""
    list_display = ['get_full_name', 'get_email', 'get_phone', 'department', 'get_course_count', 'created_at']
    list_filter = ['department', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'user__email']
    ordering = ['user__first_name', 'user__last_name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin tài khoản', {
            'fields': ('user',)
        }),
        ('Thông tin giảng viên', {
            'fields': ('department', 'bio')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Họ tên'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'

    def get_phone(self, obj):
        return obj.user.phone or 'N/A'
    get_phone.short_description = 'Điện thoại'

    def get_course_count(self, obj):
        return obj.courses.count()
    get_course_count.short_description = 'Số lớp dạy'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            kwargs["queryset"] = User.objects.filter(role='teacher')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# 9. Cấu hình Student Admin
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Quản lý Sinh viên trong admin"""
    list_display = ['student_id', 'get_full_name', 'get_email', 'class_assigned', 'get_grade_count', 'created_at']
    list_filter = ['class_assigned', 'created_at']
    search_fields = ['student_id', 'user__username', 'user__first_name', 'user__last_name', 'user__email']
    ordering = ['student_id']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin tài khoản', {
            'fields': ('user',)
        }),
        ('Thông tin sinh viên', {
            'fields': ('student_id', 'class_assigned', 'date_of_birth', 'address')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Họ tên'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'

    def get_grade_count(self, obj):
        return obj.grades.count()
    get_grade_count.short_description = 'Số môn'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            kwargs["queryset"] = User.objects.filter(role='student')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# 10. Cấu hình Course Admin
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Quản lý Lớp học trong admin"""
    list_display = ['get_course_name', 'teacher', 'class_assigned', 'semester', 'schedule', 'room', 'get_student_count', 'attendance_locked']
    list_filter = ['semester', 'subject__department', 'teacher', 'class_assigned', 'attendance_locked']
    search_fields = ['subject__name', 'subject__code', 'teacher__user__first_name', 'teacher__user__last_name']
    ordering = ['-semester', 'subject__name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Thông tin lớp học', {
            'fields': ('subject', 'teacher', 'class_assigned', 'semester')
        }),
        ('Thông tin lịch học', {
            'fields': ('schedule', 'room')
        }),
        ('Trạng thái điểm danh', {
            'fields': ('attendance_locked',)
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_course_name(self, obj):
        return f"{obj.subject.name} - {obj.class_assigned.name}"
    get_course_name.short_description = 'Lớp học'

    def get_student_count(self, obj):
        return obj.grades.count()
    get_student_count.short_description = 'Số sinh viên'


# 11. Cấu hình Grade Admin với Inline
class GradeInline(admin.TabularInline):
    """Inline để hiển thị điểm trong Course"""
    model = Grade
    extra = 0
    fields = ['student', 'midterm', 'final', 'total']
    readonly_fields = ['total']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    """Quản lý Điểm số trong admin"""
    list_display = ['get_student_id', 'get_student_name', 'get_course', 'midterm', 'final', 'total', 'get_grade_letter',
                    'get_classification', 'attendance_violation']
    list_filter = ['course__semester', 'course__subject', 'created_at', 'attendance_violation']
    search_fields = ['student__student_id', 'student__user__first_name', 'student__user__last_name',
                     'course__subject__name']
    ordering = ['-created_at']
    readonly_fields = ['total', 'created_at', 'updated_at']

    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('student', 'course')
        }),
        ('Điểm số', {
            'fields': ('midterm', 'final', 'total')
        }),
        ('Thông tin điểm danh', {
            'fields': ('attendance_violation', 'attendance_note'),
            'classes': ('collapse',)
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_student_id(self, obj):
        return obj.student.student_id
    get_student_id.short_description = 'Mã SV'

    def get_student_name(self, obj):
        return obj.student.user.get_full_name()
    get_student_name.short_description = 'Tên sinh viên'

    def get_course(self, obj):
        return f"{obj.course.subject.name} ({obj.course.semester})"
    get_course.short_description = 'Môn học'

    def get_grade_letter(self, obj):
        return obj.get_grade_letter()
    get_grade_letter.short_description = 'Điểm chữ'

    def get_classification(self, obj):
        return obj.get_classification()
    get_classification.short_description = 'Xếp loại'


# 12. Cấu hình Attendance Admin
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Quản lý Điểm danh trong admin"""
    list_display = ['get_student_id', 'get_student_name', 'get_course', 'date', 'status', 'note']
    list_filter = ['status', 'date', 'course']
    search_fields = ['student__student_id', 'student__user__first_name', 'student__user__last_name']
    ordering = ['-date']
    readonly_fields = ['created_at']
    date_hierarchy = 'date'

    fieldsets = (
        ('Thông tin điểm danh', {
            'fields': ('course', 'student', 'date', 'status', 'note')
        }),
        ('Thông tin hệ thống', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def get_student_id(self, obj):
        return obj.student.student_id
    get_student_id.short_description = 'Mã SV'

    def get_student_name(self, obj):
        return obj.student.user.get_full_name()
    get_student_name.short_description = 'Tên sinh viên'

    def get_course(self, obj):
        return f"{obj.course.subject.name} - {obj.course.class_assigned.name}"
    get_course.short_description = 'Lớp học'


# Tùy chỉnh tiêu đề Admin site
admin.site.site_header = "Hệ thống Quản lý Trường học"
admin.site.site_title = "School Management"
admin.site.index_title = "Quản trị hệ thống"