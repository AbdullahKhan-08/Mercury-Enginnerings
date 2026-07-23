from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Salesperson, Client, Project, ProjectCost


class ProjectCostInline(admin.StackedInline):
    model = ProjectCost
    extra = 0


@admin.register(Salesperson)
class SalespersonAdmin(admin.ModelAdmin):
    list_display = ("name", "contact_number", "email", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "contact_number", "email")


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "salesperson", "contact_number", "created_at")
    list_filter = ("salesperson",)
    search_fields = ("name", "location", "contact_number")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("client", "status", "payment_status", "project_type", "total_project_cost", "created_at")
    list_filter = ("status", "payment_status", "project_type")
    inlines = [ProjectCostInline]