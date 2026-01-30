from django import forms
from .models import CustomUser

class UserCreateForm(forms.ModelForm):
    department_name = forms.CharField(label="Department",required=True)
    designation_name = forms.CharField(label="Designation",required=True)

    class Meta:
        model = CustomUser
        fields = ["email", "full_name", "phone", "is_active"]
        widgets = {
            "email": forms.EmailInput(attrs={'class': 'form-control'}),
            "full_name": forms.TextInput(attrs={'class': 'form-control'}),
            "phone": forms.TextInput(attrs={'class': 'form-control'}),
            "is_active": forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get("email")

        if self.instance and self.instance.pk:
            if CustomUser.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError("Email already exists")
        else:
            if CustomUser.objects.filter(email=email).exists():
                raise forms.ValidationError("Email already exists")

        return email
