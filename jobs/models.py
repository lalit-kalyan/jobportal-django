from django.db import models
from accounts.models import CustomUser
from cloudinary.models import CloudinaryField


# Create your models here.

class Company(models.Model):
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='companies')

    def __str__(self):
        return self.name
    
    
class Job(models.Model):
    JOB_TYPES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('temporary', 'Temporary'),
        ('freelance', 'Freelance'),
        ('remote', 'Remote')
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    location = models.CharField(max_length=255)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    salary = models.CharField(max_length=100, blank=True) 
    posted_date = models.DateTimeField(auto_now_add=True)
    application_deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    requirement = models.TextField(blank=True)
    education = models.TextField(blank=True)
    type_of_job=models.CharField(max_length=255 ,blank=True)

    def __str__(self):
        return f"{self.title} at {self.company.name}"    


class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applicant = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField(blank=True)
    applied_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='pending', choices=(
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ))

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"Application for {self.job.title} by {self.applicant.username}"
    

    
# free Lancer Profile  

class Profile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    
    # Role field: Applicant (job seeker), Freelancer (gig worker), Employer (job poster)
    ROLE_CHOICES = [
        ('applicant', 'Job Seeker'),
        ('freelancer', 'Freelancer'),
        ('employer', 'Employer'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='applicant')
    
    # Basic fields (sabke liye common)
    bio = models.TextField(max_length=500, blank=True, help_text="Brief introduction about yourself/company.")
    location = models.CharField(max_length=100, blank=True, help_text="City, State, Country.")
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = CloudinaryField('image', folder='profiles', blank=True, null=True)
    
    # Applicant/Freelancer specific (optional fields)
    skills = models.TextField(blank=True, help_text="Comma-separated skills, e.g., Python, Django, React.")
    experience_years = models.PositiveIntegerField(default=0, blank=True, null=True)
    portfolio_link = models.URLField(blank=True, help_text="GitHub, Behance, or personal website.")
    
    # Employer specific (optional fields)
    company_name = models.CharField(max_length=200, blank=True)
    company_website = models.URLField(blank=True)
    industry = models.CharField(max_length=100, blank=True, help_text="e.g., Tech, Marketing, Finance.")
    
    # Common advanced fields (future ke liye)
    is_verified = models.BooleanField(default=False, help_text="Profile verified by admin.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile - {self.get_role_display()}"

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class FreelancerProfile(models.Model):
    AVAILABILITY_CHOICES = [
        ('available', 'Available for Work'),
        ('busy', 'Currently Busy'),
        ('unavailable', 'Not Available'),
    ]

    profile = models.OneToOneField(
        Profile,
        on_delete=models.CASCADE,
        related_name='freelancer_profile',
    )
    headline = models.CharField(
        max_length=150,
        blank=True,
        help_text="Short professional title, e.g., Full Stack Django Developer.",
    )
    hourly_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Hourly rate in USD.",
    )
    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='available',
    )
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    completed_projects = models.PositiveIntegerField(default=0)
    languages = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated languages, e.g., English, Hindi.",
    )
    education = models.CharField(max_length=255, blank=True)
    certifications = models.TextField(blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    response_time = models.CharField(
        max_length=50,
        blank=True,
        help_text="e.g., Within 2 hours.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def display_name(self):
        return self.profile.user.name or self.profile.user.email

    def get_skills_list(self):
        if not self.profile.skills:
            return []
        return [s.strip() for s in self.profile.skills.split(',') if s.strip()]

    def get_languages_list(self):
        if not self.languages:
            return []
        return [lang.strip() for lang in self.languages.split(',') if lang.strip()]

    def __str__(self):
        return f"Freelancer: {self.display_name}"

    class Meta:
        verbose_name = "Freelancer Profile"
        verbose_name_plural = "Freelancer Profiles"
        ordering = ['-rating', '-completed_projects', '-updated_at']
