from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator

class Unit(models.Model):
   
    measurement_unit = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Measurement Unit"
    )
    abbreviation = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Abbreviation"
    )
    notation = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Notation",
        help_text="Mathematical notation allowed, e.g., m³"
    )

    # Dimensions
    has_length = models.BooleanField(default=False)
    has_breadth = models.BooleanField(default=False)
    has_depth = models.BooleanField(default=False)
    has_numbers = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Unit"
        verbose_name_plural = "Units"
        ordering = ['measurement_unit']

    def __str__(self):
        return f"{self.measurement_unit} ({self.abbreviation})"


class Vendor(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class WorkOrder(models.Model):
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    # Primary key with alphanumeric + special characters
    workorder_no = models.CharField(
        max_length=50,
        primary_key=True,
        verbose_name="Work Order Number",
        help_text="Alphanumeric and special characters allowed, e.g., WO/2026-01_01"
    )

    workorder_name = models.CharField(max_length=255, verbose_name="Work Order Name")

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.PROTECT,
        verbose_name="Vendor",
        related_name="workorders"
    )

    workorder_date = models.DateField(verbose_name="Work Order Date")
    approval_no = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Approval Number",
        help_text="Alphanumeric and special characters allowed"
    )
    approval_date = models.DateField(blank=True, null=True, verbose_name="Approval Date")

    total_cost = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        default=0.00
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='created'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Work Order"
        verbose_name_plural = "Work Orders"
        ordering = ['-workorder_date']

    def __str__(self):
        return f"{self.workorder_no} - {self.workorder_name}"



class WorkOrderItem(models.Model):

    workorder = models.ForeignKey(
        'WorkOrder',
        on_delete=models.CASCADE,
        related_name='items'
    )

    item_no = models.CharField(
        max_length=50,
        verbose_name="Item Number",
        help_text="Unique per work order (e.g., 1, 1.1, A-01)"
    )

    description = models.TextField(
        max_length=10000,
        verbose_name="Item Description"
    )

    is_parent = models.BooleanField(default=False)
    is_child = models.BooleanField(default=False)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        help_text="Parent item (only if this is a child item)"
    )

    unit = models.ForeignKey(
        'Unit',
        on_delete=models.PROTECT,
        verbose_name="Unit"
    )

    quantity = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        validators=[MinValueValidator(Decimal('0.000'))],
        default=0
    )

    rate = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        default=0
    )

    is_new_item = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Work Order Item"
        verbose_name_plural = "Work Order Items"

        # 🔐 Enforce unique item_no per work order
        constraints = [
            models.UniqueConstraint(
                fields=['workorder', 'item_no'],
                name='unique_item_no_per_workorder'
            )
        ]

        ordering = ['workorder', 'item_no']

    def __str__(self):
        return f"{self.workorder.workorder_no} | Item {self.item_no}"