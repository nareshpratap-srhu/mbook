from django.urls import path
import user.views as user_views
app_name = "user"

urlpatterns = [
    path('', user_views.login_view, name='login'),
    path('logout/', user_views.logout_view, name='logout'),
    path("forgot-password/",user_views.forgot_password, name="forgot_password"),
    path("reset-password/<uidb64>/<token>/",user_views.reset_password, name="reset_password"),  
    path("manage-users/", user_views.manage_users, name="manage_users"),
    path("create-user/", user_views.create_user, name="create_user"),
    path("user/<int:pk>/", user_views.get_user, name="get_user"),
    path("reset-password/<int:user_id>/", user_views.reset_password, name="reset_password"),
    path("reset-user-password/", user_views.reset_user_password, name="reset_user_password"),
    path("user-profile/", user_views.user_profile, name="user_profile"),


]