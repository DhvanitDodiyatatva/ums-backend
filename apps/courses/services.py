import csv
import io

from django.db import transaction
from openpyxl import Workbook, load_workbook

from apps.courses.models import Course, CourseGroup
from apps.masters.models import BoardOfStudies, Faculty


def _read_spreadsheet_rows(file_obj) -> list[list[str]]:
    filename = (getattr(file_obj, "name", "") or "").lower()
    if filename.endswith(".csv"):
        text = file_obj.read().decode("utf-8-sig")
        return [row for row in csv.reader(io.StringIO(text))]
    wb = load_workbook(file_obj, read_only=True, data_only=True)
    ws = wb.active
    return [["" if c is None else str(c) for c in row] for row in ws.iter_rows(values_only=True)]


def _parse_bool(raw, default: bool = False) -> bool:
    if raw is None or raw == "":
        return default
    return str(raw).strip().lower() in ("1", "true", "yes", "y", "active", "approved")


def export_course_groups_xlsx(queryset) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Course Groups"
    ws.append(["Group Name", "Is Active", "Approval Status"])
    for obj in queryset:
        ws.append([obj.name, "TRUE" if obj.is_approved else "FALSE", obj.proposed_status])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def import_course_groups_file(file_obj, user=None) -> dict:
    rows = _read_spreadsheet_rows(file_obj)
    if len(rows) < 2:
        return {"created_count": 0, "updated_count": 0, "errors": ["Spreadsheet has no data rows."]}

    created_count = 0
    updated_count = 0
    errors: list[str] = []

    with transaction.atomic():
        for idx, row in enumerate(rows[1:], start=2):
            name = (row[0] if len(row) > 0 else "").strip()
            if not name:
                errors.append(f"Row {idx}: Group Name is required.")
                continue
            is_approved = _parse_bool(row[1] if len(row) > 1 else "TRUE", True)
            proposed = (row[2] if len(row) > 2 and row[2].strip() else "Approved").strip()

            existing = CourseGroup.objects.filter(name__iexact=name).first()
            if existing:
                existing.is_approved = is_approved
                existing.proposed_status = proposed
                existing.updated_by = user
                existing.save()
                updated_count += 1
            else:
                CourseGroup.objects.create(
                    name=name,
                    is_approved=is_approved,
                    proposed_status=proposed,
                    created_by=user,
                    updated_by=user,
                )
                created_count += 1

    return {"created_count": created_count, "updated_count": updated_count, "errors": errors}


def export_courses_xlsx(queryset) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Courses"
    ws.append(
        [
            "Course Name",
            "Course Code",
            "Short Name",
            "Display Code",
            "Marksheet Name",
            "Effective Year",
            "Faculty Code",
            "BOS Name",
            "Is Active",
            "Is Practical",
            "Is Internal",
            "Calculated For GPA",
        ]
    )
    for obj in queryset.select_related("faculty", "bos"):
        ws.append(
            [
                obj.name,
                obj.code,
                obj.short_name,
                obj.display_code,
                obj.marksheet_name,
                obj.paper_effective_year,
                obj.faculty.code,
                obj.bos.name,
                "TRUE" if obj.is_approved else "FALSE",
                "TRUE" if obj.is_practical else "FALSE",
                "TRUE" if obj.is_internal else "FALSE",
                "TRUE" if obj.is_calculated_for_gpa else "FALSE",
            ]
        )
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def import_courses_file(file_obj, user=None) -> dict:
    rows = _read_spreadsheet_rows(file_obj)
    if len(rows) < 2:
        return {"created_count": 0, "updated_count": 0, "errors": ["Spreadsheet has no data rows."]}

    faculties_by_code = {f.code.upper(): f for f in Faculty.objects.all()}
    bos_by_name = {b.name.lower(): b for b in BoardOfStudies.objects.all()}
    created_count = 0
    updated_count = 0
    errors: list[str] = []

    with transaction.atomic():
        for idx, row in enumerate(rows[1:], start=2):
            padded = list(row) + [""] * max(0, 12 - len(row))
            name = padded[0].strip()
            code = padded[1].strip()
            if not name or not code:
                errors.append(f"Row {idx}: Course Name and Course Code are required.")
                continue

            faculty = faculties_by_code.get(padded[6].strip().upper())
            bos = bos_by_name.get(padded[7].strip().lower())
            if not faculty or not bos:
                errors.append(
                    f"Row {idx}: Valid Faculty Code ('{padded[6]}') and BOS Name ('{padded[7]}') are required."
                )
                continue

            defaults = {
                "name": name,
                "short_name": padded[2].strip(),
                "display_code": padded[3].strip(),
                "marksheet_name": padded[4].strip(),
                "paper_effective_year": padded[5].strip(),
                "faculty": faculty,
                "bos": bos,
                "is_approved": _parse_bool(padded[8], True),
                "is_practical": _parse_bool(padded[9], False),
                "is_internal": _parse_bool(padded[10], False),
                "is_calculated_for_gpa": _parse_bool(padded[11], True),
                "updated_by": user,
            }

            existing = Course.objects.filter(code__iexact=code).first()
            if existing:
                for k, v in defaults.items():
                    setattr(existing, k, v)
                existing.save()
                updated_count += 1
            else:
                Course.objects.create(code=code, created_by=user, **defaults)
                created_count += 1

    return {"created_count": created_count, "updated_count": updated_count, "errors": errors}
