import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Customer, Job, Product, ProjectManagement
from .forms_dashboard import ClientForm, ProjectForm
import json

# -------------------------
# Dashboard View
# -------------------------
def dashboard(request):
    clients = Customer.objects.all()
    jobs = Job.objects.select_related('client', 'product')
    client_form = ClientForm()

    if request.method == 'POST' and 'add_client' in request.POST:
        client_form = ClientForm(request.POST)
        if client_form.is_valid():
            client_form.save()
            messages.success(request, "Client added successfully!")
            return redirect('dashboard:dashboard')

    # Counts for charts
    pending_count = jobs.filter(status='Pending').count()
    in_progress_count = jobs.filter(status='In Progress').count()
    completed_count = jobs.filter(status='Completed').count()

    # Filtered jobs for Job Board
    pending_jobs = jobs.filter(status='Pending')[:3]
    in_progress_jobs = jobs.filter(status='In Progress')[:3]
    completed_jobs = jobs.filter(status='Completed')[:3]

    # Products chart data
    product_labels = [job.product.name for job in jobs]
    product_quantities = [job.quantity for job in jobs]

    context = {
        'clients': clients,
        'jobs': jobs,
        'client_form': client_form,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'completed_count': completed_count,
        'pending_jobs': pending_jobs,
        'in_progress_jobs': in_progress_jobs,
        'completed_jobs': completed_jobs,
        'product_labels': product_labels,
        'product_quantities': product_quantities,
    }
    return render(request, 'dashboard.html', context)


# -------------------------
# AJAX: Add Job
# -------------------------
@csrf_exempt
def add_job_ajax(request):
    if request.method == 'POST':
        # Collect submitted data
        client_name = request.POST.get('client_name')
        client_email = request.POST.get('client_email')
        client_phone = request.POST.get('client_phone')
        product_id = request.POST.get('product_id')
        quantity = request.POST.get('quantity', 1)
        description = request.POST.get('description')
        assigned_to = request.POST.get('assigned_to')
        status = request.POST.get('status', 'Pending')
        due_date = request.POST.get('due_date')

        # 1️⃣ Create client if not found
        client, created = Customer.objects.get_or_create(
            email=client_email,
            defaults={
                'company_name': client_name,
                'phone': client_phone or '',
                'address': '',
            }
        )

        if created:
            print(f"🟢 New client created: {client_name}")
        else:
            print(f"🟡 Existing client found: {client_name}")

        # 2️⃣ Get product
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({'error': 'Selected product does not exist'}, status=400)

        # 3️⃣ Link job to client and optionally reference previous jobs
        previous_jobs = Job.objects.filter(client=client)
        job = Job.objects.create(
            client=client,
            product=product,
            quantity=quantity,
            description=description,
            assigned_to=assigned_to,
            status=status,
            due_date=datetime.strptime(due_date, "%Y-%m-%d").date() if due_date else None,
        )

        # If the client has any past jobs, record history info (for reference)
        if previous_jobs.exists():
            job.reference_note = f"Linked to {previous_jobs.count()} previous job(s) for {client.company_name}"
            job.save()

        # 4️⃣ Return success response
        return JsonResponse({
            'success': True,
            'job_id': job.id,
            'client': client.company_name,
            'product': product.name,
            'status': job.status,
            'assigned_to': job.assigned_to,
            'order_date': job.order_date.strftime('%Y-%m-%d'),
            'due_date': job.due_date.strftime('%Y-%m-%d') if job.due_date else '',
            'history_linked': previous_jobs.count(),
        })

    return JsonResponse({'error': 'Invalid request method'}, status=405)
# -------------------------
# AJAX: Update Job
@csrf_exempt
def update_job(request):
    if request.method == 'POST':
        try:
            job_id = request.POST.get('id')
            job = Job.objects.get(id=job_id)

            job.assigned_to = request.POST.get('person_in_charge')
            job.status = request.POST.get('status')
            job.due_date = request.POST.get('due_date')
            job.save()

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Customer, Job, Product
from django.utils import timezone

