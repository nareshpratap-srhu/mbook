import logging
from django.contrib.auth.hashers import make_password
from user.models import CustomUser, Department, Designation
from django.contrib.auth import update_session_auth_hash

logger = logging.getLogger(__name__)


def update_profile_service(user, data):
    logger.info(f"[PROFILE] Update started for user_id={user.id}")

    dept_name = data.get("department_name")
    desig_name = data.get("designation_name")
    if dept_name:
        department, _ = Department.objects.get_or_create(name=dept_name)
        user.department = department

    if desig_name:
        designation, _ = Designation.objects.get_or_create(title=desig_name)
        user.designation = designation


    user.full_name = data.get("full_name")
    user.phone = data.get("phone")

    user.save()

    logger.info(f"[PROFILE] Update completed for user_id={user.id}")
    return user


def change_password_service(request,user, new_password):
    logger.info(f"[PASSWORD] Change password started for user_id={user.id}")

    user.password = make_password(new_password)
    user.save()
    update_session_auth_hash(request, user)
    logger.info(f"[PASSWORD] Password updated successfully for user_id={user.id}")
