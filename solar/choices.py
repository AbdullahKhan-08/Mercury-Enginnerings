from django.db import models


class ProjectStatusChoices(models.TextChoices):
    PENDING = "pending", "Pending"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class ProjectTypeChoices(models.TextChoices):
    ON_GRID = "on_grid", "On-Grid"
    OFF_GRID = "off_grid", "Off-Grid"
    HYBRID = "hybrid", "Hybrid"


class SalespersonStatusChoices(models.TextChoices):
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"


class PaymentStatusChoices(models.TextChoices):
    UNPAID = "unpaid", "Unpaid"
    PARTIAL = "partial", "Partially Paid"
    PAID = "paid", "Fully Paid"