def view_client(request, client_id):
    client = get_object_or_404(Customer, id=client_id)
    jobs = Job.objects.filter(client=client).select_related('product')
    products = Product.objects.filter(is_active=True)

    if request.method == 'POST':
        product_name = request.POST.get('product')
        quantity = request.POST.get('quantity')
        person_in_charge = request.POST.get('person_in_charge')
        status = request.POST.get('status')
        order_date = request.POST.get('order_date')
        due_date = request.POST.get('due_date')

        # Validate product
        product = Product.objects.filter(name__iexact=product_name).first()
        if not product:
            messages.error(request, "Product not found. Please ensure it's added to the database.")
        else:
            Job.objects.create(
    client=client,
    product=product,
    quantity=quantity,
    assigned_to=person_in_charge,
    status=status,
    order_date=order_date,
    due_date=due_date
)

            messages.success(request, "New job added successfully!")

        return redirect('dashboard:view_client', client_id=client.id)

    return render(request, 'view_client.html', {
        'client': client,
        'jobs': jobs,
        'products': products
    })


# dashboard/views.py (add these imports at top if not present)
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404
from django.db.models import Max
from .models import Job, Quote, CommunicationLog
from .forms_quote import QuoteCreateForm, QuoteOverrideForm
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Helpers
def _next_quote_version(job):
    last = Quote.objects.filter(job=job).aggregate(Max('version'))['version__max'] or 0
    return (last or 0) + 1

