import csv
import io
from typing import Iterable

from django.db import transaction
from openpyxl import Workbook, load_workbook

from apps.masters.models import InputType
from apps.qualifying_heads.models import QualifyingHead, QualifyingHeadChoice


def sync_qualifying_head_choices(head: QualifyingHead, choice_names: Iterable[str]) -> None:
    """Replace active choices for a QualifyingHead inside a transaction."""
    head.choices.all().delete()
    cleaned = [c.strip() for c in choice_names if c and c.strip()]
    if cleaned:
        QualifyingHeadChoice.objects.bulk_create(
            [
                QualifyingHeadChoice(
                    qualifying_head=head,
                    name=name,
                    created_by=head.updated_by or head.created_by,
                    updated_by=head.updated_by or head.created_by,
                )
                for name in cleaned
            ]
        )


def export_qualifying_heads_xlsx(queryset) -> bytes:
    """Export Qualifying Heads to an XLSX byte stream."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Qualifying Heads"
    headers = [
        "Name",
        "Label",
        "Description",
        "Note For Students",
        "Input Type Short Code",
        "Preference No",
        "Is Active",
        "Is Compulsory",
        "Is Considered In Merit",
        "Is Document Upload Required",
        "Is Tie Breaker",
        "Tie Breaker No",
        "Choices (| separated)",
    ]
    ws.append(headers)

    for obj in queryset.select_related("input_type").prefetch_related("choices"):
        choices_str = " | ".join(c.name for c in obj.choices.all() if not c.is_deleted)
        ws.append(
            [
                obj.name,
                obj.label,
                obj.description,
                obj.note_for_students,
                obj.input_type.short_code,
                obj.preference_no,
                "TRUE" if obj.is_approved else "FALSE",
                "TRUE" if obj.is_compulsory else "FALSE",
                "TRUE" if obj.is_considered_in_merit else "FALSE",
                "TRUE" if obj.is_document_upload_required else "FALSE",
                "TRUE" if obj.is_tie_breaker_evaluation_head else "FALSE",
                obj.tie_breaker_evaluation_no or "",
                choices_str,
            ]
        )

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _parse_bool(raw, default: bool = False) -> bool:
    if raw is None or raw == "":
        return default
    return str(raw).strip().lower() in ("1", "true", "yes", "y", "active")


def import_qualifying_heads_file(file_obj, user=None) -> dict:
    """Import Qualifying Heads from an uploaded .xlsx or .csv file."""
    filename = (getattr(file_obj, "name", "") or "").lower()
    rows: list[list[str]] = []

    if filename.endswith(".csv"):
        text = file_obj.read().decode("utf-8-sig")
        reader = csv.reader(io.StringIO(text))
        rows = [row for row in reader]
    else:
        wb = load_workbook(file_obj, read_only=True, data_only=True)
        ws = wb.active
        rows = [["" if cell is None else str(cell) for cell in row] for row in ws.iter_rows(values_only=True)]

    if len(rows) < 2:
        return {"created_count": 0, "updated_count": 0, "errors": ["Spreadsheet has no data rows."]}

    input_types_by_code = {it.short_code.upper(): it for it in InputType.objects.all()}
    created_count = 0
    updated_count = 0
    errors: list[str] = []

    with transaction.atomic():
        for row_idx, row in enumerate(rows[1:], start=2):
            padded = list(row) + [""] * max(0, 13 - len(row))
            name = padded[0].strip()
            label = padded[1].strip()
            if not name or not label:
                errors.append(f"Row {row_idx}: Name and Label are required.")
                continue

            short_code = (padded[4].strip() or "TF").upper()
            input_type = input_types_by_code.get(short_code)
            if not input_type:
                errors.append(f"Row {row_idx}: Unknown Input Type short code '{short_code}'.")
                continue

            try:
                pref = int(float(padded[5].strip())) if padded[5].strip() else 1
            except ValueError:
                errors.append(f"Row {row_idx}: Invalid Preference No '{padded[5]}'.")
                continue

            is_tie = _parse_bool(padded[10], False)
            tie_no = None
            if padded[11].strip():
                try:
                    tie_no = int(float(padded[11].strip()))
                except ValueError:
                    errors.append(f"Row {row_idx}: Invalid Tie Breaker No '{padded[11]}'.")
                    continue

            defaults = {
                "label": label,
                "description": padded[2].strip(),
                "note_for_students": padded[3].strip(),
                "input_type": input_type,
                "preference_no": pref,
                "is_approved": _parse_bool(padded[6], True),
                "is_compulsory": _parse_bool(padded[7], False),
                "is_considered_in_merit": _parse_bool(padded[8], False),
                "is_document_upload_required": _parse_bool(padded[9], False),
                "is_tie_breaker_evaluation_head": is_tie,
                "tie_breaker_evaluation_no": tie_no if is_tie else None,
                "updated_by": user,
            }

            existing = QualifyingHead.objects.filter(name__iexact=name).first()
            if existing:
                for k, v in defaults.items():
                    setattr(existing, k, v)
                existing.save()
                head = existing
                updated_count += 1
            else:
                head = QualifyingHead.objects.create(name=name, created_by=user, **defaults)
                created_count += 1

            raw_choices = padded[12].strip()
            if input_type.is_choice and raw_choices:
                sync_qualifying_head_choices(head, [c.strip() for c in raw_choices.split("|")])

    return {
        "created_count": created_count,
        "updated_count": updated_count,
        "errors": errors,
    }
