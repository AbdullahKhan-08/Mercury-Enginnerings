import pandas as pd
from ..models import Client, Salesperson, Project, ProjectCost
from ..choices import ProjectStatusChoices, PaymentStatusChoices

NUMERIC_COLUMNS = [
    "Panels", "Structure", "Electrical", "Labor", "Transportation",
    "Net Metering", "Battery", "Inverter", "Total Project Cost",
]


def parse_number(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return 0
    return int(float(value))


def import_projects_from_excel(file):
    df = pd.read_excel(file)
    df.columns = [str(c).strip() for c in df.columns]

    results = []
    success_count = 0
    fail_count = 0

    for idx, row in df.iterrows():
        row_number = idx + 2  # +2 because row 1 is the header
        client_name = str(row.get("Client Name", "")).strip()

        if not client_name or client_name.lower() == "nan":
            results.append({"row": row_number, "client": "—", "success": False, "message": "Client Name is empty"})
            fail_count += 1
            continue

        try:
            numeric_values = {col: parse_number(row.get(col)) for col in NUMERIC_COLUMNS}
        except (ValueError, TypeError):
            results.append({"row": row_number, "client": client_name, "success": False, "message": "One of the cost fields is not a valid number"})
            fail_count += 1
            continue

        salesperson = None
        sp_name = str(row.get("Salesperson", "")).strip()
        if sp_name and sp_name.lower() != "nan":
            salesperson = Salesperson.objects.filter(name__iexact=sp_name).first()

        location = str(row.get("Location", "")).strip()
        location = None if location.lower() == "nan" or not location else location

        contact = str(row.get("Contact Number", "")).strip()
        contact = None if contact.lower() == "nan" or not contact else contact

        client, _ = Client.objects.get_or_create(
            name=client_name,
            defaults={"location": location, "contact_number": contact, "salesperson": salesperson},
        )

        project = Project.objects.create(
            client=client,
            total_project_cost=numeric_values["Total Project Cost"],
            status=ProjectStatusChoices.PENDING,
            payment_status=PaymentStatusChoices.UNPAID,
        )
        ProjectCost.objects.create(
            project=project,
            panels=numeric_values["Panels"],
            structure=numeric_values["Structure"],
            electrical=numeric_values["Electrical"],
            labor=numeric_values["Labor"],
            transportation=numeric_values["Transportation"],
            net_metering=numeric_values["Net Metering"],
            battery=numeric_values["Battery"],
            inverter=numeric_values["Inverter"],
        )

        results.append({"row": row_number, "client": client_name, "success": True, "message": "Imported successfully"})
        success_count += 1

    return results, success_count, fail_count