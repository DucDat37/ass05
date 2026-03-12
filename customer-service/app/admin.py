from django.contrib import admin

from .models import Address, Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "job")


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_id", "city", "country", "is_default")
