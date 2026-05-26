from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("jobs/", views.job_list, name="job_list"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
    path("jobs/<int:pk>/apply/", views.apply_job, name="apply_job"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="portal/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("resume/download/<int:profile_id>/", views.download_resume, name="download_resume"),
    path("employer/company/", views.company_profile, name="company_profile"),
    path("employer/jobs/new/", views.job_create, name="job_create"),
    path("employer/jobs/<int:pk>/edit/", views.job_edit, name="job_edit"),
    path("applications/<int:pk>/<str:status>/", views.update_application_status, name="update_application_status"),
    path("applications/<int:pk>/interview/", views.schedule_interview, name="schedule_interview"),
    path("admin-panel/", views.admin_panel, name="admin_panel"),
    path("admin-panel/jobs/<int:pk>/toggle/", views.toggle_job_approval, name="toggle_job_approval"),
    path("notifications/", views.notifications, name="notifications"),
    path("contact/", views.contact, name="contact"),
]
