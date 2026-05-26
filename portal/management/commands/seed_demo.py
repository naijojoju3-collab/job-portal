from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from portal.models import Company, Job, UserProfile


class Command(BaseCommand):
    help = "Create demo IntelliHire users, companies, and jobs."

    def handle(self, *args, **options):
        admin = self.ensure_user("admin", "admin@intellihire.local", "admin12345", UserProfile.ADMIN, is_staff=True, is_superuser=True)
        seeker = self.ensure_user("seeker", "seeker@intellihire.local", "seeker12345", UserProfile.JOB_SEEKER)
        employer = self.ensure_user("employer", "hr@intellihire.local", "employer12345", UserProfile.EMPLOYER)

        profile = seeker.userprofile
        profile.qualification = profile.qualification or "B.Tech Computer Science"
        profile.location = profile.location or "Bengaluru"
        profile.skills = profile.skills or "Python, Django, SQL, Communication"
        profile.save()

        companies = [
            (employer, "NexaCloud Technologies", "Technology", "Bengaluru"),
            (admin, "BrightPath Finance", "Finance", "Mumbai"),
            (admin, "CareWell Health Systems", "Healthcare", "Hyderabad"),
            (admin, "SkillSpring Education", "Education", "Remote"),
        ]

        company_map = {}
        for owner, name, industry, location in companies:
            company, _ = Company.objects.get_or_create(
                owner=owner,
                defaults={"name": name, "industry": industry, "location": location, "verified": True},
            )
            company.name = name
            company.industry = industry
            company.location = location
            company.verified = True
            company.save()
            company_map[name] = company

        jobs = [
            ("Django Backend Developer", "Technology", "Bengaluru", "B.Tech / MCA", "Full Time", "8 - 12 LPA", "Build secure APIs and recruitment workflow modules.", "Python, Django, REST basics, SQL", company_map["NexaCloud Technologies"], employer),
            ("Frontend UI Engineer", "Technology", "Pune", "B.Tech / BCA", "Full Time", "6 - 10 LPA", "Create responsive job portal interfaces and dashboard screens.", "HTML, CSS, JavaScript, accessibility", company_map["NexaCloud Technologies"], employer),
            ("Digital Marketing Executive", "Marketing", "Delhi", "Any Graduate", "Full Time", "4 - 6 LPA", "Manage campaigns for employer branding and candidate outreach.", "SEO, social media, analytics", company_map["SkillSpring Education"], admin),
            ("Finance Analyst", "Finance", "Mumbai", "B.Com / MBA Finance", "Full Time", "5 - 8 LPA", "Analyze hiring budgets, reports, and operational finance metrics.", "Excel, reporting, finance fundamentals", company_map["BrightPath Finance"], admin),
            ("Healthcare Operations Coordinator", "Healthcare", "Hyderabad", "B.Sc / MBA", "Full Time", "4 - 7 LPA", "Coordinate staffing operations and candidate communication.", "Operations, scheduling, communication", company_map["CareWell Health Systems"], admin),
            ("UX Designer Intern", "Design", "Remote", "Design Student / Graduate", "Internship", "15k stipend", "Design clean flows for applications, profiles, and interviews.", "Figma, wireframes, design systems", company_map["NexaCloud Technologies"], employer),
            ("HR Recruitment Manager", "Operations", "Chennai", "MBA HR", "Full Time", "7 - 11 LPA", "Shortlist candidates, schedule interviews, and manage approvals.", "Recruitment, HRIS, interviewing", company_map["SkillSpring Education"], admin),
            ("Remote Data Associate", "Technology", "Remote", "Any Graduate", "Remote", "3 - 5 LPA", "Maintain structured recruitment data and quality checks.", "Data entry, spreadsheets, accuracy", company_map["BrightPath Finance"], admin),
        ]

        for title, category, location, qualification, job_type, salary, description, requirements, company, owner in jobs:
            Job.objects.get_or_create(
                title=title,
                company=company,
                defaults={
                    "employer": owner,
                    "category": category,
                    "location": location,
                    "qualification": qualification,
                    "job_type": job_type,
                    "salary": salary,
                    "description": description,
                    "requirements": requirements,
                    "is_active": True,
                    "approved": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("Admin: admin / admin12345")
        self.stdout.write("Employer: employer / employer12345")
        self.stdout.write("Job seeker: seeker / seeker12345")

    def ensure_user(self, username, email, password, role, **flags):
        user, created = User.objects.get_or_create(username=username, defaults={"email": email, **flags})
        user.email = email
        for key, value in flags.items():
            setattr(user, key, value)
        if created:
            user.set_password(password)
        user.save()
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.role = role
        profile.save()
        return user
