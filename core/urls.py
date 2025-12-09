from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Authentication
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Departments
    path('departments/', views.department_list, name='department_list'),
    path('departments/create/', views.department_create, name='department_create'),
    path('departments/<int:pk>/update/', views.department_update, name='department_update'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # Programs (THÊM MỚI)
    path('programs/', views.program_list, name='program_list'),
    path('programs/create/', views.program_create, name='program_create'),
    path('programs/<int:pk>/', views.program_detail, name='program_detail'),
    path('programs/<int:pk>/update/', views.program_update, name='program_update'),
    path('programs/<int:pk>/delete/', views.program_delete, name='program_delete'),
    path('programs/<int:pk>/add-subject/', views.program_add_subject, name='program_add_subject'),
    path('programs/<int:pk>/remove-subject/<int:subject_id>/', views.program_remove_subject, name='program_remove_subject'),

    # Classes
    path('classes/', views.class_list, name='class_list'),
    path('classes/create/', views.class_create, name='class_create'),
    path('classes/<int:pk>/', views.class_detail, name='class_detail'),
    path('classes/<int:pk>/update/', views.class_update, name='class_update'),
    path('classes/<int:pk>/delete/', views.class_delete, name='class_delete'),
    path('classes/<int:pk>/advance-semester/', views.class_advance_semester, name='class_advance_semester'),
    path('classes/advance-all-semesters/', views.advance_all_semesters, name='advance_all_semesters'),
    path('classes/<int:pk>/complete/', views.class_complete, name='class_complete'),

    # Subjects
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/create/', views.subject_create, name='subject_create'),
    path('subjects/<int:pk>/update/', views.subject_update, name='subject_update'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    # Teachers
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/create/', views.teacher_create, name='teacher_create'),
    path('teachers/<int:pk>/update/', views.teacher_update, name='teacher_update'),
    path('teachers/<int:pk>/delete/', views.teacher_delete, name='teacher_delete'),

    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/create/', views.student_create, name='student_create'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/<int:pk>/update/', views.student_update, name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),

    # Courses
    path('courses/', views.course_list, name='course_list'),
    path('courses/create/', views.course_create, name='course_create'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('courses/<int:pk>/update/', views.course_update, name='course_update'),
    path('courses/<int:pk>/delete/', views.course_delete, name='course_delete'),

    # Teacher functions
    path('teacher/courses/', views.teacher_courses, name='teacher_courses'),
    path('teacher/courses/<int:pk>/', views.teacher_course_detail, name='teacher_course_detail'),
    path('teacher/schedule/', views.teacher_schedule, name='teacher_schedule'),
    path('teacher/attendance/', views.teacher_attendance, name='teacher_attendance'),
    path('teacher/attendance/<int:course_id>/', views.teacher_attendance_form, name='teacher_attendance_form'),
    path('teacher/attendance/summary/<int:course_id>/', views.teacher_attendance_summary, name='teacher_attendance_summary'),
    path('teacher/grading/', views.teacher_grading, name='teacher_grading'),
    path('teacher/grading/<int:course_id>/', views.teacher_grading_form, name='teacher_grading_form'),
    path('teacher/attendance/<int:course_id>/finalize/', views.teacher_attendance_finalize, name='teacher_attendance_finalize'),

    # Student functions
    path('student/schedule/', views.student_schedule, name='student_schedule'),
    path('student/grades/', views.student_grades, name='student_grades'),
    path('student/attendance/', views.student_attendance, name='student_attendance'),

    # Import sinh viên
    path('students/import/', views.student_import, name='student_import'),
    path('students/import/preview/', views.student_import_preview, name='student_import_preview'),
    path('students/import/confirm/', views.student_import_confirm, name='student_import_confirm'),
]