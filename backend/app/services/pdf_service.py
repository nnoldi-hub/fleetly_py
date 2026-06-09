"""
Serviciu generare PDF cu ReportLab.
Produce rapoarte pentru vehicule individuale și rapoarte de flotă.
"""

import io
import uuid
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BLUE = colors.HexColor("#1d4ed8")
LIGHT_BLUE = colors.HexColor("#eff6ff")
GRAY = colors.HexColor("#6b7280")
LIGHT_GRAY = colors.HexColor("#f9fafb")
RED = colors.HexColor("#dc2626")
GREEN = colors.HexColor("#16a34a")


def _header_style() -> ParagraphStyle:
    styles = getSampleStyleSheet()
    return ParagraphStyle(
        "FleetlyHeader",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=BLUE,
        spaceAfter=4,
    )


def _sub_style() -> ParagraphStyle:
    styles = getSampleStyleSheet()
    return ParagraphStyle(
        "FleetlySub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=GRAY,
    )


def _section_style() -> ParagraphStyle:
    styles = getSampleStyleSheet()
    return ParagraphStyle(
        "FleetlySection",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=BLUE,
        spaceBefore=12,
        spaceAfter=6,
    )


def _normal_style() -> ParagraphStyle:
    styles = getSampleStyleSheet()
    return ParagraphStyle("FleetlyNormal", parent=styles["Normal"], fontSize=9)


def _table_style(header_bg=LIGHT_BLUE) -> TableStyle:
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), BLUE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e5e7eb")),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ])


