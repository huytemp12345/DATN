from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Department, Class, Student, Teacher, Course, Grade, Attendance
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        # 10. Tạo admin user
        self.stdout.write('Tạo admin...')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                password='admin123',
                email='admin@edu.vn',
                gender='male',
                first_name='Admin',
                last_name='System',
                role='admin'
            )
        print("Tao xong admin/admin123")