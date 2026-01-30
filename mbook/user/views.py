from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.views.decorators.cache import never_cache
from django.contrib.auth.decorators import login_required
from .models import Department, Designation, CustomUser
from .forms import UserCreateForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .services.password_service import send_forgot_password_email,reset_password_with_token
from .services.user_services import login_user, create_or_update_user_service
from user.services.user_profile_services import update_profile_service, change_password_service
import logging

logger = logging.getLogger(__name__)

User = get_user_model()
token_generator = PasswordResetTokenGenerator()

def login_view(request):
    if request.user.is_authenticated:
        return redirect('workorder:dashboard')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        success, message = login_user(request, email, password)
        if success:
            return redirect('workorder:dashboard')
        else:
            messages.error(request, message)

    return render(request, 'login.html')


@never_cache
def logout_view(request):
    logout(request)  
    return redirect('user:login')


def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            send_forgot_password_email(request, email)
            messages.success(request, "Password reset link sent to your email")
            return redirect("user:login")
        except ValueError as e:
            messages.error(request, str(e))
            return redirect("user:forgot_password")

    return render(request, "forgotPassword.html")

def reset_password(request, uidb64, token):
    if request.method == "POST":
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect(request.path)

        try:
            reset_password_with_token(uidb64, token, password)
            messages.success(request, "Password reset successfully")
            return redirect("user:login")
        except ValueError as e:
            messages.error(request, str(e))
            return redirect("user:login")

    return render(request, "resetPassword.html")

@login_required
def reset_user_password(request, user_id):
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        success, message = reset_with_default_password(user_id)
        if success:
            return JsonResponse({
                "status": "success","message": message
            })

        return JsonResponse({
            "status": "error","message": message
        }, status=400)

def manage_users(request):
    users = CustomUser.objects.all()
    departments = Department.objects.values_list("name", flat=True)
    designations = Designation.objects.values_list("title", flat=True)

    form = UserCreateForm()

    return render(request, "manageUsers.html", {
        "users": users,
        "departments": departments,
        "designations": designations,
        "form": form,
    })


def create_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    user_id = request.POST.get("user_id")

    if user_id:
        user = get_object_or_404(CustomUser, id=user_id)
        form = UserCreateForm(request.POST, instance=user)
    else:
        form = UserCreateForm(request.POST)

    if not form.is_valid():
        return JsonResponse({"error": form.errors}, status=400)

    try:
        user = create_or_update_user_service(
            form=form,
            user_id=user_id,
            created_by=request.user
        )
        return JsonResponse({"success": "User saved successfully"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


def get_user(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)

    return JsonResponse({
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "is_active": user.is_active,
        "department": user.department.name if user.department else "",
        "designation": user.designation.title if user.designation else "",
    })


def user_profile(request):
    logger.info("Profile page accessed")

    if request.method == "POST":
        if "update_profile" in request.POST:
            form = UserCreateForm(request.POST, instance=request.user)
            update_profile_service(request.user, request.POST)
            messages.success(request, "Profile updated successfully")
        elif "change_password" in request.POST:
            password = request.POST.get("password")
            confirm = request.POST.get("confirm_password")

            if password != confirm:
                messages.error(request, "Passwords do not match")
            else:
                change_password_service(request,request.user, password)
                messages.success(request, "Password changed successfully")

        return redirect("user:user_profile")
    
    form = UserCreateForm(instance=request.user)
    departments = Department.objects.values_list("name", flat=True)
    designations = Designation.objects.values_list("title", flat=True)

    return render(request, "userProfile.html", {
        "form": form, 
        "departments": departments,
        "designations": designations,
    })