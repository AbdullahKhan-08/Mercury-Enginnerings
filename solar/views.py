import openpyxl
from django.shortcuts import render
from django.db import models
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Project, ProjectCost
from django.shortcuts import render, redirect, get_object_or_404
from .forms import ClientForm
from .models import Project, ProjectCost, Client, Salesperson
from .forms import ClientForm, SalespersonForm
from .choices import ProjectStatusChoices, PaymentStatusChoices
from .forms import ClientForm, SalespersonForm, ProjectForm, ProjectCostForm
from django.http import HttpResponse
from .utils.excel_import import import_projects_from_excel
from django.http import HttpResponse, FileResponse
from django.conf import settings
from pathlib import Path
from .utils.excel_export import generate_full_backup_csv, generate_ledger_csv, save_backup_file, list_backup_files
from django.db.models import Q
from django.urls import reverse
from django.http import JsonResponse
# Create your views here.

@login_required
def dashboard(request):
    projects = Project.objects.select_related('client', 'cost').all()
    total_revenue = sum(p.total_project_cost or 0 for p in projects)
    total_expense = sum(p.cost.total_cost if hasattr(p, 'cost') else 0 for p in projects)
    total_profit = total_revenue - total_expense

    context = {
        'active': 'dashboard',
        'total_revenue': total_revenue,
        'total_expense': total_expense,
        'total_profit': total_profit,
        'active_count': projects.count(),
        'recent_projects': projects.order_by('-created_at')[:10],
        'client_form': ClientForm(),
        'salesperson_form': SalespersonForm(),
    }
    return render(request, 'solar/dashboard.html', context)

@login_required
def client_list(request):
    q = request.GET.get('q', '')
    clients = Client.objects.select_related('salesperson').all()
    if q:
        clients = clients.filter(Q(name__icontains=q) | Q(location__icontains=q))
    return render(request, 'solar/clients_list.html', {
        'active': 'clients',
        'clients': clients,
        'form': ClientForm(),
        'salespersons': Salesperson.objects.all(),
    })

@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data.get('name')
            existing = Client.objects.filter(name__iexact=name).first() if name else None
            if not existing:
                form.save()
    return redirect(request.POST.get('next') or reverse('solar:client_list'))


@login_required
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
    return redirect('solar:client_list')


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        client.delete()
    return redirect('solar:client_list')



@login_required
def salesperson_list(request):
    q = request.GET.get('q', '')
    salespersons = Salesperson.objects.annotate(client_count=models.Count('clients')).all()
    if q:
        salespersons = salespersons.filter(Q(name__icontains=q) | Q(email__icontains=q))
    return render(request, 'solar/salespersons_list.html', {
        'active': 'salespersons',
        'salespersons': salespersons,
        'form': SalespersonForm(),
    })


@login_required
def salesperson_create(request):
    if request.method == 'POST':
        form = SalespersonForm(request.POST)
        if form.is_valid():
            form.save()
    return redirect(request.POST.get('next') or reverse('solar:salesperson_list'))


@login_required
def salesperson_update(request, pk):
    sp = get_object_or_404(Salesperson, pk=pk)
    if request.method == 'POST':
        form = SalespersonForm(request.POST, instance=sp)
        if form.is_valid():
            form.save()
    return redirect('solar:salesperson_list')


@login_required
def salesperson_delete(request, pk):
    sp = get_object_or_404(Salesperson, pk=pk)
    if request.method == 'POST':
        sp.delete()
    return redirect('solar:salesperson_list')
