from flask import Blueprint, jsonify, render_template, request
from models import retailer_model

retailer_api = Blueprint('retailer_api', __name__)

# ---------------- Dashboard ----------------
@retailer_api.route("/retailer")
def retailer_dashboard():
    summary = retailer_model.get_summary()
    reports = retailer_model.get_reports()
    return render_template("retailer.html", summary=summary, reports=reports)


# ---------------- API Endpoints ----------------
@retailer_api.route("/api/customers")
def api_customers():
    customers = retailer_model.get_customers()
    return jsonify(customers)


@retailer_api.route("/api/analytics/sales")
def analytics_sales():
    data = retailer_model.get_customer_sales()
    return jsonify(data)


@retailer_api.route("/api/analytics/regions")
def analytics_regions():
    data = retailer_model.get_region_customers()
    return jsonify(data)


@retailer_api.route("/api/reports")
def api_reports():
    region = request.args.get("region", "")
    filter_type = request.args.get("filter", "today")
    custom_date = request.args.get("custom_date", "")

    reports = retailer_model.get_reports(region, filter_type, custom_date)
    return jsonify(reports)
