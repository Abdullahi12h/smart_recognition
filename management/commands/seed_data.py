from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import RoleChoices
from students.models import Faculty, Department, StudentClass, Student
from cameras.models import Camera
import uuid


class Command(BaseCommand):
    help = "Seed the database with initial data"

    def handle(self, *args, **options):
        self._create_users()
        self._create_faculties()
        self._create_cameras()
        self.stdout.write(self.style.SUCCESS("Database seeded successfully"))

    def _create_users(self):
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@school.com",
                password="admin123",
                role=RoleChoices.ADMIN,
            )
            self.stdout.write("Created admin user")
        if not User.objects.filter(username="security").exists():
            User.objects.create_user(
                username="security",
                email="security@school.com",
                password="security123",
                role=RoleChoices.SECURITY_OFFICER,
            )
            self.stdout.write("Created security officer")
        if not User.objects.filter(username="teacher").exists():
            User.objects.create_user(
                username="teacher",
                email="teacher@school.com",
                password="teacher123",
                role=RoleChoices.TEACHER,
            )
            self.stdout.write("Created teacher user")

    def _create_faculties(self):
        if Faculty.objects.exists():
            return
        eng = Faculty.objects.create(name="Faculty of Engineering", code="ENG")
        sci = Faculty.objects.create(name="Faculty of Science", code="SCI")
        art = Faculty.objects.create(name="Faculty of Arts", code="ART")

        cs_dept = Department.objects.create(name="Computer Science", code="CS", faculty=eng)
        ee_dept = Department.objects.create(name="Electrical Engineering", code="EE", faculty=eng)
        me_dept = Department.objects.create(name="Mechanical Engineering", code="ME", faculty=eng)
        phy_dept = Department.objects.create(name="Physics", code="PHY", faculty=sci)
        mat_dept = Department.objects.create(name="Mathematics", code="MATH", faculty=sci)

        StudentClass.objects.create(name="CS Year 1", code="CS-Y1", department=cs_dept, year=1)
        StudentClass.objects.create(name="CS Year 2", code="CS-Y2", department=cs_dept, year=2)
        StudentClass.objects.create(name="CS Year 3", code="CS-Y3", department=cs_dept, year=3)
        StudentClass.objects.create(name="CS Year 4", code="CS-Y4", department=cs_dept, year=4)
        StudentClass.objects.create(name="EE Year 1", code="EE-Y1", department=ee_dept, year=1)
        StudentClass.objects.create(name="EE Year 2", code="EE-Y2", department=ee_dept, year=2)

        self.stdout.write(f"Created faculties, departments, and classes")

    def _create_cameras(self):
        if Camera.objects.exists():
            return
        Camera.objects.create(
            name="Main Entrance Camera",
            camera_id="CAM-001",
            camera_type="webcam",
            location="Main Entrance",
            status="inactive",
        )
        Camera.objects.create(
            name="Classroom A Camera",
            camera_id="CAM-002",
            camera_type="webcam",
            location="Classroom A",
            status="inactive",
        )
        Camera.objects.create(
            name="Corridor Camera",
            camera_id="CAM-003",
            camera_type="webcam",
            location="Main Corridor",
            status="inactive",
        )
        self.stdout.write("Created cameras")
