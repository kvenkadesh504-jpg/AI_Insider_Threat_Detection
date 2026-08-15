import os
import json
from datetime import datetime
from flask import current_app

from reports.pdf_generator import build_pdf


def generate_forensic_report(user, assessment: dict, evidence) -> str:
    features = assessment.get("features", {})
    reports_dir = current_app.config["REPORTS_DIR"]
    filename = f"forensic_report_user{user.id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.pdf"
    filepath = os.path.join(reports_dir, filename)

    sections = [
        {"type": "heading", "text": "Incident Summary"},
        {"type": "table", "headers": ["Field", "Value"], "rows": [
            ["User", f"{user.full_name} ({user.username})"],
            ["Email", user.email],
            ["Department", user.department or "-"],
            ["Risk Score", f"{assessment['risk_score']} / 100"],
            ["Risk Level", assessment["risk_level"].upper()],
            ["Action Taken", assessment["recommended_action"]],
            ["Detected At (UTC)", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")],
            ["Evidence ID", str(evidence.id)],
        ]},
        {"type": "heading", "text": "Session / Device Fingerprint"},
        {"type": "table", "headers": ["Field", "Value"], "rows": [
            ["IP Address", features.get("ip_address", "-")],
            ["Location", features.get("location", "-")],
            ["VPN / Proxy / Hosting IP", "Yes" if (features.get("is_proxy") or features.get("is_hosting")) else "No"],
            ["Browser", features.get("browser", "-")],
            ["Operating System", features.get("os", "-")],
            ["Device Type", features.get("device", "-")],
            ["Login Hour (24h)", str(features.get("login_hour", "-"))],
            ["Day of Week", str(features.get("day_of_week", "-"))],
            ["Session Duration (s)", str(features.get("session_duration", "-"))],
            ["Request Frequency (last 60s)", str(features.get("request_frequency", "-"))],
            ["Failed Attempts Before", str(features.get("failed_attempts_before", "-"))],
        ]},
        {"type": "heading", "text": "Why This Was Flagged (Explainable AI)"},
        {"type": "table", "headers": ["Severity", "Reason"], "rows": [
            [r["severity"].upper(), r["reason"]] for r in assessment.get("reasons", [])
        ] or [["-", "No explanation available."]]},
        {"type": "heading", "text": "Automated Response Actions"},
        {"type": "paragraph", "text":
            "The Intelligent Response Engine classified this login as HIGH RISK and "
            "automatically executed the Smart Recovery workflow: suspicious session "
            "terminated, account locked per security policy, attack evidence recorded "
            "in the database, administrator notified, and this forensic report generated "
            "for incident review."},
        {"type": "heading", "text": "Raw Feature Vector (JSON)"},
        {"type": "paragraph", "text": json.dumps(features, indent=2).replace("\n", "<br/>")},
    ]

    build_pdf(filepath, title="Insider Threat Forensics Report", sections=sections)
    return filepath
