# dashboard/models.py
from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal

# ----------------------------
# CATEGORY AND PRODUCT MODELS
# ----------------------------
class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=255, blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    price_text = models.CharField(max_length=50, help_text="e.g., 'From KES 500'", blank=True)
    main_image = models.ImageField(upload_to='products/', blank=True, null=True)
    image_alt_text = models.CharField(max_length=200, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    review_count = models.IntegerField(default=0)
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-is_popular', '-rating', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductOption(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='options')
    name = models.CharField(max_length=100)
    additional_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    is_default = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.product.name} - {self.name}"


# ----------------------------
# CUSTOMER (CRM) MODEL
# ----------------------------


class Customer(models.Model):
    company_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    # NEW FIELDS (added for Step 1.1 features)
    preferred_channel = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Preferred communication channel (e.g. Email, Phone, WhatsApp)"
    )
    uploaded_at = models.DateTimeField(
        default=timezone.now,
        help_text="Date when client was first logged into the system"
    )

    def __str__(self):
        return self.company_name




# ----------------------------
# JOB / ORDER MODEL
# ----------------------------
class Job(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Client Approved (V-Final)', 'Client Approved (V-Final)'),
        ('Ready for Sourcing', 'Ready for Sourcing'),
    ]
    PRIORITY_CHOICES = [
        ('High', 'High'),
        ('Medium', 'Medium'),
        ('Low', 'Low'),
    ]

    client = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='jobs')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True, null=True)
    # person in charge / assigned user
    assigned_to = models.CharField(max_length=150, blank=True, null=True)
    status = models.CharField(max_length=40, choices=STATUS_CHOICES, default='Pending')
    

    # costing / negotiation fields
    order_date = models.DateField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    estimated_vendor_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # final quote link (once client approves final selling price)
    final_quote = models.ForeignKey('Quote', null=True, blank=True, on_delete=models.SET_NULL, related_name='final_for_jobs')

    # small reference note for history linking
    reference_note = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Job {self.id} - {self.client.company_name or self.client.email}"


# ----------------------------
# QUOTE & COMMUNICATION MODELS
# ----------------------------
class Quote(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='quotes')
    version = models.PositiveIntegerField(default=1)
    base_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    estimated_vendor_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    auto_created = models.BooleanField(default=False)  # set True for automatically generated quotes

    class Meta:
        ordering = ['-job', '-version']
        unique_together = ('job', 'version')

    def __str__(self):
        return f"Quote V{self.version} - Job {self.job.id}"


class CommunicationLog(models.Model):
    # Link to a Quote optionally (a communication can be about a quote) and/or Job
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='communications', null=True, blank=True)
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='communications', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comm for Job {self.job.id if self.job else 'N/A'} - {self.created_at}"


# ----------------------------
# PRE-PRODUCTION MODELS
# ----------------------------
class DesignArtwork(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='artworks')
    version = models.PositiveIntegerField(default=1)
    file = models.FileField(upload_to='artworks/')
    status = models.CharField(max_length=50, choices=[
        ('Draft', 'Draft'),
        ('Awaiting Feedback', 'Awaiting Feedback'),
        ('Final', 'Final'),
    ], default='Draft')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.job} - Artwork v{self.version}"


class SampleRequest(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='samples')
    sample_required = models.BooleanField(default=False)
    sample_sent = models.BooleanField(default=False)
    description = models.TextField(blank=True, null=True)
    sample_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    client_signed_off = models.BooleanField(default=False)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Sample for Job {self.job.id}"


class ProofApproval(models.Model):
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='proof')
    proof_file = models.FileField(upload_to='proofs/', blank=True, null=True)
    client_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approvals')
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Proof approval for Job {self.job.id}"




# ----------------------------
# PROJECT MANAGEMENT MODEL
# ----------------------------
class ProjectManagement(models.Model):
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='project', null=True, blank=True)
    project_name = models.CharField(max_length=200)
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=50, default='Pending')
    assigned_to = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.project_name



# ----------------------------
# MOCKUP APPROVAL MODEL
# ----------------------------

class Mockup(models.Model):
    project = models.ForeignKey(ProjectManagement, on_delete=models.CASCADE, related_name='mockups')
    mockup_file = models.FileField(upload_to='mockups/')
    comments = models.TextField(blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    approved_at = models.DateTimeField(null=True, blank=True)
    sent_to_client_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mockup for {self.project.project_name}"


# ----------------------------
# TASK ASSIGNMENT MODEL
# ----------------------------

class Task(models.Model):
    STATUS_CHOICES = [
        ('Not Started', 'Not Started'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    project = models.ForeignKey(ProjectManagement, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    assigned_to = models.CharField(max_length=100)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Not Started')
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.title} - {self.status}"
