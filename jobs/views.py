from django.http import Http404
from django.db.models import Q
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Job, Profile, FreelancerProfile
from accounts.models import CustomUser
from .forms import JobForm, ProfileForm, FreelancerProfileForm
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import CompanyForm, JobForm, ApplicationForm
from django.contrib.auth.decorators import login_required

# Create your views here.


#! ---------------- FINAL VIEW  START --------------------------------------

class UserCompaniesView(LoginRequiredMixin, ListView):
    template_name = 'jobs/all_jobs.html'
    
    def get_queryset(self):
        print("Inside UserCompaniesView --------------------- ")
        print(self.request.user.companies.first())
        return self.request.user.companies.all()

# JOB VIEWS -------------------------------------------------------
# (1.)
class JobCreateView(LoginRequiredMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('job_list')
    
    def form_valid(self, form):
        company = form.cleaned_data.get('company')
        print(company)
        if not company:  # No company selected
            messages.error(self.request, 'You must create a company first before posting a job.')
            return self.form_invalid(form)
        if company.owner != self.request.user:  # Ownership check
            messages.error(self.request, 'You can only post jobs for your own company.')
            return self.form_invalid(form)
        messages.success(self.request, 'Job posted successfully!')
        return super().form_valid(form)

# (2.)
class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_details.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Check if user has applied
        if self.request.user.is_authenticated:
            context['has_applied'] = Application.objects.filter(
                job=self.object, applicant=self.request.user
            ).exists()
        return context
    
# Job LIST  Views 
#(3.)
class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 10

    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True).order_by('-posted_date')
        query = Q()
        
        # TITLE FILTER (Multiple partial search with OR) 
        titles = self.request.GET.getlist('title')  # Multiple titles allowed
        if titles:
            title_query = Q()
            for t in titles:
                if t:  # Empty strings ignore karo
                    title_query |= Q(title__icontains=t)
            if title_query:
                query &= title_query
        
        # JOB TYPE FILTER (Multiple choices with __in)
        job_types = self.request.GET.getlist('job_type')
        if job_types:
            # Filter out empty strings
            job_types = [jt for jt in job_types if jt]
            if job_types:
                query &= Q(job_type__in=job_types)        
        
        # LOCATION FILTER (Partial search, single input)
        location = self.request.GET.get('location', '').strip()
        if location:
            query &= Q(location__icontains=location)
        
        
        # Final Query
        if query:
            queryset = queryset.filter(query)

        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Extra context for form (retain values and options)
        context['job_choices'] = Job.JOB_TYPES  # e.g., ['full_time', 'part_time']
        context['selected_job_types'] = self.request.GET.getlist('job_type')
        context['current_title'] = self.request.GET.get('title', '')
        context['current_description'] = self.request.GET.get('description', '')
        context['current_location'] = self.request.GET.get('location', '')
        
        return context    
    

#? Apllication VIEWS ---------------------------------------------------------

# (1.) APPLY FOR JOB 
def apply_to_job(request, pk):
    print("-------------------------------------------")
    print(pk)
    
    job = get_object_or_404(Job, pk=pk, is_active=True)
    if request.user.is_anonymous:
        messages.warning(request, 'Please log in to apply.')
        return redirect('login')

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, 'You have already applied to this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            messages.success(request, 'Application submitted successfully!')
            return redirect('job_detail', pk=pk)
    else:
        form = ApplicationForm(user=request.user)

    return render(request, 'jobs/apply_form.html', {'form': form, 'job': job})


#? PROFILE ------------------------------------------------------------------------
@login_required
def complete_profile(request):
    # If profile already exists, redirect to edit or dashboard
    if hasattr(request.user, 'profile'):
        messages.info(request, 'Your profile is already set up.')
        return redirect('profile_edit')  # Or dashboard
    
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user  # Link to current user
            profile.save()
            messages.success(request, 'Profile created successfully! Welcome aboard.')
            return redirect('home')  # Now user can browse jobs
    else:
        form = ProfileForm()
    
    return render(request, 'jobs/edit_profile.html', {'form': form})

