from models.db import connect_db

def save_order(customer, items, total, payment_method):
    conn = None
    try:
        conn = connect_db()
        cursor = conn.cursor()

        # Insert customer
        cursor.execute('''
            INSERT INTO customers (name, phone, pincode, city, state, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (
            customer['name'],
            customer['phone'],
            customer['pincode'],
            customer['city'],
            customer['state'],
            customer['address']
        ))
        customer_id = cursor.lastrowid

        # Calculate GST amount (assumes 18% GST is included in total)
        subtotal = sum(item['price'] * item['quantity'] for item in items)
        gst_amount = subtotal * 0.18

        # Insert order including GST
        cursor.execute('''
            INSERT INTO orders (customer_id, total_amount, gst_amount, payment_method)
            VALUES (%s, %s, %s, %s)
        ''', (customer_id, total, gst_amount, payment_method))
        order_id = cursor.lastrowid

        # Insert items
        cursor.executemany('''
            INSERT INTO order_items (
                order_id,
                product_name,
                specs,
                price,
                quantity,
                protection_fee,
                image_url
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', [
            (
                order_id,
                item['product_name'],
                item.get('specs', ''),
                item['price'],
                item['quantity'],
                item.get('protection_fee', 0),
                item.get('image', '')
            ) for item in items
        ])

        conn.commit()
        return order_id

    except Exception as e:
        print("Database error:", e)
        if conn:
            conn.rollback()
        return False
        
    finally:
        if conn:
            conn.close()
