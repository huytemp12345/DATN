from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


# 1. Custom User Model
class User(AbstractUser):
    """
    Model User mở rộng từ AbstractUser
    Thêm trường role và phone
    """
    ROLE_CHOICES = (
        ('admin', 'Quản trị viên'),
        ('teacher', 'Giảng viên'),
        ('student', 'Sinh viên'),
    )

    GENDER_CHOICES = (
        ('male', 'Nam'),
        ('female', 'Nữ'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name='Vai trò'
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name='Số điện thoại'
    )
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        verbose_name='Giới tính'
    )

    class Meta:
        verbose_name = 'Người dùng'
        verbose_name_plural = 'Người dùng'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"


# 2. Khoa
class Department(models.Model):
    """Model Khoa"""
    name = models.CharField(max_length=200, verbose_name='Tên khoa')
    code = models.CharField(max_length=20, unique=True, verbose_name='Mã khoa')
    description = models.TextField(blank=True, verbose_name='Mô tả')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Khoa'
        verbose_name_plural = 'Các khoa'
        ordering = ['name']

    def __str__(self):
        return self.name


# 3. Chương trình đào tạo
class Program(models.Model):
    """Model Chương trình đào tạo"""
    name = models.CharField(max_length=200, verbose_name='Tên chương trình')
    code = models.CharField(max_length=20, unique=True, verbose_name='Mã chương trình')
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='programs',
        verbose_name='Khoa'
    )
    description = models.TextField(blank=True, verbose_name='Mô tả')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Chương trình đào tạo'
        verbose_name_plural = 'Chương trình đào tạo'
        ordering = ['department', 'name']

    def __str__(self):
        return f"{self.name} ({self.department.code})"

    def get_total_credits(self):
        """Tính tổng số tín chỉ trong chương trình"""
        return sum([ps.subject.credits for ps in self.program_subjects.all()])


# 4. Lớp
class Class(models.Model):
    """Model Lớp học"""
    name = models.CharField(max_length=100, verbose_name='Tên lớp')
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='classes',
        verbose_name='Khoa'
    )
    program = models.ForeignKey(
        Program,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classes',
        verbose_name='Chương trình đào tạo'
    )
    year = models.IntegerField(verbose_name='Năm học')
    student_count = models.IntegerField(default=0, verbose_name='Sức chứa')
    current_semester = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(9)],
        verbose_name='Học kỳ hiện tại'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Lớp'
        verbose_name_plural = 'Các lớp'
        ordering = ['-year', 'name']

    def __str__(self):
        return f"{self.name} ({self.year}) - Kỳ {self.current_semester}"

    def can_advance_semester(self):
        """Kiểm tra có thể chuyển kỳ không (tối đa kỳ 8)"""
        return self.current_semester < 8

    def can_complete(self):
        """Kiểm tra có thể đánh dấu hoàn thành không (phải ở kỳ 8)"""
        return self.current_semester == 8

    def is_completed(self):
        """Kiểm tra lớp đã hoàn thành chương trình chưa"""
        return self.current_semester == 9

# 5. Môn học
class Subject(models.Model):
    """Model Môn học"""
    name = models.CharField(max_length=200, verbose_name='Tên môn học')
    code = models.CharField(max_length=20, unique=True, verbose_name='Mã môn')
    credits = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)],
        verbose_name='Số tín chỉ'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='subjects',
        verbose_name='Khoa'
    )
    description = models.TextField(blank=True, verbose_name='Mô tả')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Môn học'
        verbose_name_plural = 'Các môn học'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


# 6. Môn học trong chương trình
class ProgramSubject(models.Model):
    """Model Môn học trong chương trình đào tạo"""
    SEMESTER_CHOICES = [(i, f'Kỳ {i}') for i in range(1, 9)]

    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name='program_subjects',
        verbose_name='Chương trình'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='program_subjects',
        verbose_name='Môn học'
    )
    semester = models.IntegerField(
        choices=SEMESTER_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(8)],
        verbose_name='Học kỳ'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')

    class Meta:
        verbose_name = 'Môn học trong chương trình'
        verbose_name_plural = 'Môn học trong chương trình'
        ordering = ['program', 'semester', 'subject__name']
        unique_together = ['program', 'subject', 'semester']

    def __str__(self):
        return f"{self.program.name} - {self.subject.name} (Kỳ {self.semester})"


