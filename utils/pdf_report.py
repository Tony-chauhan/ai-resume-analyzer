"""Generate downloadable PDF analysis report using ReportLab."""

import io
import json
from datetime import datetime


def generate_pdf_report(analysis_record, resume_name: str, username: str) -> io.BytesIO:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    # ── Colour palette ────────────────────────────────────────────────────────
    PRIMARY   = colors.HexColor('#6366f1')
    DARK      = colors.HexColor('#1e1e2e')
    ACCENT    = colors.HexColor('#10b981')
    WARNING   = colors.HexColor('#f59e0b')
    DANGER    = colors.HexColor('#ef4444')
    LIGHT_BG  = colors.HexColor('#f8fafc')
    MUTED     = colors.HexColor('#64748b')

    styles = getSampleStyleSheet()

    def style(name='Normal', **kw):
        return ParagraphStyle(name, parent=styles[name], **kw)

    title_style   = style('Heading1', fontSize=22, textColor=PRIMARY,
                          alignment=TA_CENTER, spaceAfter=4)
    sub_style     = style('Normal', fontSize=10, textColor=MUTED,
                          alignment=TA_CENTER, spaceAfter=12)
    h2_style      = style('Heading2', fontSize=14, textColor=DARK, spaceAfter=6)
    body_style    = style('Normal', fontSize=10, textColor=DARK, spaceAfter=4)
    small_style   = style('Normal', fontSize=8, textColor=MUTED)

    story = []

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("AI Resume Analysis Report", title_style))
    story.append(Paragraph(
        f"Prepared for: <b>{username}</b> &nbsp;|&nbsp; "
        f"Resume: <b>{resume_name}</b> &nbsp;|&nbsp; "
        f"Date: {datetime.now().strftime('%B %d, %Y')}",
        sub_style
    ))
    story.append(HRFlowable(width='100%', color=PRIMARY, thickness=2))
    story.append(Spacer(1, 0.4*cm))

    # ── Score Summary Table ───────────────────────────────────────────────────
    story.append(Paragraph("Score Summary", h2_style))

    def score_color(s):
        if s >= 80: return ACCENT
        if s >= 60: return WARNING
        return DANGER

    score_data = [
        ['Metric', 'Score', 'Rating'],
        ['Overall Score', f"{analysis_record.overall_score}/100",
         _rating(analysis_record.overall_score)],
        ['ATS Compatibility', f"{analysis_record.ats_score}/100",
         _rating(analysis_record.ats_score)],
        ['Skills Score', f"{analysis_record.skills_score}/100",
         _rating(analysis_record.skills_score)],
        ['Experience Score', f"{analysis_record.experience_score}/100",
         _rating(analysis_record.experience_score)],
        ['Education Score', f"{analysis_record.education_score}/100",
         _rating(analysis_record.education_score)],
        ['Format Score', f"{analysis_record.format_score}/100",
         _rating(analysis_record.format_score)],
    ]

    score_table = Table(score_data, colWidths=[8*cm, 4*cm, 4*cm])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR',  (0, 0), (-1, 0), colors.white),
        ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, 0), 11),
        ('ALIGN',      (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME',   (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',   (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_BG, colors.white]),
        ('GRID',       (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Job Match ─────────────────────────────────────────────────────────────
    if analysis_record.job_match_score is not None:
        story.append(Paragraph("Job Description Match", h2_style))
        story.append(Paragraph(
            f"<b>Match Score: {analysis_record.job_match_score}/100</b> — "
            f"{_rating(analysis_record.job_match_score)}",
            body_style
        ))
        matching = json.loads(analysis_record.matching_skills or '[]')
        missing  = json.loads(analysis_record.missing_skills or '[]')
        if matching:
            story.append(Paragraph(
                f"<b>Matching Skills:</b> {', '.join(matching[:8])}", body_style))
        if missing:
            story.append(Paragraph(
                f"<b>Missing Skills to Add:</b> {', '.join(missing[:8])}", body_style))
        story.append(Spacer(1, 0.3*cm))

    # ── Skills Found ──────────────────────────────────────────────────────────
    skills_data = json.loads(analysis_record.skills_found or '{}')
    if skills_data:
        story.append(Paragraph("Skills Identified", h2_style))
        for category, skill_list in skills_data.items():
            if skill_list:
                label = category.replace('_', ' ').title()
                story.append(Paragraph(
                    f"<b>{label}:</b> {', '.join(skill_list)}",
                    body_style
                ))
        story.append(Spacer(1, 0.3*cm))

    # ── Improvements ──────────────────────────────────────────────────────────
    improvements = json.loads(analysis_record.improvements or '[]')
    if improvements:
        story.append(Paragraph("Improvement Recommendations", h2_style))
        priority_colors = {
            'critical': ('🔴', DANGER),
            'high':     ('🟠', WARNING),
            'medium':   ('🟡', colors.HexColor('#d97706')),
            'low':      ('🔵', PRIMARY),
        }
        for imp in improvements[:8]:
            icon, _ = priority_colors.get(imp['priority'], ('', DARK))
            story.append(Paragraph(
                f"<b>[{imp['priority'].upper()}] {imp['title']}</b>",
                body_style
            ))
            story.append(Paragraph(f"  {imp['description']}", small_style))
            story.append(Paragraph(
                f"  <i>Suggestion: {imp['suggestion']}</i>", small_style))
            story.append(Spacer(1, 0.2*cm))

    # ── Strengths ─────────────────────────────────────────────────────────────
    strengths = json.loads(analysis_record.strengths or '[]')
    if strengths:
        story.append(Paragraph("Key Strengths", h2_style))
        for s in strengths:
            story.append(Paragraph(f"✓  {s}", body_style))
        story.append(Spacer(1, 0.3*cm))

    # ── AI Summary ────────────────────────────────────────────────────────────
    if analysis_record.ai_summary:
        story.append(HRFlowable(width='100%', color=colors.HexColor('#e2e8f0')))
        story.append(Spacer(1, 0.2*cm))
        story.append(Paragraph("AI Analysis Summary", h2_style))
        story.append(Paragraph(analysis_record.ai_summary, body_style))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width='100%', color=PRIMARY, thickness=1))
    story.append(Paragraph(
        "Generated by AI Resume Analyzer &nbsp;|&nbsp; "
        "Developed by Dharmender Chauhan &nbsp;|&nbsp; "
        "Sqrock IT Solution Internship — Phase 2",
        style('Normal', fontSize=8, textColor=MUTED, alignment=TA_CENTER)
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


def _rating(score: int) -> str:
    if score >= 80: return 'Excellent'
    if score >= 65: return 'Good'
    if score >= 50: return 'Fair'
    return 'Needs Work'
