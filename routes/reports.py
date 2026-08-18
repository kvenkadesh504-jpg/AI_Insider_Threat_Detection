import os
from flask import Blueprint, render_template, send_file, abort
from flask_login import login_required

from database.models import AttackEvidence
from routes.admin import admin_required
from utils.helpers import format_datetime, format_reasons

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/evidence")
@login_required
@admin_required
def evidence_list():
    records = AttackEvidence.query.order_by(AttackEvidence.created_at.desc()).all()
    return render_template("forensic_reports.html", records=records, format_datetime=format_datetime,
                           format_reasons=format_reasons)


@reports_bp.route("/evidence/<int:evidence_id>/download")
@login_required
@admin_required
def download_report(evidence_id):
    record = AttackEvidence.query.get_or_404(evidence_id)
    if not record.report_path or not os.path.exists(record.report_path):
        abort(404)
    return send_file(record.report_path, as_attachment=True)
