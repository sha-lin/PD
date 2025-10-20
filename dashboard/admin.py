from django.contrib import admin
from .models import (
    Category, Product, Customer, Job, ProjectManagement,
    Mockup, Task, Quote, CommunicationLog,
    DesignArtwork, SampleRequest, ProofApproval
)

# ----------------------------
# CATEGORY ADMIN
# ----------------------------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'order', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('order', 'name')


# ----------------------------
# PRODUCT ADMIN
# ----------------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_price', 'rating', 'is_popular', 'is_active')
    list_filter = ('is_popular', 'is_active', 'category')
    search_fields = ('name', 'description', 'short_description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_popular', 'is_active')
    ordering = ('category', 'name')


# ----------------------------
# CUSTOMER ADMIN
# ----------------------------
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'email', 'phone', 'preferred_channel', 'uploaded_at')
    search_fields = ('company_name', 'email', 'phone')
    ordering = ('-uploaded_at',)


# ----------------------------
# JOB ADMIN
# ----------------------------
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('client', 'product', 'quantity', 'assigned_to', 'status', 'due_date', 'order_date')
    list_filter = ('status',)
    search_fields = ('client__company_name', 'product__name')
    ordering = ('-order_date',)


# ----------------------------
# PROJECT MANAGEMENT ADMIN
# ----------------------------
@admin.register(ProjectManagement)
class ProjectManagementAdmin(admin.ModelAdmin):
    list_display = ('project_name', 'job', 'budget', 'status', 'assigned_to', 'created_at')
    list_filter = ('status',)
    ordering = ('-created_at',)


# ----------------------------
# MOCKUP ADMIN
# ----------------------------
@admin.register(Mockup)
class MockupAdmin(admin.ModelAdmin):
    list_display = ('project', 'is_approved', 'sent_to_client_at', 'approved_at')
    list_filter = ('is_approved',)
    ordering = ('-sent_to_client_at',)


# ----------------------------
# TASK ADMIN
# ----------------------------
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "assigned_to", "status", "due_date", "created_at")
    list_filter = ("status",)
    list_editable = ("status",)
    ordering = ("-created_at",)


# ----------------------------
# QUOTE ADMIN
# ----------------------------
@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ('job', 'version', 'base_cost', 'estimated_vendor_price', 'selling_price', 'created_at', 'created_by')
    search_fields = ('job__client__company_name', 'job__product__name')
    ordering = ('-created_at',)


# ----------------------------
# COMMUNICATION LOG ADMIN
# ----------------------------
@admin.register(CommunicationLog)
class CommunicationLogAdmin(admin.ModelAdmin):
    list_display = ('quote', 'job', 'message', 'created_by', 'created_at')
    search_fields = ('message', 'created_by__username', 'job__client__company_name')
    ordering = ('-created_at',)


# ----------------------------
# PREPRODUCTION MODELS ADMIN
# ----------------------------
@admin.register(DesignArtwork)
class DesignArtworkAdmin(admin.ModelAdmin):
    list_display = ('job', 'file', 'uploaded_by', 'uploaded_at')
    search_fields = ('job__client__company_name',)
    ordering = ('-uploaded_at',)


@admin.register(SampleRequest)
class SampleRequestAdmin(admin.ModelAdmin):
    list_display = ('job', 'requested_by', 'description', 'created_at')
    ordering = ('-created_at',)


@admin.register(ProofApproval)
class ProofApprovalAdmin(admin.ModelAdmin):
    list_display = ('job', 'client_approved', 'approved_by', 'approved_at')
    list_filter = ('client_approved',)
    ordering = ('-approved_at',)






