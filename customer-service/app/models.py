from django.db import models


class Customer(models.Model):
    class Job(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        EMPLOYEE = "EMPLOYEE", "Employee"
        FREELANCER = "FREELANCER", "Freelancer"
        BUSINESS_OWNER = "BUSINESS_OWNER", "Business Owner"
        OTHER = "OTHER", "Other"

    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    job = models.CharField(max_length=32, choices=Job.choices, default=Job.OTHER)

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"


class Address(models.Model):
    customer = models.ForeignKey(Customer, related_name="addresses", on_delete=models.CASCADE)
    line1 = models.CharField(max_length=255)
    line2 = models.CharField(max_length=255, blank=True, default="")
    city = models.CharField(max_length=120)
    state = models.CharField(max_length=120, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    country = models.CharField(max_length=120, default="VN")
    is_default = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.line1}, {self.city}"