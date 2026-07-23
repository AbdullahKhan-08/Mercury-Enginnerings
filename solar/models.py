from django.db import models
from .choices import (
    ProjectStatusChoices,
    ProjectTypeChoices,
    SalespersonStatusChoices,
    PaymentStatusChoices,
)



class Salesperson(models.Model):
    name = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    contact_number = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=SalespersonStatusChoices.choices,
        default=SalespersonStatusChoices.ACTIVE,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["name", "status"], name="idx_sales_name_status"),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return self.name or f"Salesperson #{self.pk}"


class Client(models.Model):
    name = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    location = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    contact_number = models.CharField(max_length=20, null=True, blank=True)

    salesperson = models.ForeignKey(
        Salesperson,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["salesperson", "created_at"], name="idx_client_sp_created"),
            models.Index(fields=["name", "location"], name="idx_client_name_loc"),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return self.name or f"Client #{self.pk}"


class Project(models.Model):
    client = models.ForeignKey(
        Client,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
    )

    status = models.CharField(
        max_length=20,
        choices=ProjectStatusChoices.choices,
        default=ProjectStatusChoices.PENDING,
        db_index=True,
    )
    project_type = models.CharField(
        max_length=20,
        choices=ProjectTypeChoices.choices,
        null=True,
        blank=True,
        db_index=True,
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatusChoices.choices,
        default=PaymentStatusChoices.UNPAID,
        db_index=True,
    )

    total_project_cost = models.PositiveBigIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["client", "status"], name="idx_project_client_status"),
            models.Index(fields=["status", "created_at"], name="idx_project_status_created"),
            models.Index(fields=["payment_status"], name="idx_project_payment_status"),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"Project #{self.pk}"


class ProjectCost(models.Model):
    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cost",
    )

    panels = models.PositiveBigIntegerField(null=True, blank=True)
    structure = models.PositiveBigIntegerField(null=True, blank=True)
    electrical = models.PositiveBigIntegerField(null=True, blank=True)
    labor = models.PositiveBigIntegerField(null=True, blank=True)
    transportation = models.PositiveBigIntegerField(null=True, blank=True)
    net_metering = models.PositiveBigIntegerField(null=True, blank=True)
    battery = models.PositiveBigIntegerField(null=True, blank=True)
    inverter = models.PositiveBigIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["project"], name="idx_cost_project"),
        ]

    @property
    def total_cost(self):
        fields = [
            self.panels, self.structure, self.electrical, self.labor,
            self.transportation, self.net_metering, self.battery, self.inverter,
        ]
        return sum(f or 0 for f in fields)

    @property
    def profit(self):
        if not self.project or self.project.total_project_cost is None:
            return None
        return self.project.total_project_cost - self.total_cost

    def __str__(self):
        return f"Cost for Project #{self.project_id}"


# RESERVED — Invoice feature is pending, not implemented yet.
# class Invoice(models.Model):
#     project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name="invoices")
#     invoice_number = models.CharField(max_length=50, unique=True, null=True, blank=True)
#     pdf_file = models.FileField(upload_to="invoices/", null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)