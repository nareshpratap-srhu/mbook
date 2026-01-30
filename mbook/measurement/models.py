from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class MeasurementSession(models.Model):
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('drafted', 'Drafted'),
        ('freeze', 'Freeze'),
        ('approved', 'Approved'),
    ]

    workorder = models.ForeignKey(
        "workorder.WorkOrder",
        on_delete=models.CASCADE,
        related_name='measurement_sessions'
    )

    measurement_session = models.CharField(
        max_length=100,
        verbose_name="Measurement Session"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='created'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Measurement Session"
        verbose_name_plural = "Measurement Sessions"
        constraints = [
            models.UniqueConstraint(
                fields=['workorder', 'measurement_session'],
                name='unique_measurement_session_per_workorder'
            )
        ]
        ordering = ['workorder', 'measurement_session']

    def __str__(self):
        return f"{self.workorder.workorder_no} | {self.measurement_session}"


class MeasurementParticular(models.Model):

    workorder_item = models.ForeignKey(
        "workorder.WorkOrderItem",
        on_delete=models.CASCADE,
        related_name='measurement_particulars',
        verbose_name="Work Order Item"
    )

    measurement_session = models.ForeignKey(
        'MeasurementSession',
        on_delete=models.CASCADE,
        related_name='measurement_particulars',
        verbose_name="Measurement Session"
    )

    measurement_unit = models.ForeignKey(
        'workorder.Unit',
        on_delete=models.PROTECT,
        verbose_name="Measurement Unit"
    )

    mp_description = models.TextField(
        max_length=5000,
        verbose_name="Measurement Particular Description"
    )

    unit_volume = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.000'))],
        verbose_name="Unit Volume"
    )

    quantity = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.000'))],
        verbose_name="Quantity"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Measurement Particular"
        verbose_name_plural = "Measurement Particulars"
        ordering = ['measurement_session', 'workorder_item']

    def __str__(self):
        return (
            f"{self.measurement_session.measurement_session} | "
            f"Item {self.workorder_item.item_no}"
        )


class MeasurementBook(models.Model):

    measurement_particular = models.ForeignKey(
        'MeasurementParticular',
        on_delete=models.CASCADE,
        related_name='measurement_books',
        verbose_name="Measurement Particular"
    )

    mb_description = models.TextField(
        max_length=5000,
        verbose_name="Measurement Book Description"
    )

    nos = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        validators=[MinValueValidator(Decimal('0.000'))],
        verbose_name="nos"
    )

    length = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name="Length"
    )

    breadth = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name="Breadth"
    )

    depth = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name="Depth"
    )

    number = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True,
        verbose_name="number"
    )

    quantity_or_area = models.DecimalField(
        max_digits=18,
        decimal_places=3,
        validators=[MinValueValidator(Decimal('0.000'))],
        verbose_name="Quantity / Area"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Measurement Book"
        verbose_name_plural = "Measurement Books"
        ordering = ['measurement_particular']

    def __str__(self):
        return f"MB | MP {self.measurement_particular.id}"