# Create initial quote (can be called when job is created or manually)
@login_required
def create_initial_quote(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    # compute sensible defaults
    version = _next_quote_version(job)
    # Example base cost: derive from product.base_price * qty
    base_cost = job.product.base_price * job.quantity if job.product and job.quantity else 0
    est_vendor = job.estimated_vendor_price or base_cost  # use job vendor or base cost
    selling_price = est_vendor * 1.30  # default markup 30% (customize)

    quote = Quote.objects.create(
        job=job,
        version=version,
        base_cost=base_cost,
        estimated_vendor_price=est_vendor,
        selling_price=selling_price,
        notes="Initial auto-generated quote",
        created_by=request.user,
        auto_created=True
    )
    # link job.estimated_vendor_price if it was missing
    if not job.estimated_vendor_price:
        job.estimated_vendor_price = est_vendor
        job.save(update_fields=['estimated_vendor_price'])

    return redirect('dashboard:view_job', job_id=job.id)  # you may have a job view; adapt accordingly


# Show quote detail & versions for a job


# Create a new quote version manually (from form)
@login_required
def create_quote_version(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = QuoteCreateForm(request.POST)
        if form.is_valid():
            version = _next_quote_version(job)
            q = form.save(commit=False)
            q.job = job
            q.version = version
            q.created_by = request.user
            q.auto_created = False
            q.save()
            # optional communication log entry if notes provided
            if q.notes:
                CommunicationLog.objects.create(quote=q, message=q.notes, created_by=request.user)
            # ensure job vendor price locked
            if not job.estimated_vendor_price and q.estimated_vendor_price:
                job.estimated_vendor_price = q.estimated_vendor_price
                job.save(update_fields=['estimated_vendor_price'])
            messages.success(request, f"Quote V{version}.0 created")
            return redirect('dashboard:job_quotes', job_id=job.id)
        else:
            messages.error(request, "Invalid quote data")
    return redirect('dashboard:job_quotes', job_id=job.id)


# Override selling price (requires note) — creates new version and logs communication
@login_required
@user_passes_test(lambda u: u.is_staff)  # change this to your permission scheme
def override_quote_price(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = QuoteOverrideForm(request.POST)
        if form.is_valid():
            selling_price = form.cleaned_data['selling_price']
            notes = form.cleaned_data['notes']

            version = _next_quote_version(job)
            q = Quote.objects.create(
                job=job,
                version=version,
                base_cost=job.product.base_price * job.quantity if job.product else 0,
                estimated_vendor_price=job.estimated_vendor_price,
                selling_price=selling_price,
                notes=notes,
                created_by=request.user,
                auto_created=False
            )
            # communication log required
            CommunicationLog.objects.create(
                quote=q,
                message=f"Manual override: {notes}",
                created_by=request.user
            )

            messages.success(request, f"Created Quote V{version}.0 and logged the reason.")
            return redirect('dashboard:job_quotes', job_id=job.id)
        else:
            messages.error(request, "Override requires a new selling price and notes (reason).")
    return redirect('dashboard:job_quotes', job_id=job.id)


# Minimal JSON endpoint to create an override (AJAX)
@login_required
@user_passes_test(lambda u: u.is_staff)
@csrf_exempt
def override_quote_ajax(request):
    if request.method == 'POST':
        try:
            job_id = request.POST.get('job_id')
            selling_price = request.POST.get('selling_price')
            notes = request.POST.get('notes') or ''
            if not selling_price or not notes:
                return JsonResponse({'success': False, 'error': 'selling_price and notes are required.'})
            job = Job.objects.get(id=job_id)
            version = _next_quote_version(job)
            q = Quote.objects.create(
                job=job,
                version=version,
                base_cost=job.product.base_price * job.quantity if job.product else 0,
                estimated_vendor_price=job.estimated_vendor_price,
                selling_price=selling_price,
                notes=notes,
                created_by=request.user,
                auto_created=False
            )
            CommunicationLog.objects.create(quote=q, message=notes, created_by=request.user)
            return JsonResponse({'success': True, 'version': version})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid method'})

from django.shortcuts import render, get_object_or_404
from .models import Job, Quote

def quotes_overview(request):
    """Displays all quotes in the system with job and client info"""
    quotes = Quote.objects.select_related('job', 'job__client').order_by('-created_at')
    return render(request, 'quotes_overview.html', {'quotes': quotes})


# dashboard/views_quote.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Max
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Job, Quote, CommunicationLog
from .forms_quote import QuoteCreateForm, QuoteOverrideForm, CommunicationForm
from django.utils import timezone

def _next_quote_version(job):
    last = Quote.objects.filter(job=job).aggregate(Max('version'))['version__max'] or 0
    return (last or 0) + 1

@login_required
def create_initial_quote(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    version = _next_quote_version(job)
    base_cost = (job.product.base_price * job.quantity) if job.product and job.quantity else 0
    est_vendor = job.estimated_vendor_price or base_cost
    selling_price = est_vendor * 1.30  # default markup (30%) — adjust if needed

    q = Quote.objects.create(
        job=job,
        version=version,
        base_cost=base_cost,
        estimated_vendor_price=est_vendor,
        selling_price=selling_price,
        notes="Initial auto-generated quote",
        created_by=request.user,
        auto_created=True
    )
    # lock job vendor price if missing
    if not job.estimated_vendor_price:
        job.estimated_vendor_price = est_vendor
        job.save(update_fields=['estimated_vendor_price'])
    messages.success(request, f"Created initial Quote V{version} for Job {job.id}")
    return redirect('dashboard:job_quotes', job_id=job.id)

@login_required
def job_quotes(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    quotes = job.quotes.order_by('-version')
    create_form = QuoteCreateForm()
    override_form = QuoteOverrideForm()
    comm_form = CommunicationForm()
    context = {
        'job': job,
        'quotes': quotes,
        'create_form': create_form,
        'override_form': override_form,
        'comm_form': comm_form,
    }
    return render(request, 'job_quotes.html', context)

@login_required
def create_quote_version(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = QuoteCreateForm(request.POST)
        if form.is_valid():
            version = _next_quote_version(job)
            q = form.save(commit=False)
            q.job = job
            q.version = version
            q.created_by = request.user
            q.auto_created = False
            q.save()
            # log communication if notes exist
            if q.notes:
                CommunicationLog.objects.create(job=job, quote=q, message=q.notes, created_by=request.user)
            # ensure job vendor price exists
            if not job.estimated_vendor_price and q.estimated_vendor_price:
                job.estimated_vendor_price = q.estimated_vendor_price
                job.save(update_fields=['estimated_vendor_price'])
            messages.success(request, f"Quote V{version} created")
            return redirect('dashboard:job_quotes', job_id=job.id)
        else:
            messages.error(request, "Invalid quote data")
    return redirect('dashboard:job_quotes', job_id=job.id)

@login_required
@user_passes_test(lambda u: u.is_staff)
def override_quote_price(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = QuoteOverrideForm(request.POST)
        if form.is_valid():
            selling_price = form.cleaned_data['selling_price']
            notes = form.cleaned_data['notes']
            version = _next_quote_version(job)
            q = Quote.objects.create(
                job=job,
                version=version,
                base_cost=job.product.base_price * job.quantity if job.product else 0,
                estimated_vendor_price=job.estimated_vendor_price or 0,
                selling_price=selling_price,
                notes=notes,
                created_by=request.user,
                auto_created=False
            )
            CommunicationLog.objects.create(quote=q, job=job, message=f"Manual override: {notes}", created_by=request.user)
            messages.success(request, f"Override created as Quote V{version}")
            return redirect('dashboard:job_quotes', job_id=job.id)
        else:
            messages.error(request, "Override requires selling price and notes")
    return redirect('dashboard:job_quotes', job_id=job.id)


# Minimal AJAX endpoint (optional)
@login_required
@user_passes_test(lambda u: u.is_staff)
@csrf_exempt
def override_quote_ajax(request):
    if request.method == 'POST':
        job_id = request.POST.get('job_id')
        selling_price = request.POST.get('selling_price')
        notes = request.POST.get('notes', '')
        if not selling_price or not notes:
            return JsonResponse({'success': False, 'error': 'selling_price and notes required'})
        job = get_object_or_404(Job, id=job_id)
        version = _next_quote_version(job)
        q = Quote.objects.create(
            job=job,
            version=version,
            base_cost=job.product.base_price * job.quantity if job.product else 0,
            estimated_vendor_price=job.estimated_vendor_price or 0,
            selling_price=selling_price,
            notes=notes,
            created_by=request.user,
            auto_created=False
        )
        CommunicationLog.objects.create(quote=q, job=job, message=notes, created_by=request.user)
        return JsonResponse({'success': True, 'version': version})
    return JsonResponse({'success': False, 'error': 'Invalid method'})

# dashboard/views_preproduction.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Job, DesignArtwork, SampleRequest, ProofApproval
from .forms_preproduction import ArtworkForm, SampleRequestForm, ProofApprovalForm
from django.utils import timezone

@login_required
def job_preproduction(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    artworks = job.artworks.order_by('-uploaded_at')
    samples = job.samples.order_by('-created_at')
    proof = getattr(job, 'proof', None)

    art_form = ArtworkForm()
    sample_form = SampleRequestForm()
    proof_form = ProofApprovalForm()

    context = {
        'job': job,
        'artworks': artworks,
        'samples': samples,
        'proof': proof,
        'art_form': art_form,
        'sample_form': sample_form,
        'proof_form': proof_form,
    }
    return render(request, 'job_preproduction.html', context)

@login_required
def upload_artwork(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = ArtworkForm(request.POST, request.FILES)
        if form.is_valid():
            art = form.save(commit=False)
            art.job = job
            art.uploaded_by = request.user
            art.save()
            messages.success(request, "Artwork uploaded")
        else:
            messages.error(request, "Artwork upload failed")
    return redirect('dashboard:job_preproduction', job_id=job.id)

@login_required
def request_sample(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = SampleRequestForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.job = job
            s.requested_by = request.user
            s.save()
            messages.success(request, "Sample request created")
        else:
            messages.error(request, "Invalid sample request")
    return redirect('dashboard:job_preproduction', job_id=job.id)

@login_required
def approve_proof(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = ProofApprovalForm(request.POST, request.FILES)
        if form.is_valid():
            proof, created = ProofApproval.objects.get_or_create(job=job)
            proof.proof_file = form.cleaned_data.get('proof_file') or proof.proof_file
            proof.notes = form.cleaned_data.get('notes')
            # manually approve if checkbox or form used — here we treat upload as not auto-approval
            proof.client_approved = True
            proof.approved_by = request.user
            proof.approved_at = timezone.now()
            proof.save()
            # set job finalization
            job.status = 'Client Approved (V-Final)'
            # pick latest quote as final if available
            last_quote = job.quotes.order_by('-version').first()
            if last_quote:
                job.final_quote = last_quote
            job.save(update_fields=['status', 'final_quote'])
            messages.success(request, "Proof approved and job marked 'Client Approved (V-Final)'")
        else:
            messages.error(request, "Invalid proof data")
    return redirect('dashboard:job_preproduction', job_id=job.id)

@login_required
@user_passes_test(lambda u: u.is_staff)
def production_handoff(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if job.status == 'Client Approved (V-Final)':
        job.status = 'Ready for Sourcing'
        job.save(update_fields=['status'])
        messages.success(request, "Job marked Ready for Sourcing — production notified.")
    else:
        messages.error(request, "Job must be client-approved first.")
    return redirect('dashboard:job_preproduction', job_id=job.id)


from .models import Customer
from .forms_dashboard import ClientForm

def clients_page(request):
    search_query = request.GET.get("search", "")
    clients = Customer.objects.all()

    if search_query:
        clients = clients.filter(company_name__icontains=search_query) | clients.filter(email__icontains=search_query)

    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:clients_page")
    else:
        form = ClientForm()

    return render(request, "clients.html", {
        "clients": clients,
        "client_form": form,
    })


def jobs_page(request):
    jobs = Job.objects.all()
    return render(request, 'jobs.html', {'jobs': jobs})


