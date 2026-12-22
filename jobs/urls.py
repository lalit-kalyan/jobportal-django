from jobs.views import (
    JobCreateView, UserCompaniesView, JobListView, JobDetailView,
    apply_to_job, complete_profile, edit_profile, profileDetail,
    FreelancerListView, freelancer_detail, edit_freelancer_profile,
)
from django.urls import path


urlpatterns = [
    #! JOB ----------------------------------------------
    path('all/', JobListView.as_view(), name='job_list'),
    path('create/', JobCreateView.as_view(), name='job_create'),
    path('details/<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    path('apply/<int:pk>/' , apply_to_job , name='apply_to_job'),
    
    #! Company ------------------------------------------
    
    #! PROFILE ------------------------------------------
    path('complete-profile/', complete_profile, name='complete_profile'),
    path('profile/edit/', edit_profile, name='profile_edit'),
    path('profile/<int:pk>/', profileDetail, name='profile_detail'),

    #! FREELANCER PROFILE -------------------------------
    path('freelancers/', FreelancerListView.as_view(), name='freelancer_list'),
    path('freelancer/edit/', edit_freelancer_profile, name='freelancer_profile_edit'),
    path('freelancer/<int:pk>/', freelancer_detail, name='freelancer_detail'),
]





















# #! Company URLs
#     path('companies/', views.CompanyListView.as_view(), name='company_list'),
#     path('companies/<int:pk>/', views.CompanyDetailView.as_view(), name='company_detail'),
#     path('companies/new/', views.CompanyCreateView.as_view(), name='company_create'),
#     path('companies/<int:pk>/update/', views.CompanyUpdateView.as_view(), name='company_update'),
#     path('companies/<int:pk>/delete/', views.CompanyDeleteView.as_view(), name='company_delete'),


# #! Job URLs
#     
#     path('jobs/<int:pk>/', views.JobDetailView.as_view(), name='job_detail'),
#     path('jobs/new/', views.JobCreateView.as_view(), name='job_create'),
#     path('jobs/<int:pk>/update/', views.JobUpdateView.as_view(), name='job_update'),
#     path('jobs/<int:pk>/delete/', views.JobDeleteView.as_view(), name='job_delete'),
#     path('jobs/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),