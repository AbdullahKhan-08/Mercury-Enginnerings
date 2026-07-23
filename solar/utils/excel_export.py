import csv
import io
from pathlib import Path
from datetime import datetime
from django.conf import settings
from ..models import Client, Salesperson, Project


def generate_full_backup_csv():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["--- SALESPERSONS ---"])
    writer.writerow(["ID", "Name", "Contact", "Email", "Status"])
    for sp in Salesperson.objects.all():
        writer.writerow([sp.id, sp.name, sp.contact_number, sp.email, sp.status])

    writer.writerow([])
    writer.writerow(["--- CLIENTS ---"])
    writer.writerow(["ID", "Name", "Location", "Contact", "Salesperson"])
    for c in Client.objects.select_related('salesperson').all():
        writer.writerow([c.id, c.name, c.location, c.contact_number, c.salesperson.name if c.salesperson else ""])

    writer.writerow([])
    writer.writerow(["--- PROJECTS ---"])
    writer.writerow([
        "ID", "Client", "Status", "Payment Status", "Project Type",
        "Panels", "Structure", "Electrical", "Labor", "Transportation",
        "Net Metering", "Battery", "Inverter", "Total Cost",
        "Total Project Cost", "Profit", "Created At",
    ])
    for p in Project.objects.select_related('client', 'cost').all():
        cost = getattr(p, 'cost', None)
        writer.writerow([
            p.id, p.client.name if p.client else "", p.status, p.payment_status, p.project_type,
            cost.panels if cost else 0, cost.structure if cost else 0, cost.electrical if cost else 0,
            cost.labor if cost else 0, cost.transportation if cost else 0, cost.net_metering if cost else 0,
            cost.battery if cost else 0, cost.inverter if cost else 0,
            cost.total_cost if cost else 0, p.total_project_cost,
            cost.profit if cost else "", p.created_at,
        ])

    return output.getvalue()


def generate_ledger_csv(start_date=None, end_date=None, client_id=None):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Client", "Salesperson", "Status", "Payment Status", "Total Cost", "Total Project Cost", "Profit"])

    projects = Project.objects.select_related('client', 'client__salesperson', 'cost').all()
    if start_date:
        projects = projects.filter(created_at__date__gte=start_date)
    if end_date:
        projects = projects.filter(created_at__date__lte=end_date)
    if client_id:
        projects = projects.filter(client_id=client_id)

    for p in projects:
        cost = getattr(p, 'cost', None)
        writer.writerow([
            p.created_at.strftime("%Y-%m-%d") if p.created_at else "",
            p.client.name if p.client else "",
            p.client.salesperson.name if p.client and p.client.salesperson else "",
            p.get_status_display(),
            p.get_payment_status_display(),
            cost.total_cost if cost else 0,
            p.total_project_cost,
            cost.profit if cost else "",
        ])

    return output.getvalue()


def save_backup_file(content, prefix="backup"):
    backups_dir = Path(settings.BACKUP_DIR)
    backups_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{prefix}_{datetime.now().strftime('%Y_%m_%d_%H%M%S')}.csv"
    (backups_dir / filename).write_text(content, encoding='utf-8')
    return filename


def list_backup_files():
    backups_dir = Path(settings.BACKUP_DIR)
    if not backups_dir.exists():
        return []
    files = sorted(backups_dir.glob("*.csv"), key=lambda f: f.stat().st_mtime, reverse=True)
    result = []
    for f in files:
        size_kb = f.stat().st_size / 1024
        size_display = f"{size_kb:.0f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"
        result.append({
            "name": f.name,
            "size": size_display,
            "modified": datetime.fromtimestamp(f.stat().st_mtime).strftime("%d %b %Y, %I:%M %p"),
        })
    return result