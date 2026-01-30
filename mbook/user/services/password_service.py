from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model

User = get_user_model()
DEFAULT_PASSWORD = "123456"

def send_forgot_password_email(request, email):
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        raise ValueError("Email not registered")

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    reset_link = request.build_absolute_uri(
        f"/reset-password/{uid}/{token}/"
    )

    send_mail(
        subject="Reset your password",
        message=f"Click the link to reset your password:\n\n{reset_link}",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[email],
    )


def reset_password_with_token(uidb64, token, password):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        raise ValueError("Invalid reset link")

    if not default_token_generator.check_token(user, token):
        raise ValueError("Invalid or expired reset link")

    user.password = make_password(password)
    user.save()


def reset_with_default_password(user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return False, "User not found"

    user.password = make_password(DEFAULT_PASSWORD)
    user.save(update_fields=["password"])

    return True, "Password reset to default successfully"