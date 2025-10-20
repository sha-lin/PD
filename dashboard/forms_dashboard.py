# forms_dashboard.py

from django import forms
from .models import Customer, Job, ProjectManagement

class ClientForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['company_name', 'email', 'phone', 'address', 'preferred_channel']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter company name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter location'}),
            'preferred_channel': forms.Select(attrs={'class': 'form-control', 'placeholder': 'Select preferred channel'}),
        }

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['client', 'product', 'description', 'assigned_to', 'status', 'due_date']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = ProjectManagement
        fields = ['job', 'project_name', 'budget', 'assigned_to', 'status']