def generate_vehicle_report(vehicle_data: dict) -> bytes:
    """Generează raport PDF pentru un vehicul. Returnează bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    story = []
    normal = _normal_style()
    section = _section_style()
    v = vehicle_data

    # Header
    story.append(Paragraph("Fleetly", _header_style()))
    story.append(Paragraph(f"Raport vehicul — generat {date.today().strftime('%d.%m.%Y')}", _sub_style()))
    story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=12))

    # Informații vehicul
    story.append(Paragraph("Informații vehicul", section))
    info_data = [
        ["Câmp", "Valoare"],
        ["Nr. înmatriculare", v.get("plate_number", "—")],
        ["Marcă / Model", f"{v.get('make', '')} {v.get('model', '')}"],
        ["An fabricație", str(v.get("year", "—"))],
        ["Combustibil", v.get("fuel_type", "—").capitalize()],
        ["Kilometraj curent", f"{v.get('current_km', 0):,} km".replace(",", ".")],
        ["Status", v.get("status", "—").replace("_", " ").capitalize()],
    ]
    t = Table(info_data, colWidths=[5 * cm, 10 * cm])
    t.setStyle(_table_style())
    story.append(t)

    # Statistici combustibil
    fuel_stats = v.get("fuel_stats")
    if fuel_stats:
        story.append(Paragraph("Alimentări & Consum", section))
        fs_data = [
            ["Total alimentări", "Total litri", "Total cost", "Consum mediu", "Cost luna curentă"],
            [
                str(fuel_stats.get("total_entries", 0)),
                f"{fuel_stats.get('total_liters', 0):.1f} L",
                f"{fuel_stats.get('total_cost', 0):,.2f} RON".replace(",", "."),
                f"{fuel_stats.get('avg_consumption_per_100km') or '—'} L/100km",
                f"{fuel_stats.get('current_month_cost', 0):,.2f} RON".replace(",", "."),
            ],
        ]
        t = Table(fs_data, colWidths=[3 * cm, 3 * cm, 4 * cm, 4 * cm, 4 * cm])
        t.setStyle(_table_style())
        story.append(t)

        # Ultimele 10 alimentări
        fuel_entries = v.get("fuel_entries", [])[:10]
        if fuel_entries:
            story.append(Spacer(1, 6))
            story.append(Paragraph("Ultimele alimentări", _sub_style()))
            fe_data = [["Dată", "Km", "Litri", "Preț/L", "Total", "Consum"]]
            for e in fuel_entries:
                fe_data.append([
                    e.get("entry_date", "—"),
                    f"{e.get('km_at_entry', 0):,}".replace(",", "."),
                    f"{e.get('liters', 0):.1f}",
                    f"{e.get('cost_per_liter', 0):.3f}",
                    f"{e.get('total_cost', 0):.2f} RON",
                    f"{e.get('consumption_per_100km') or '—'} L/100km",
                ])
            t = Table(fe_data, colWidths=[2.5 * cm, 2.5 * cm, 2 * cm, 2 * cm, 3 * cm, 4 * cm])
            t.setStyle(_table_style())
            story.append(t)

    # Revizii
    maintenance = v.get("maintenance", [])
    if maintenance:
        story.append(Paragraph("Revizii & Mentenanță", section))
        m_data = [["Tip", "Dată", "Km", "Km următor", "Cost", "Service"]]
        for m in maintenance:
            m_data.append([
                m.get("maintenance_type", "—").replace("_", " ").capitalize(),
                m.get("performed_date", "—"),
                f"{m.get('km_at_maintenance', 0):,}".replace(",", "."),
                f"{m.get('next_km', '—'):,}".replace(",", ".") if m.get("next_km") else "—",
                f"{m.get('cost', 0) or 0:.2f} RON",
                m.get("service_name") or "—",
            ])
        t = Table(m_data, colWidths=[3.5 * cm, 2.5 * cm, 2.5 * cm, 3 * cm, 2.5 * cm, 3 * cm])
        t.setStyle(_table_style())
        story.append(t)

    # Documente
    documents = v.get("documents", [])
    if documents:
        story.append(Paragraph("Documente", section))
        d_data = [["Tip", "Dată expirare", "Status"]]
        for d in documents:
            expiry = d.get("expiry_date") or "—"
            status = d.get("expiry_status", "ok")
            status_label = {"ok": "Valabil", "expiring_soon": "Expiră curând",
                            "expired": "EXPIRAT", "no_expiry": "Fără expirare"}.get(status, status)
            d_data.append([
                d.get("doc_type", "—").upper().replace("_", " "),
                expiry,
                status_label,
            ])
        t = Table(d_data, colWidths=[5 * cm, 5 * cm, 7 * cm])
        ts = _table_style()
        # Colorează roșu rândurile expirate
        for i, d in enumerate(documents, start=1):
            if d.get("expiry_status") == "expired":
                ts.add("TEXTCOLOR", (2, i), (2, i), RED)
                ts.add("FONTNAME", (2, i), (2, i), "Helvetica-Bold")
        t.setStyle(ts)
        story.append(t)

    # Incidente
    incidents = v.get("incidents", [])
    if incidents:
        story.append(Paragraph("Incidente", section))
        i_data = [["Dată", "Tip", "Status", "Cost estimat", "Locație"]]
        for inc in incidents:
            i_data.append([
                inc.get("incident_date", "—"),
                inc.get("incident_type", "—").replace("_", " ").capitalize(),
                inc.get("status", "—").replace("_", " ").capitalize(),
                f"{inc.get('estimated_cost', 0) or 0:.2f} RON",
                (inc.get("location") or "—")[:30],
            ])
        t = Table(i_data, colWidths=[2.5 * cm, 3 * cm, 3.5 * cm, 3.5 * cm, 5 * cm])
        t.setStyle(_table_style())
        story.append(t)

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
    story.append(Paragraph(
        f"Generat de Fleetly · {date.today().strftime('%d.%m.%Y')}",
        ParagraphStyle("footer", parent=_sub_style(), fontSize=7, textColor=GRAY),
    ))

    doc.build(story)
    return buffer.getvalue()


def generate_fleet_report(fleet_data: dict) -> bytes:
    """Generează raport PDF pentru întreaga flotă."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    story = []
    section = _section_style()

    story.append(Paragraph("Fleetly — Raport flotă", _header_style()))
    story.append(Paragraph(
        f"{fleet_data.get('company_name', '')} · Generat {date.today().strftime('%d.%m.%Y')}",
        _sub_style(),
    ))
    if fleet_data.get("period_from") or fleet_data.get("period_to"):
        story.append(Paragraph(
            f"Perioadă: {fleet_data.get('period_from', '—')} — {fleet_data.get('period_to', '—')}",
            _sub_style(),
        ))
    story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=12))

    # KPI sumar
    stats = fleet_data.get("stats", {})
    story.append(Paragraph("Sumar", section))
    kpi_data = [
        ["Vehicule active", "Incidente deschise", "Documente expirate", "Cost total lună curentă"],
        [
            str(stats.get("vehicles", {}).get("active", 0)),
            str(stats.get("incidents", {}).get("open", 0)),
            str(stats.get("documents", {}).get("expired", 0)),
            f"{stats.get('costs', {}).get('total_this_month', 0):,.2f} RON".replace(",", "."),
        ],
    ]
    t = Table(kpi_data, colWidths=[4 * cm, 4 * cm, 4 * cm, 6 * cm])
    t.setStyle(_table_style(header_bg=BLUE))
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 14),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e5e7eb")),
    ]))
    story.append(t)

    # Lista vehicule
    vehicles = fleet_data.get("vehicles", [])
    if vehicles:
        story.append(Paragraph("Vehicule", section))
        v_data = [["Nr. înmatriculare", "Marcă / Model", "An", "Km", "Status", "Cost combustibil"]]
        for v in vehicles:
            v_data.append([
                v.get("plate_number", "—"),
                f"{v.get('make', '')} {v.get('model', '')}",
                str(v.get("year", "—")),
                f"{v.get('current_km', 0):,}".replace(",", "."),
                v.get("status", "—").replace("_", " ").capitalize(),
                f"{v.get('fuel_cost', 0):.2f} RON",
            ])
        t = Table(v_data, colWidths=[3.5 * cm, 4 * cm, 2 * cm, 3 * cm, 3 * cm, 3 * cm])
        t.setStyle(_table_style())
        story.append(t)

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
    story.append(Paragraph(
        f"Generat de Fleetly · {date.today().strftime('%d.%m.%Y')}",
        ParagraphStyle("footer", parent=_sub_style(), fontSize=7, textColor=GRAY),
    ))

    doc.build(story)
    return buffer.getvalue()
