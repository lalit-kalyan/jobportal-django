from django import forms
from django.forms import ModelForm, ModelChoiceField, Select, TextInput, Textarea, EmailInput, FileInput, CheckboxInput, DateInput
from .models import Company, Job, Application, Profile, FreelancerProfile
from django.utils import timezone


#! COMPANY FORM ----------------------------------------------------------------------

class CompanyForm(ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'website', 'description' , 'owner']
        labels = {
            'name': 'Company Name',
            'website': 'Website URL',
            'description': 'Company Description',
            'owner': 'Owner',
        }
        
        widgets = {
            'name': TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter company name',
            }),
            'website': TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com',
            }),
            'description': Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your company...',
            }),
            'owner': Select(attrs={
                'class': 'form-select',
            }),
        }
        
        error_messages = {
            'name': {
                'required': 'Company name is required.',
                'max_length': 'Name must be at most 255 characters.',
            },
            'website': {
                'invalid': 'Enter a valid URL.',
            },
            'description': {
                'max_length': 'Description must be at most 500 characters.',  # Assuming TextField limit
            },
        }
        
        
#! JOB FORM ----------------------------------------------------------------------        
        
class JobForm(ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'company', 'location', 'job_type', 'salary', 'application_deadline', 'requirement' , 'education', 'type_of_job', 'is_active']
        labels = {
            'title': 'Job Title',
            'description': 'Job Description',
            'company': 'Company',
            'location': 'Location',
            'job_type': 'Job Type',
            'salary': 'Salary Range',
            'application_deadline': 'Application Deadline',
            'requirement':'Requirements',
            'education':'Education',
            'type_of_job': 'Type of job ',
            'is_active': 'Is Active',
            
        }
        widgets = {
            'title': TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter job title',
            }),
            'description': Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Describe the job responsibilities and requirements...',
            }),
            'requirement': Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': ' Skills Requirement for this job..',
            }),
            'education': Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Skills required for the job...',
            }),
            'type_of_job': Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Type of Job..',
            }),
            'company': Select(attrs={
                'class': 'form-select',
            }),
            'location': TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Remote, New York, NY',
            }),
            'job_type': Select(attrs={
                'class': 'form-select',
            }),
            'salary': TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., $50,000 - $70,000',
            }),
            'application_deadline': DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'is_active': CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
        error_messages = {
            'title': {
                'required': 'Job title is required.',
                'max_length': 'Title must be at most 255 characters.',
            },
            'description': {
                'required': 'Job description is required.',
            },
            'location': {
                'max_length': 'Location must be at most 255 characters.',
            },
            'salary': {
                'max_length': 'Salary info must be at most 100 characters.',
            },
        }

    def clean(self):
        cleaned_data = super().clean()
        # Custom error example: Ensure deadline is in future
        deadline = cleaned_data.get('application_deadline')
        
        posted_date = self.instance.posted_date
        if not posted_date:  # If None (new job)
            posted_date = timezone.now().date()
        
        if deadline and deadline < posted_date:
            raise forms.ValidationError("Application deadline must be in the future.")
        return cleaned_data
    
    
#! APPLICATION FORM ----------------------------------------------------------------------    

class ApplicationForm(ModelForm):
    class Meta:
        model = Application
        fields = ['resume', 'cover_letter', 'status']
        labels = {
            'resume': 'Resume (PDF/Word)',
            'cover_letter': 'Cover Letter',
            'status': 'Status',
        }
        widgets = {
            'resume': FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx',
            }),
            'cover_letter': Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Write a brief cover letter...',
            }),
            'status': Select(attrs={
                'class': 'form-select',
            }),
        }
        error_messages = {
            'resume': {
                'required': 'Resume is required.',
            },
            'cover_letter': {
                'max_length': 'Cover letter must be at most 1000 characters.',
            },
        }
        
    def __init__(self, *args, user=None, **kwargs):
        """
        Custom init to handle 'user' argument.
        Sets applicant to the provided user for new forms.
        """
        super().__init__(*args, **kwargs)
        self.user = user  # Store user for later use (e.g., in clean)
        if user and self.instance.pk is None:  # New application
            self.instance.applicant = user  # Pre-set applicant
        # Optional: Hide status field for applicants (set default 'pending')
        if user and not self.instance.pk:  # Assuming user is applicant
            self.fields['status'].widget = forms.HiddenInput()
            self.fields['status'].initial = 'pending'    

    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume:
            if resume.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError("Resume file size must be under 5MB.")
            # Add more validation (e.g., MIME types) if needed
        return resume

    def clean(self):
        cleaned_data = super().clean()
        # Custom error: Prevent duplicate application (enforced by unique_together, but add msg)
        if self.instance.pk is None:  # New application
            job = cleaned_data.get('job')
            applicant = self.instance.applicant
            if job and applicant:
                if Application.objects.filter(job=job, applicant=applicant).exists():
                    raise forms.ValidationError("You have already applied to this job.")
        return cleaned_data    
    
#! Profile FORM ------------------------------------------------------------------------------------------   
class ProfileForm(forms.ModelForm):
    """
    Form for creating/updating user profile after registration.
    Role is required; other fields optional.
    """
    class Meta:
        model = Profile
        fields = ['role', 'bio', 'location', 'phone_number', 'profile_picture', 
                'skills', 'experience_years', 'portfolio_link', 
                'company_name', 'company_website', 'industry']
        

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make role required
        self.fields['role'].required = True
        # Hide employer/freelancer fields initially; use JS to show based on role
        self.fields['company_name'].widget = forms.HiddenInput()
        self.fields['company_website'].widget = forms.HiddenInput()
        self.fields['industry'].widget = forms.HiddenInput()
        self.fields['portfolio_link'].widget = forms.HiddenInput()
        self.fields['experience_years'].widget = forms.HiddenInput()

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        if not role:
            raise forms.ValidationError("Please select a role to continue.")
        return cleaned_data


#! Freelancer Profile FORM ----------------------------------------------------------------
class FreelancerProfileForm(forms.ModelForm):
    class Meta:
        model = FreelancerProfile
        fields = [
            'headline',
            'hourly_rate',
            'availability',
            'languages',
            'education',
            'certifications',
            'github_url',
            'linkedin_url',
            'response_time',
            'completed_projects',
        ]
        widgets = {
            'headline': TextInput(attrs={
                'class': 'fp-input',
                'placeholder': 'e.g., Full Stack Django Developer',
            }),
            'hourly_rate': forms.NumberInput(attrs={
                'class': 'fp-input',
                'placeholder': 'e.g., 35.00',
                'step': '0.01',
                'min': '0',
            }),
            'availability': Select(attrs={
                'class': 'fp-input',
            }),
            'languages': TextInput(attrs={
                'class': 'fp-input',
                'placeholder': 'e.g., English, Hindi',
            }),
            'education': TextInput(attrs={
                'class': 'fp-input',
                'placeholder': 'e.g., B.Tech in Computer Science',
            }),
            'certifications': Textarea(attrs={
                'class': 'fp-input',
                'rows': 3,
                'placeholder': 'List your certifications (one per line)...',
            }),
            'github_url': forms.URLInput(attrs={
                'class': 'fp-input',
                'placeholder': 'https://github.com/username',
            }),
            'linkedin_url': forms.URLInput(attrs={
                'class': 'fp-input',
                'placeholder': 'https://linkedin.com/in/username',
            }),
            'response_time': TextInput(attrs={
                'class': 'fp-input',
                'placeholder': 'e.g., Within 2 hours',
            }),
            'completed_projects': forms.NumberInput(attrs={
                'class': 'fp-input',
                'min': '0',
            }),
        }