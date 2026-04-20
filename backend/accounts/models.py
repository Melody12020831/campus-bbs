from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    student_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100, blank=True, default="")
    enrollment_year = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.student_id} ({self.department})" if self.department else self.student_id