@login_required
def project_list(request):
    projects = Project.objects.select_related('client', 'client__salesperson', 'cost').all()

    status = request.GET.get('status', '')
    payment_status = request.GET.get('payment_status', '')
    salesperson_id = request.GET.get('salesperson', '')
    q = request.GET.get('q', '')

    if status:
        projects = projects.filter(status=status)
    if payment_status:
        projects = projects.filter(payment_status=payment_status)
    if salesperson_id:
        projects = projects.filter(client__salesperson_id=salesperson_id)
    if q:
        projects = projects.filter(client__name__icontains=q)

    return render(request, 'solar/projects_list.html', {
        'active': 'projects',
        'projects': projects,
        'project_form': ProjectForm(),
        'cost_form': ProjectCostForm(),
        'salespersons': Salesperson.objects.all(),
        'status_choices': ProjectStatusChoices.choices,
        'payment_choices': PaymentStatusChoices.choices,
        'selected_status': status,
        'selected_payment': payment_status,
        'selected_salesperson': salesperson_id,
    })


@login_required
def project_create(request):
    if request.method == 'POST':
        pform = ProjectForm(request.POST)
        cform = ProjectCostForm(request.POST)
        if pform.is_valid() and cform.is_valid():
            project = pform.save()
            cost = cform.save(commit=False)
            cost.project = project
            cost.save()

            salesperson_quick = request.POST.get('salesperson_quick')
            if salesperson_quick and project.client:
                project.client.salesperson_id = salesperson_quick
                project.client.save()

    return redirect('solar:project_list')


@login_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    cost, _ = ProjectCost.objects.get_or_create(project=project)
    if request.method == 'POST':
        pform = ProjectForm(request.POST, instance=project)
        cform = ProjectCostForm(request.POST, instance=cost)
        if pform.is_valid() and cform.is_valid():
            pform.save()
            cform.save()

            salesperson_quick = request.POST.get('salesperson_quick')
            if salesperson_quick and project.client:
                project.client.salesperson_id = salesperson_quick
                project.client.save()

    return redirect('solar:project_list')


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        project.delete()
    return redirect('solar:project_list')
@login_required
def import_excel(request):
    results = None
    success_count = fail_count = 0

    if request.method == 'POST' and request.FILES.get('excel_file'):
        file = request.FILES['excel_file']
        try:
            results, success_count, fail_count = import_projects_from_excel(file)
        except Exception as e:
            results = [{"row": "-", "client": "-", "success": False, "message": f"Could not read file: {e}"}]
            fail_count = 1

    return render(request, 'solar/import_excel.html', {
        'active': 'import',
        'results': results,
        'success_count': success_count,
        'fail_count': fail_count,
    })


@login_required
def download_template(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Template"
    headers = [
        "Client Name", "Location", "Contact Number", "Salesperson",
        "Panels", "Structure", "Electrical", "Labor", "Transportation",
        "Net Metering", "Battery", "Inverter", "Total Project Cost",
    ]
    ws.append(headers)
    ws.append(["Ali Traders", "Karachi", "923001234567", "Hassan Raza",
               400000, 80000, 60000, 90000, 20000, 30000, 50000, 40000, 1000000])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="project_import_template.xlsx"'
    wb.save(response)
    return response

@login_required
def backups(request):
    return render(request, 'solar/backups.html', {
        'active': 'backups',
        'backup_files': list_backup_files(),
        'clients': Client.objects.all(),
    })


@login_required
def full_backup_download(request):
    content = generate_full_backup_csv()
    save_backup_file(content, prefix="backup")
    response = HttpResponse(content, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="mercury_full_backup.csv"'
    return response


@login_required
def ledger_export(request):
    start_date = request.GET.get('start_date') or None
    end_date = request.GET.get('end_date') or None
    client_id = request.GET.get('client') or None

    content = generate_ledger_csv(start_date, end_date, client_id)
    save_backup_file(content, prefix="ledger_export")
    response = HttpResponse(content, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="ledger_export.csv"'
    return response


@login_required
def download_backup_file(request, filename):
    filepath = Path(settings.BACKUP_DIR) / filename
    if '..' in filename or not filepath.exists():
        return HttpResponse("File not found", status=404)
    return FileResponse(open(filepath, 'rb'), as_attachment=True, filename=filename)

@login_required
def salesperson_quick_create(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            sp = Salesperson.objects.create(name=name)
            return JsonResponse({'id': sp.id, 'name': sp.name})
    return JsonResponse({'error': 'Name required'}, status=400)
