from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Job, Application, Company, Profile, FreelancerProfile


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """
    Admin interface for managing company profiles.
    Based on CustomUser model (email and name fields).
    """
    list_display = ['name', 'owner', 'website']
    search_fields = ['name', 'owner__email', 'owner__name']
    fieldsets = (
        (None, {
            'fields': ('name', 'owner')
        }),
        (_('Details'), {
            'fields': ('description', 'website')
        }),
    )


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """
    Admin interface for managing job postings.
    """
    list_display = ['id','title', 'company', 'location', 'job_type', 'is_active', 'posted_date']
    list_filter = ['job_type', 'is_active', 'posted_date', 'application_deadline']
    search_fields = ['title', 'description', 'company__name']
    readonly_fields = ['posted_date']
    date_hierarchy = 'posted_date'
    fieldsets = (
        (None, {
            'fields': ('title', 'company', 'location', 'job_type')
        }),
        (_('Details'), {
            'fields': ('description', 'salary', 'application_deadline' , 'requirement' ,'education' ,'type_of_job' )
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
        (_('Timestamps'), {
            'fields': ('posted_date',),
            'classes': ('collapse',)
        }),
    )
    
    
@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    """
    Admin interface for managing job applications.
    Based on CustomUser model (email for applicant display).
    """
    list_display = ['job', 'applicant', 'status', 'applied_date']
    list_filter = ['status', 'applied_date', 'job__job_type']
    search_fields = ['job__title', 'applicant__email', 'applicant__name']
    readonly_fields = ['applied_date']
    date_hierarchy = 'applied_date'
    list_select_related = ['job', 'applicant', 'job__company']  # Optimize queries
    fieldsets = (
        (None, {
            'fields': ('job', 'applicant')
        }),
        (_('Application Details'), {
            'fields': ('resume', 'cover_letter', 'status')
        }),
        (_('Timestamps'), {
            'fields': ('applied_date',),
            'classes': ('collapse',)
        }),
    )
    # Raw ID fields for better performance with large datasets
    
    raw_id_fields = ['job', 'applicant']    



@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'location', 'is_verified']
    list_filter = ['role', 'is_verified']
    search_fields = ['user__username', 'company_name']


@admin.register(FreelancerProfile)
class FreelancerProfileAdmin(admin.ModelAdmin):
    list_display = ['profile', 'headline', 'hourly_rate', 'availability', 'rating', 'completed_projects']
    list_filter = ['availability', 'updated_at']
    search_fields = ['profile__user__email', 'profile__user__name', 'headline']
    raw_id_fields = ['profile']
    readonly_fields = ['created_at', 'updated_at']