@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile_detail')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'jobs/edit_profile.html', {'form': form})


@login_required
def profileDetail(request,  pk):
    if pk: 
        user= get_object_or_404(CustomUser , id=pk)
        profile = get_object_or_404(Profile , user=user)
        is_owner = request.user.is_authenticated and request.user.id == user.id
        print(is_owner)
        
    else:
        # Own profile
        if not request.user.is_authenticated:
            raise Http404("Profile requires login.")
        user = request.user
        profile = get_object_or_404(Profile, user=user)
        is_owner = True    
    
    jobs_applied =0
    
    if profile.role in ['applicant', 'freelancer']:
        jobs_applied = Application.objects.filter(applicant=user).count()
    
    context = {
        'profile': profile,
        'jobs_applied': jobs_applied,
        'is_owner': is_owner,
        'user': user,
    }
    
    
    return render(request, 'jobs/profile_detail.html' , context )


#? FREELANCER PROFILE -------------------------------------------------------------
class FreelancerListView(ListView):
    model = FreelancerProfile
    template_name = 'jobs/freelancer_list.html'
    context_object_name = 'freelancers'
    paginate_by = 12

    def get_queryset(self):
        queryset = FreelancerProfile.objects.select_related(
            'profile', 'profile__user'
        ).order_by('-rating', '-completed_projects', '-updated_at')

        q = self.request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(
                Q(profile__user__name__icontains=q)
                | Q(profile__user__email__icontains=q)
                | Q(headline__icontains=q)
                | Q(profile__skills__icontains=q)
                | Q(profile__location__icontains=q)
            )

        availability = self.request.GET.get('availability', '').strip()
        valid_availabilities = {choice[0] for choice in FreelancerProfile.AVAILABILITY_CHOICES}
        if availability in valid_availabilities:
            queryset = queryset.filter(availability=availability)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '').strip()
        context['selected_availability'] = self.request.GET.get('availability', '').strip()
        context['availability_choices'] = FreelancerProfile.AVAILABILITY_CHOICES
        context['total_results'] = context['paginator'].count
        return context


def freelancer_detail(request, pk):
    freelancer = get_object_or_404(
        FreelancerProfile.objects.select_related('profile', 'profile__user'),
        pk=pk,
    )
    is_owner = (
        request.user.is_authenticated
        and request.user.id == freelancer.profile.user_id
    )
    context = {
        'freelancer': freelancer,
        'profile': freelancer.profile,
        'skills': freelancer.get_skills_list(),
        'languages': freelancer.get_languages_list(),
        'is_owner': is_owner,
    }
    return render(request, 'jobs/freelancer_profile.html', context)


@login_required
def edit_freelancer_profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if not profile:
        messages.info(request, 'Please complete your basic profile first.')
        return redirect('complete_profile')

    freelancer, _ = FreelancerProfile.objects.get_or_create(profile=profile)

    if request.method == 'POST':
        form = FreelancerProfileForm(request.POST, instance=freelancer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Freelancer profile updated successfully!')
            return redirect('freelancer_detail', pk=freelancer.pk)
    else:
        form = FreelancerProfileForm(instance=freelancer)

    return render(request, 'jobs/freelancer_form.html', {
        'form': form,
        'freelancer': freelancer,
        'profile': profile,
    })



#! ---------------- FINAL VIEW  END --------------------------------------


































#! jobs/views.py -----------------------------------------------------------------------------
from django.shortcuts import render, redirect, get_object_or_404


from django.contrib import messages

from django.db.models import Q
from .models import Company, Job, Application


# --- Company Views ---
class CompanyListView(ListView):
    model = Company
    template_name = 'jobs/company_list.html'
    context_object_name = 'companies'
    paginate_by = 10

    def get_queryset(self):
        queryset = Company.objects.all().order_by('name')
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) | Q(owner__email__icontains=query)
            )
        return queryset

