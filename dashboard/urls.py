from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add-job-ajax/', views.add_job_ajax, name='add_job_ajax'),
    path('update-job/', views.update_job, name='update_job'),
    path('client/<int:client_id>/', views.view_client, name='view_client'),
    path('clients/', views.clients_page, name='clients_page'),
    path('jobs/', views.jobs_page, name='jobs_page'),
    path('job/<int:job_id>/quotes/', views.job_quotes, name='job_quotes'),
    path('job/<int:job_id>/create-quote/', views.create_quote_version, name='create_quote_version'),
    path('job/<int:job_id>/override-quote/', views.override_quote_price, name='override_quote_price'),
    path('ajax/override-quote/', views.override_quote_ajax, name='override_quote_ajax'),
    path('quotes/', views.quotes_overview, name='quotes_overview'),
    path('job/<int:job_id>/quotes/', views.job_quotes, name='job_quotes'),
    path('job/<int:job_id>/create_quote_version/', views.create_quote_version, name='create_quote_version'),
    path('job/<int:job_id>/override_quote_price/', views.override_quote_price, name='override_quote_price'),
    path('job/<int:job_id>/quotes/', views.job_quotes, name='job_quotes'),
    path('job/<int:job_id>/quotes/create/', views.create_quote_version, name='create_quote_version'),
    path('job/<int:job_id>/quotes/override/', views.override_quote_price, name='override_quote_price'),
    path('job/<int:job_id>/quotes/override-ajax/', views.override_quote_ajax, name='override_quote_ajax'),
    path('job/<int:job_id>/quotes/create-initial/', views.create_initial_quote, name='create_initial_quote'),

    # Pre-production
    path('job/<int:job_id>/preproduction/', views.job_preproduction, name='job_preproduction'),
    path('job/<int:job_id>/preproduction/upload-artwork/', views.upload_artwork, name='upload_artwork'),
    path('job/<int:job_id>/preproduction/request-sample/', views.request_sample, name='request_sample'),
    path('job/<int:job_id>/preproduction/approve-proof/', views.approve_proof, name='approve_proof'),
    path('job/<int:job_id>/preproduction/hand-off/', views.production_handoff, name='production_handoff'),



    
]