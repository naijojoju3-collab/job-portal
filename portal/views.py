from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ApplicationForm, CompanyForm, InterviewForm, JobForm, ProfileForm, RegisterForm
from .models import Application, Company, Interview, Job, Notification, UserProfile


FEATURES = [
    (1, "User Registration", "Users can create accounts as job seekers or employers."),
    (2, "Secure Login", "Authentication system protects dashboards and role-based pages."),
    (3, "Resume Upload", "Candidates can upload resumes and certificates for recruiters."),
    (4, "Job Posting", "Employers can publish and update job vacancies."),
    (5, "Job Search", "Users can search jobs using category, location, and qualification filters."),
    (6, "Online Application", "Candidates can apply directly through the portal."),
    (7, "Application Approval", "Managers can approve, reject, or shortlist applications."),
    (8, "Recruitment Management", "HR teams can manage candidate pipelines centrally."),
    (9, "Interview Scheduling", "Employers can schedule interviews with notes and links."),
    (10, "Application Tracking", "Users can track the status of every application."),
    (11, "Notifications", "System sends dashboard alerts for important updates."),
    (12, "Admin Panel", "Admin users monitor users, jobs, approvals, and applications."),
    (13, "Responsive Design", "The website works smoothly on mobile, tablet, and desktop."),
]


def get_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def notify(user, title, message):
    Notification.objects.create(user=user, title=title, message=message)


def home(request):
    jobs = Job.objects.filter(is_active=True, approved=True)[:6]
    stats = {
        "jobs": Job.objects.filter(is_active=True, approved=True).count(),
        "companies": Company.objects.count(),
        "applications": Application.objects.count(),
        "seekers": UserProfile.objects.filter(role=UserProfile.JOB_SEEKER).count(),
    }
    return render(request, "portal/home.html", {"jobs": jobs, "features": FEATURES, "stats": stats})


def about(request):
    return render(request, "portal/about.html", {"features": FEATURES})


def job_list(request):
    jobs = Job.objects.filter(is_active=True, approved=True)
    q = request.GET.get("q", "")
    category = request.GET.get("category", "")
    location = request.GET.get("location", "")
    qualification = request.GET.get("qualification", "")

    if q:
        jobs = jobs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(company__name__icontains=q))
    if category:
        jobs = jobs.filter(category=category)
    if location:
        jobs = jobs.filter(location__icontains=location)
    if qualification:
        jobs = jobs.filter(qualification__icontains=qualification)

    context = {
        "jobs": jobs,
        "categories": Job.CATEGORY_CHOICES,
        "filters": {"q": q, "category": category, "location": location, "qualification": qualification},
    }
    return render(request, "portal/job_list.html", context)


def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True, approved=True)
    already_applied = request.user.is_authenticated and Application.objects.filter(job=job, candidate=request.user).exists()
    return render(request, "portal/job_detail.html", {"job": job, "already_applied": already_applied})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.save()
            UserProfile.objects.create(user=user, role=form.cleaned_data["role"])
            if form.cleaned_data["role"] == UserProfile.EMPLOYER:
                Company.objects.create(owner=user, name=f"{user.username.title()} Careers")
            login(request, user)
            messages.success(request, "Registration successful. Welcome to IntelliHire.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "portal/register.html", {"form": form})


@login_required
def dashboard(request):
    profile = get_profile(request.user)
    if profile.role == UserProfile.EMPLOYER:
        jobs = Job.objects.filter(employer=request.user).annotate(application_count=Count("applications"))
        applications = Application.objects.filter(job__employer=request.user).select_related("candidate", "job")
        return render(request, "portal/employer_dashboard.html", {"profile": profile, "jobs": jobs, "applications": applications})
    if profile.role == UserProfile.ADMIN or request.user.is_staff:
        return redirect("admin_panel")

    applications = Application.objects.filter(candidate=request.user).select_related("job", "job__company")
    recommended = Job.objects.filter(is_active=True, approved=True)
    if profile.qualification:
        recommended = recommended.filter(qualification__icontains=profile.qualification.split()[0])
    return render(request, "portal/seeker_dashboard.html", {"profile": profile, "applications": applications, "recommended": recommended[:5]})


@login_required
def profile(request):
    user_profile = get_profile(request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=user_profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=user_profile, user=request.user)
    return render(request, "portal/profile.html", {"form": form, "profile": user_profile})


@login_required
def company_profile(request):
    profile = get_profile(request.user)
    if profile.role != UserProfile.EMPLOYER:
        messages.error(request, "Only employers can manage a company profile.")
        return redirect("dashboard")
    company, _ = Company.objects.get_or_create(owner=request.user, defaults={"name": f"{request.user.username.title()} Careers"})
    if request.method == "POST":
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile saved.")
            return redirect("dashboard")
    else:
        form = CompanyForm(instance=company)
    return render(request, "portal/company_profile.html", {"form": form})


@login_required
def job_create(request):
    profile = get_profile(request.user)
    if profile.role != UserProfile.EMPLOYER:
        return redirect("dashboard")
    company, _ = Company.objects.get_or_create(owner=request.user, defaults={"name": f"{request.user.username.title()} Careers"})
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.employer = request.user
        job.company = company
        job.save()
        messages.success(request, "Job posted successfully.")
        return redirect("dashboard")
    return render(request, "portal/job_form.html", {"form": form, "title": "Post a Job"})


@login_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk, employer=request.user)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated successfully.")
        return redirect("dashboard")
    return render(request, "portal/job_form.html", {"form": form, "title": "Edit Job"})


