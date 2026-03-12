from django.db import models


class Publisher(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    class Category(models.TextChoices):
        FICTION = "FICTION", "Fiction"
        NON_FICTION = "NON_FICTION", "Non-fiction"
        CHILDREN = "CHILDREN", "Children"
        EDUCATION = "EDUCATION", "Education"
        BUSINESS = "BUSINESS", "Business"
        TECHNOLOGY = "TECHNOLOGY", "Technology"
        OTHER = "OTHER", "Other"

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    publisher = models.ForeignKey(
        Publisher, null=True, blank=True, on_delete=models.SET_NULL, related_name="books"
    )
    category = models.CharField(max_length=32, choices=Category.choices, default=Category.OTHER)

    def __str__(self) -> str:
        return f"{self.title} - {self.author}"

