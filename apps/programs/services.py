import csv
import io

from django.db import transaction
from openpyxl import Workbook, load_workbook

from apps.masters.models import Department, Faculty
from apps.programs.models import Program, ProgramLevel, ProgramType


def _parse_bool(raw, default: bool = False) -> bool:
    if raw is None or raw == "":
        return default
    return str(raw).strip().lower() in ("1", "true", "yes", "y", "active", "approved")


def export_programs_xlsx(queryset) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Programs"
    ws.append(
        [
            "Program Name",
            "Code",
            "Short Name",
            "Faculty Code",
            "Department Name",
            "Years",
            "Terms",
            "Program Level",
            "Program Type",
            "Is Active",
        ]
    )
    for obj in queryset.select_related("faculty", "department", "program_level", "program_type"):
        ws.append(
            [
                obj.name,
                obj.code,
                obj.short_name,
                obj.faculty.code,
                obj.department.name,
                obj.no_of_years,
                obj.program_terms,
                obj.program_level.name if obj.program_level else "",
                obj.program_type.name if obj.program_type else "",
                "TRUE" if obj.is_approved else "FALSE",
            ]
        )
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def import_programs_file(file_obj, user=None) -> dict:
    filename = (getattr(file_obj, "name", "") or "").lower()
    if filename.endswith(".csv"):
        text = file_obj.read().decode("utf-8-sig")
        rows = [row for row in csv.reader(io.StringIO(text))]
    else:
        wb = load_workbook(file_obj, read_only=True, data_only=True)
        ws = wb.active
        rows = [["" if c is None else str(c) for c in row] for row in ws.iter_rows(values_only=True)]

    if len(rows) < 2:
        return {"created_count": 0, "updated_count": 0, "errors": ["Spreadsheet has no data rows."]}

    faculties_by_code = {f.code.upper(): f for f in Faculty.objects.all()}
    depts_by_name = {d.name.lower(): d for d in Department.objects.all()}
    levels_by_name = {l.name.lower(): l for l in ProgramLevel.objects.all()}
    types_by_name = {t.name.lower(): t for t in ProgramType.objects.all()}

    created_count = 0
    updated_count = 0
    errors: list[str] = []

    with transaction.atomic():
        for idx, row in enumerate(rows[1:], start=2):
            padded = list(row) + [""] * max(0, 10 - len(row))
            name = padded[0].strip()
            code = padded[1].strip()
            short_name = padded[2].strip() or code
            if not name or not code:
                errors.append(f"Row {idx}: Program Name and Code are required.")
                continue

            faculty = faculties_by_code.get(padded[3].strip().upper())
            department = depts_by_name.get(padded[4].strip().lower())
            if not faculty or not department:
                errors.append(
                    f"Row {idx}: Valid Faculty Code ('{padded[3]}') and Department Name ('{padded[4]}') are required."
                )
                continue

            try:
                years = int(float(padded[5].strip())) if padded[5].strip() else 1
                terms = int(float(padded[6].strip())) if padded[6].strip() else 2
            except ValueError:
                errors.append(f"Row {idx}: Years and Terms must be integers.")
                continue

            level = levels_by_name.get(padded[7].strip().lower()) if padded[7].strip() else None
            ptype = types_by_name.get(padded[8].strip().lower()) if padded[8].strip() else None

            defaults = {
                "name": name,
                "short_name": short_name,
                "faculty": faculty,
                "department": department,
                "no_of_years": years,
                "program_terms": terms,
                "max_program_terms_to_be_carried": terms,
                "program_level": level,
                "program_type": ptype,
                "is_approved": _parse_bool(padded[9], True),
                "updated_by": user,
            }

            existing = Program.objects.filter(code__iexact=code).first()
            if existing:
                for k, v in defaults.items():
                    setattr(existing, k, v)
                existing.save()
                updated_count += 1
            else:
                Program.objects.create(code=code, created_by=user, **defaults)
                created_count += 1

    return {"created_count": created_count, "updated_count": updated_count, "errors": errors}
