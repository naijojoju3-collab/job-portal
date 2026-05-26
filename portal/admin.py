from django.contrib import admin

from .models import Application, Company, Interview, Job, Notification, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "location", "qualification", "created_at")
    list_filter = ("role", "qualification")
    search_fields = ("user__username", "user__email", "skills")


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "industry", "location", "verified")
    list_filter = ("verified", "industry")
    search_fields = ("name", "owner__username")


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "employer", "category", "location", "is_active", "approved", "created_at")
    list_filter = ("category", "job_type", "is_active", "approved")
    search_fields = ("title", "company__name", "location")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("candidate", "job", "status", "applied_at")
    list_filter = ("status",)
    search_fields = ("candidate__username", "job__title")


admin.site.register(Interview)
admin.site.register(Notification)
