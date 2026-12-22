from django.shortcuts import render
from jobs.models import Job, FreelancerProfile

# Create your views here.
def homeView(request):
    jobs = Job.objects.filter(is_active=True).select_related('company').order_by('-posted_date')
    top_freelancers = (
        FreelancerProfile.objects.select_related('profile', 'profile__user')
        .order_by('-rating', '-completed_projects', '-updated_at')[:4]
    )
    return render(request, 'home/base.html', {
        'jobs': jobs,
        'job_choices': Job.JOB_TYPES,
        'top_freelancers': top_freelancers,
    })
def contactView(request):
    return render(request, 'home/contact.html')

def custom_404_view(request, exception=None):
    missing_path = request.GET.get('path') or request.path
    return render(request, '404.html', {'missing_path': missing_path}, status=404)