class CompanyDetailView(DetailView):
    model = Company
    template_name = 'jobs/company_detail.html'
    context_object_name = 'company'

class CompanyCreateView(LoginRequiredMixin, CreateView):
    model = Company
    form_class = CompanyForm
    template_name = 'jobs/company_form.html'
    success_url = reverse_lazy('company_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user  # Pass user to pre-set owner
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Company created successfully!')
        return super().form_valid(form)

class CompanyUpdateView(LoginRequiredMixin, UpdateView):
    model = Company
    form_class = CompanyForm
    template_name = 'jobs/company_form.html'
    success_url = reverse_lazy('company_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def test_func(self):  # Ownership check
        company = self.get_object()
        return company.owner == self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Company updated successfully!')
        return super().form_valid(form)

class CompanyDeleteView(LoginRequiredMixin, DeleteView):
    model = Company
    template_name = 'jobs/company_confirm_delete.html'
    success_url = reverse_lazy('company_list')

    def test_func(self):  # Ownership check
        company = self.get_object()
        return company.owner == self.request.user

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Company deleted successfully!')
        return super().delete(request, *args, **kwargs)




class JobUpdateView(LoginRequiredMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('job_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def test_func(self):  # Ownership check
        job = self.get_object()
        return job.company.owner == self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Job updated successfully!')
        return super().form_valid(form)

class JobDeleteView(LoginRequiredMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('job_list')

    def test_func(self):  # Ownership check
        job = self.get_object()
        return job.company.owner == self.request.user

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Job deleted successfully!')
        return super().delete(request, *args, **kwargs)

# --- Application Views ---
class ApplicationListView(LoginRequiredMixin, ListView):
    model = Application
    template_name = 'jobs/application_list.html'
    context_object_name = 'applications'
    paginate_by = 10

    def get_queryset(self):
        # Show only user's applications
        return Application.objects.filter(applicant=self.request.user).order_by('-applied_date')

class ApplicationDetailView(LoginRequiredMixin, DetailView):
    model = Application
    template_name = 'jobs/application_detail.html'
    context_object_name = 'application'

    def test_func(self):  # User or admin only
        app = self.get_object()
        return app.applicant == self.request.user or self.request.user.is_superuser

# APPLY to JOB

class ApplicationUpdateView(LoginRequiredMixin, UpdateView):
    model = Application
    fields = ['status']  # Simple status update
    template_name = 'jobs/application_form.html'
    success_url = reverse_lazy('application_list')

    def test_func(self):  # Owner or admin only
        app = self.get_object()
        return app.job.company.owner == self.request.user or self.request.user.is_superuser

    def form_valid(self, form):
        messages.success(self.request, 'Application status updated.')
        return super().form_valid(form)

class ApplicationDeleteView(LoginRequiredMixin, DeleteView):
    model = Application
    template_name = 'jobs/application_confirm_delete.html'
    success_url = reverse_lazy('application_list')

    def test_func(self):  # Applicant or admin only
        app = self.get_object()
        return app.applicant == self.request.user or self.request.user.is_superuser

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Application withdrawn.')
        return super().delete(request, *args, **kwargs)








# Salary range Filter (Exclusive: > from aur < to) -----------------
        # from_salary = self.request.GET.get('from_salary')
        # to_salary = self.request.GET.get('to_salary')
        # salary_query = Q()
        
        # if from_salary:
        #     try:
        #         from_salary = float(from_salary)  # String to float convert
        #         salary_query &= Q(salary__gt=from_salary)
        #     except ValueError:
        #         pass  # Invalid number: ignore
        # if to_salary:
        #     try:
        #         to_salary = float(to_salary)
        #         salary_query &= Q(salary__lt=to_salary)
        #     except ValueError:
        #         pass  # Invalid: ignore    