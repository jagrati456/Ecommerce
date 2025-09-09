from flask import Blueprint, render_template

# Unified Admin Blueprint
admin_api = Blueprint("admin_api", __name__, template_folder='../templates')

@admin_api.route("/admin/ping")
def admin_ping():
    return "Admin API working"

@admin_api.route("/admin")
def admin_dashboard():
    return render_template("admin.html")
