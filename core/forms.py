from django import forms
from .models import Department, Program, ProgramSubject, Class, Subject, Teacher, Student, Course, Grade, User


# Form Khoa
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'code', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên khoa'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: CNTT'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Mô tả về khoa...'
            }),
        }
        labels = {
            'name': 'Tên khoa',
            'code': 'Mã khoa',
            'description': 'Mô tả',
        }

    def clean_code(self):
        """Validate mã khoa phải viết hoa"""
        code = self.cleaned_data.get('code')
        if code:
            code = code.upper()
        return code


# Form Chương trình đào tạo (THÊM MỚI)
class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ['name', 'code', 'department', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: Chương trình Công nghệ thông tin 2023'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: CTDT-CNTT-2023'
            }),
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Mô tả chương trình...'
            }),
        }
        labels = {
            'name': 'Tên chương trình',
            'code': 'Mã chương trình',
            'department': 'Khoa',
            'description': 'Mô tả',
        }

    def clean_code(self):
        """Validate mã chương trình phải viết hoa"""
        code = self.cleaned_data.get('code')
        if code:
            code = code.upper()
        return code


# Form Môn học trong chương trình (THÊM MỚI)
class ProgramSubjectForm(forms.ModelForm):
    class Meta:
        model = ProgramSubject
        fields = ['subject', 'semester']
        widgets = {
            'subject': forms.Select(attrs={
                'class': 'form-select'
            }),
            'semester': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
        labels = {
            'subject': 'Môn học',
            'semester': 'Học kỳ',
        }


# Form Lớp
class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = ['name', 'department', 'program', 'year', 'student_count', 'current_semester']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: CNTT-K65A'
            }),
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
            'program': forms.Select(attrs={
                'class': 'form-select'
            }),
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '2023'
            }),
            'student_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0'
            }),
            'current_semester': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '8',
                'value': '1'
            }),
        }
        labels = {
            'name': 'Tên lớp',
            'department': 'Khoa',
            'program': 'Chương trình đào tạo',
            'year': 'Năm học',
            'student_count': 'Sức chứa',
            'current_semester': 'Học kỳ hiện tại',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Bắt buộc phải chọn chương trình đào tạo
        self.fields['program'].required = True

        # Nếu đang edit (đã có ID), không cho sửa program
        if self.instance.pk:
            self.fields['program'].disabled = True
            self.fields['program'].help_text = 'Không thể thay đổi chương trình đào tạo sau khi đã tạo lớp'


# Form Môn học
class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'credits', 'department', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên môn học'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: LTW001'
            }),
            'credits': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 6,
                'placeholder': '3'
            }),
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Mô tả môn học...'
            }),
        }
        labels = {
            'name': 'Tên môn học',
            'code': 'Mã môn',
            'credits': 'Số tín chỉ',
            'department': 'Khoa',
            'description': 'Mô tả',
        }

    def clean_code(self):
        """Validate mã môn phải viết hoa"""
        code = self.cleaned_data.get('code')
        if code:
            code = code.upper()
        return code


# Form Giảng viên
class TeacherForm(forms.ModelForm):
    # Thêm các trường từ User
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tên đăng nhập'
        }),
        label='Tên đăng nhập'
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Để trống nếu không đổi mật khẩu'
        }),
        label='Mật khẩu'
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tên'
        }),
        label='Tên'
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Họ'
        }),
        label='Họ'
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        }),
        label='Email'
    )
    phone = forms.CharField(
        required=False,
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0123456789'
        }),
        label='Số điện thoại'
    )
    gender = forms.ChoiceField(
        choices=User.GENDER_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        label='Giới tính'
    )

    class Meta:
        model = Teacher
        fields = ['department', 'bio']
        widgets = {
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Tiểu sử giảng viên...'
            }),
        }
        labels = {
            'department': 'Khoa',
            'bio': 'Tiểu sử',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Nếu đang edit, load thông tin user
        if self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['phone'].initial = self.instance.user.phone
            self.fields['gender'].initial = self.instance.user.gender
            self.fields['password'].required = False


# Form Sinh viên
class StudentForm(forms.ModelForm):
    # Thêm các trường từ User
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tên đăng nhập'
        }),
        label='Tên đăng nhập'
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Để trống nếu không đổi mật khẩu'
        }),
        label='Mật khẩu'
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tên'
        }),
        label='Tên'
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Họ'
        }),
        label='Họ'
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        }),
        label='Email'
    )
    phone = forms.CharField(
        required=False,
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0123456789'
        }),
        label='Số điện thoại'
    )
    gender = forms.ChoiceField(
        choices=User.GENDER_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        label='Giới tính'
    )


    class Meta:
        model = Student
        fields = ['student_id', 'class_assigned', 'date_of_birth', 'address']
        widgets = {
            'student_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: SV001'
            }),
            'class_assigned': forms.Select(attrs={
                'class': 'form-select'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Địa chỉ...'
            }),
        }
        labels = {
            'student_id': 'Mã sinh viên',
            'class_assigned': 'Lớp',
            'date_of_birth': 'Ngày sinh',
            'address': 'Địa chỉ',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Nếu đang edit, load thông tin user
        if self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['phone'].initial = self.instance.user.phone
            self.fields['gender'].initial = self.instance.user.gender
            self.fields['password'].required = False


# Form Lớp học (Course)
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['subject', 'teacher', 'class_assigned', 'semester', 'schedule', 'room']
        widgets = {
            'subject': forms.Select(attrs={
                'class': 'form-select'
            }),
            'teacher': forms.Select(attrs={
                'class': 'form-select'
            }),
            'class_assigned': forms.Select(attrs={
                'class': 'form-select'
            }),
            'semester': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: Kỳ 1'
            }),
            'schedule': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: Thứ 2, 7:00-9:00'
            }),
            'room': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'VD: 301'
            }),
        }
        labels = {
            'subject': 'Môn học',
            'teacher': 'Giảng viên',
            'class_assigned': 'Lớp',
            'semester': 'Học kỳ',
            'schedule': 'Lịch học',
            'room': 'Phòng học',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    #
    #     # Bắt buộc phải chọn chương trình đào tạo
    #     self.fields['program'].required = True
    #
    #     # Nếu đang edit (đã có ID), không cho sửa program
        if self.instance.pk:
            self.fields['subject'].disabled = True
            self.fields['class_assigned'].disabled = True
            self.fields['semester'].disabled = True

# Form Điểm
class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['student', 'course', 'midterm', 'final']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-select'
            }),
            'course': forms.Select(attrs={
                'class': 'form-select'
            }),
            'midterm': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0',
                'max': '10',
                'placeholder': '0.0'
            }),
            'final': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0',
                'max': '10',
                'placeholder': '0.0'
            }),
        }
        labels = {
            'student': 'Sinh viên',
            'course': 'Lớp học',
            'midterm': 'Điểm giữa kỳ',
            'final': 'Điểm cuối kỳ',
        }


class ImportStudentsForm(forms.Form):
    """Form upload file import sinh viên"""
    file = forms.FileField(
        label='Chọn file Excel hoặc CSV',
        help_text='Hỗ trợ: .xlsx, .xls, .csv',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.xlsx,.xls,.csv'
        })
    )

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Kiểm tra định dạng file
            file_name = file.name.lower()
            if not (file_name.endswith('.xlsx') or file_name.endswith('.xls') or file_name.endswith('.csv')):
                raise forms.ValidationError('File phải có định dạng .xlsx, .xls hoặc .csv')

            # Kiểm tra kích thước file (tối đa 5MB)
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError('File không được vượt quá 5MB')

        return file