@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True, approved=True)
    profile = get_profile(request.user)
    if profile.role != UserProfile.JOB_SEEKER:
        messages.error(request, "Employer accounts cannot apply for jobs.")
        return redirect("job_detail", pk=pk)
    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.info(request, "You already applied for this job.")
        return redirect("dashboard")

    form = ApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.job = job
        application.candidate = request.user
        application.save()
        notify(request.user, "Application submitted", f"Your application for {job.title} was sent to the recruiter.")
        notify(job.employer, "New job application", f"{request.user.username} applied for {job.title}.")
        messages.success(request, "Application submitted successfully.")
        return redirect("dashboard")
    return render(request, "portal/apply.html", {"form": form, "job": job})


@login_required
def update_application_status(request, pk, status):
    application = get_object_or_404(Application, pk=pk, job__employer=request.user)
    allowed = {Application.SHORTLISTED, Application.APPROVED, Application.REJECTED}
    if status in allowed:
        application.status = status
        application.save()
        notify(application.candidate, "Application update", f"Your application for {application.job.title} is now {status}.")
        messages.success(request, f"Application marked as {status}.")
    return redirect("dashboard")


@login_required
def schedule_interview(request, pk):
    application = get_object_or_404(Application, pk=pk, job__employer=request.user)
    interview = getattr(application, "interview", None)
    form = InterviewForm(request.POST or None, instance=interview)
    if request.method == "POST" and form.is_valid():
        interview = form.save(commit=False)
        interview.application = application
        interview.save()
        application.status = Application.INTERVIEW
        application.save()
        notify(application.candidate, "Interview scheduled", f"Interview scheduled for {application.job.title}. Check your dashboard.")
        messages.success(request, "Interview scheduled and candidate notified.")
        return redirect("dashboard")
    return render(request, "portal/interview_form.html", {"form": form, "application": application})


@login_required
def admin_panel(request):
    profile = get_profile(request.user)
    if profile.role != UserProfile.ADMIN and not request.user.is_staff:
        messages.error(request, "Admin access required.")
        return redirect("dashboard")
    context = {
        "users": User.objects.select_related("userprofile")[:30],
        "jobs": Job.objects.select_related("company", "employer")[:30],
        "applications": Application.objects.select_related("candidate", "job")[:30],
        "stats": {
            "users": User.objects.count(),
            "jobs": Job.objects.count(),
            "pending": Job.objects.filter(approved=False).count(),
            "applications": Application.objects.count(),
        },
    }
    return render(request, "portal/admin_panel.html", context)


@login_required
def toggle_job_approval(request, pk):
    profile = get_profile(request.user)
    if profile.role != UserProfile.ADMIN and not request.user.is_staff:
        return redirect("dashboard")
    job = get_object_or_404(Job, pk=pk)
    job.approved = not job.approved
    job.save()
    notify(job.employer, "Job approval updated", f"{job.title} approval status changed by admin.")
    return redirect("admin_panel")


@login_required
def notifications(request):
    request.user.notifications.update(is_read=True)
    return render(request, "portal/notifications.html", {"notifications": request.user.notifications.all()})


@login_required
def download_resume(request, profile_id):
    profile = get_object_or_404(UserProfile, pk=profile_id)
    allowed = request.user == profile.user or request.user.is_staff or Job.objects.filter(employer=request.user, applications__candidate=profile.user).exists()
    if not allowed or not profile.resume:
        raise Http404
    return FileResponse(profile.resume.open("rb"), as_attachment=True)


def contact(request):
    if request.method == "POST":
        messages.success(request, "Support request received. Our recruitment support team will respond soon.")
        return redirect("contact")
    return render(request, "portal/contact.html")
