from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from portal import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("test/<int:skill_id>/", views.take_test, name="take_test"),
    path("jobs/", views.jobs, name="jobs"),
    path("insights/", views.insights, name="insights"),
    path("forum/", views.forum, name="forum"),
    path("forum/reply/<int:post_id>/", views.reply, name="reply"),
    path("profile/", views.profile, name="profile"),
    path("resume/", views.resume, name="resume"),
]
