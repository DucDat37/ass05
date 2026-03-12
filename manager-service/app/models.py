from django.db import models

class Manager(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=120, blank=True, default="")

    def __str__(self) -> str:
        return f"{self.name} ({self.email})"
