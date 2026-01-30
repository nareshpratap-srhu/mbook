from django import forms
from workorder.models import WorkOrder, Vendor
from decimal import Decimal
from django.utils import timezone


class WorkOrderForm(forms.Form):
    workorder_no = forms.CharField(required=True)
    workorder_date = forms.DateField(required=True)
    approval_no = forms.CharField(required=True)
    approval_date = forms.DateField(required=True)
    workorder_name = forms.CharField(required=True)
    vendor_name = forms.CharField(required=True)
    total_cost = forms.DecimalField(required=True, min_value=Decimal("0.01"))

    def clean_vendor_name(self):
        name = self.cleaned_data["vendor_name"]
        if not Vendor.objects.filter(name=name).exists():
            raise forms.ValidationError("Vendor does not exist")
        return name

    def clean(self):
        cleaned_data = super().clean()
        wo_date = cleaned_data.get("workorder_date")
        ap_date = cleaned_data.get("approval_date")

        if wo_date and ap_date and ap_date < wo_date:
            raise forms.ValidationError(
                "Approval date cannot be earlier than Work Order date"
            )

        return cleaned_data
