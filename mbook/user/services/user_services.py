from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.hashers import make_password
from ..models import CustomUser, Department, Designation

DEFAULT_PASSWORD = "123456"

def login_user(request, email, password):
        
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return True, "Login successful"
        else:
            return False, "Invalid email or password"


def create_or_update_user_service(form, user_id=None, created_by=None):
    dept_name = form.cleaned_data["department_name"]
    desig_name = form.cleaned_data["designation_name"]

    department, _ = Department.objects.get_or_create(name=dept_name)
    designation, _ = Designation.objects.get_or_create(title=desig_name)
    email = form.cleaned_data["email"]

    if not user_id:
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")

        user = CustomUser(email=email, password=make_password(DEFAULT_PASSWORD),)
    else:
        user = CustomUser.objects.get(id=user_id)

    user.email = form.cleaned_data["email"]
    user.full_name = form.cleaned_data["full_name"]
    user.phone = form.cleaned_data["phone"]
    user.is_active = form.cleaned_data["is_active"]
    user.department = department
    user.designation = designation

    user.save()
    return user