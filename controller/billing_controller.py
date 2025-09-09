from flask import Blueprint, request, jsonify
from models import order_model

billing_bp = Blueprint('billing_bp', __name__)

@billing_bp.route('/place-order', methods=['POST'])
def place_order():
    try:
        data = request.get_json()
        print("Incoming order data:", data)  # Debug log
        print("Received total:", data['total'])

        # Validate required fields
        required_fields = ['customer', 'items', 'total', 'paymentMethod']
        if not all(k in data for k in required_fields):
            missing = [k for k in required_fields if k not in data]
            return jsonify({
                "error": "Missing required fields",
                "missing": missing
            }), 400

        # Validate items array
        if not isinstance(data['items'], list) or len(data['items']) == 0:
            return jsonify({"error": "Order must contain at least one item"}), 400

        # Validate each item has required fields
        for item in data['items']:
            if not all(k in item for k in ['product_name', 'price', 'quantity']):
                return jsonify({
                    "error": "Invalid item format",
                    "details": "Each item must have product_name, price, and quantity"
                }), 400

        # Process the order
        order_id = order_model.save_order(
            customer=data['customer'],
            items=data['items'],
            total=data['total'],
            payment_method=data['paymentMethod']
        )

        if not order_id:
            return jsonify({"error": "Failed to save order to database"}), 500

        return jsonify({
            "success": True,
            "orderId": order_id,
            "message": "Order placed successfully"
        }), 200

    except Exception as e:
        print("Order processing error:", str(e))
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500