# 7. Giảng viên
class Teacher(models.Model):
    """Model Giảng viên"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        verbose_name='Tài khoản'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        related_name='teachers',
        verbose_name='Khoa'
    )
    bio = models.TextField(blank=True, verbose_name='Tiểu sử')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Giảng viên'
        verbose_name_plural = 'Giảng viên'
        ordering = ['user__first_name', 'user__last_name']

    def __str__(self):
        # return self.user.get_full_name()
        return f"{self.user.last_name} {self.user.first_name}".strip()

    @property
    def name(self):
        # return self.user.get_full_name()
        return f"{self.user.last_name} {self.user.first_name}".strip()

    @property
    def email(self):
        return self.user.email

    @property
    def phone(self):
        return self.user.phone


# 8. Sinh viên
class Student(models.Model):
    """Model Sinh viên"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile',
        verbose_name='Tài khoản'
    )
    student_id = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Mã sinh viên'
    )
    class_assigned = models.ForeignKey(
        Class,
        on_delete=models.SET_NULL,
        null=True,
        related_name='students',
        verbose_name='Lớp'
    )
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Ngày sinh')
    address = models.TextField(blank=True, verbose_name='Địa chỉ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Sinh viên'
        verbose_name_plural = 'Sinh viên'
        ordering = ['student_id']

    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"

    @property
    def name(self):
        # return self.user.get_full_name()
        return f"{self.user.last_name} {self.user.first_name}".strip()

    @property
    def email(self):
        return self.user.email

    @property
    def phone(self):
        return self.user.phone


# 9. Lớp học (Course)
class Course(models.Model):
    """Model Lớp học - Môn học được giảng dạy cho một lớp"""
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name='Môn học'
    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='courses',
        verbose_name='Giảng viên'
    )
    class_assigned = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name='Lớp'
    )
    semester = models.CharField(max_length=20, verbose_name='Học kỳ')
    schedule = models.CharField(max_length=200, blank=True, verbose_name='Lịch học')
    room = models.CharField(max_length=50, blank=True, verbose_name='Phòng học')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')
    attendance_locked = models.BooleanField(
        default=False,
        verbose_name='Đã khóa điểm danh',
        help_text='Đánh dấu đã kết thúc điểm danh, không thể sửa'
    )

    class Meta:
        verbose_name = 'Lớp học'
        verbose_name_plural = 'Lớp học'
        ordering = ['-semester', 'subject__name']
        unique_together = ['subject', 'class_assigned', 'semester']

    def __str__(self):
        return f"{self.subject.name} - {self.class_assigned.name} ({self.semester})"


# 10. Điểm số
class Grade(models.Model):
    """Model Điểm số"""
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='grades',
        verbose_name='Sinh viên'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='grades',
        verbose_name='Lớp học'
    )
    midterm = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        verbose_name='Điểm giữa kỳ'
    )
    final = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        verbose_name='Điểm cuối kỳ'
    )
    total = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        verbose_name='Điểm tổng kết'
    )
    attendance_violation = models.BooleanField(
        default=False,
        verbose_name='Vi phạm điểm danh',
        help_text='Đánh dấu sinh viên vắng quá 20% không được dự thi'
    )
    attendance_note = models.TextField(
        blank=True,
        verbose_name='Ghi chú điểm danh',
        help_text='Chi tiết về vi phạm điểm danh'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Ngày cập nhật')

    class Meta:
        verbose_name = 'Điểm số'
        verbose_name_plural = 'Điểm số'
        ordering = ['-created_at']
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.student_id} - {self.course.subject.name}: {self.total}"

    def save(self, *args, **kwargs):
        """Tự động tính điểm tổng kết khi lưu"""
        if self.final is not None:
            if self.midterm is None:
                self.total = self.final
            else:
                self.total = round(self.midterm * 0.4 + self.final * 0.6, 1)
        else:
            self.total = None
        super().save(*args, **kwargs)

    def get_grade_letter(self):
        """Trả về điểm chữ"""
        if self.total is None:
            return 'N/A'
        if self.total >= 8.5:
            return 'A'
        elif self.total >= 8.0:
            return 'B+'
        elif self.total >= 7.0:
            return 'B'
        elif self.total >= 6.5:
            return 'C+'
        elif self.total >= 5.5:
            return 'C'
        elif self.total >= 5.0:
            return 'D+'
        elif self.total >= 4.0:
            return 'D'
        else:
            return 'F'

    def get_classification(self):
        """Trả về xếp loại"""
        if self.total is None:
            return 'Chưa có'
        if self.total >= 8.5:
            return 'Giỏi'
        elif self.total >= 7.0:
            return 'Khá'
        elif self.total >= 5.5:
            return 'Trung bình'
        elif self.total >= 4.0:
            return 'TB yếu'
        else:
            return 'Yếu'

    def get_gpa_4(self):
        """Chuyển đổi điểm sang thang 4.0"""
        if self.total is None:
            return None
        if self.total >= 8.5:
            return 4.0
        elif self.total >= 8.0:
            return 3.5
        elif self.total >= 7.0:
            return 3.0
        elif self.total >= 6.5:
            return 2.5
        elif self.total >= 5.5:
            return 2.0
        elif self.total >= 5.0:
            return 1.5
        elif self.total >= 4.0:
            return 1.0
        else:
            return 0.0



# 11. Điểm danh
class Attendance(models.Model):
    """Model Điểm danh"""
    STATUS_CHOICES = (
        ('present', 'Có mặt'),
        ('absent', 'Vắng không phép'),
        ('excused', 'Vắng có phép'),
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name='Lớp học'
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name='Sinh viên'
    )
    date = models.DateField(verbose_name='Ngày')
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='present',
        verbose_name='Trạng thái'
    )
    note = models.TextField(blank=True, verbose_name='Ghi chú')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')

    class Meta:
        verbose_name = 'Điểm danh'
        verbose_name_plural = 'Điểm danh'
        ordering = ['-date']
        unique_together = ['course', 'student', 'date']

    def __str__(self):
        return f"{self.student.student_id} - {self.date} - {self.get_status_display()}"