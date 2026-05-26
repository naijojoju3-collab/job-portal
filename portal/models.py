from django.conf import settings
from django.db import models
from django.urls import reverse


class UserProfile(models.Model):
    JOB_SEEKER = "job_seeker"
    EMPLOYER = "employer"
    ADMIN = "admin"

    ROLE_CHOICES = [
        (JOB_SEEKER, "Job Seeker"),
        (EMPLOYER, "Employer / HR"),
        (ADMIN, "Admin"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=JOB_SEEKER)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=120, blank=True)
    qualification = models.CharField(max_length=160, blank=True)
    skills = models.TextField(blank=True)
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class Company(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=160)
    industry = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Job(models.Model):
    FULL_TIME = "Full Time"
    PART_TIME = "Part Time"
    INTERNSHIP = "Internship"
    REMOTE = "Remote"

    JOB_TYPES = [
        (FULL_TIME, "Full Time"),
        (PART_TIME, "Part Time"),
        (INTERNSHIP, "Internship"),
        (REMOTE, "Remote"),
    ]

    CATEGORY_CHOICES = [
        ("Technology", "Technology"),
        ("Marketing", "Marketing"),
        ("Finance", "Finance"),
        ("Healthcare", "Healthcare"),
        ("Design", "Design"),
        ("Operations", "Operations"),
        ("Education", "Education"),
    ]

    employer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, blank=True, null=True)
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=80, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=120)
    qualification = models.CharField(max_length=160)
    job_type = models.CharField(max_length=40, choices=JOB_TYPES, default=FULL_TIME)
    salary = models.CharField(max_length=80, blank=True)
    description = models.TextField()
    requirements = models.TextField()
    is_active = models.BooleanField(default=True)
    approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("job_detail", args=[self.pk])


class Application(models.Model):
    APPLIED = "Applied"
    SHORTLISTED = "Shortlisted"
    INTERVIEW = "Interview Scheduled"
    APPROVED = "Approved"
    REJECTED = "Rejected"

    STATUS_CHOICES = [
        (APPLIED, "Applied"),
        (SHORTLISTED, "Shortlisted"),
        (INTERVIEW, "Interview Scheduled"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=40, choices=STATUS_CHOICES, default=APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("job", "candidate")
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.candidate.username} -> {self.job.title}"


class Interview(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name="interview")
    scheduled_at = models.DateTimeField()
    meeting_link = models.URLField(blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Interview for {self.application}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=120)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
