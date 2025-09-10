import frappe, json
from frappe.model.document import Document
from frappe.utils import getdate

class BoutiqueOrder(Document):

    def validate(self):
        # ✅ Validate delivery date after order date for each child row
        if self.order_date:
            for item in self.order_items:
                if item.delivery_date and getdate(item.delivery_date) <= getdate(self.order_date):
                    frappe.throw(
                        f"Delivery Date for {item.garment_type} must be after Order Date."
                    )

                # ✅ Ensure status is set for each item (if missing)
                if not item.status:
                    item.status = "Draft"

            self.total_amount = sum(getattr(item, "total_amount", 0) for item in self.order_items)
            discount_value = 0

            if self.discount:
                discount_str = str(self.discount).strip()

                # Case 1: Percentage discount
                if discount_str.endswith("%"):
                    try:
                        percent = float(discount_str[:-1])
                        discount_value = (self.total_amount * percent) / 100
                    except ValueError:
                        frappe.throw("Invalid percentage discount format. Use e.g. '10%'.")

                else:
                    # Case 2: Fixed numeric discount
                    try:
                        discount_value = float(discount_str)
                    except ValueError:
                       frappe.throw("Invalid discount format. Use either '10%' or a fixed number.")


            # ✅ Apply discount always (after checking)
            self.total_amount = self.total_amount - discount_value

            total_payments = sum(getattr(p, "amount", 0) for p in (self.payments or []))
            self.pending_amount = self.total_amount - total_payments

            if total_payments > self.total_amount:
                frappe.throw("Total payments cannot exceed Total Amount.")

            if self.pending_amount < 0:
                frappe.throw("Pending amount cannot be negative.")

    def before_save(self):
        for item in self.order_items:
            if not item.measurements_data:
                defaults = frappe.get_all(
                    'Measurement Parameter',
                    filters={'parent': item.garment_type},
                    fields=['parameter_name', 'default_value']
                )
                item.measurements_data = json.dumps(
                    [
                        {"parameter_name": p.parameter_name, "value": p.default_value or ""}
                        for p in defaults
                    ],
                    indent=2
                )

    def after_insert(self):
        self.send_whatsapp_to_admin()
        self.send_email_to_admin()

    def send_whatsapp_to_admin(self):
        import http.client
        import ssl

        instance_id = "instance133490"  # Replace with your UltraMsg instance ID
        token = "g8c2i3kjavku27go"      # Replace with your token
        admin_number = "+919840690368"  # Replace with actual admin number (add country code)

        # Basic order details
        customer_doc = frappe.get_doc("Customer", self.customer)
        customer = customer_doc.customer_name
        order_number = self.order_number
        boutique = self.boutique
        order_date = self.order_date

        # Build order item lines (with delivery date per item)
        items_text = ""
        for idx, item in enumerate(self.order_items, 1):
            item_text = (
                f"{idx}. {item.garment_type} "
                f"(Qty: {item.quantity}, ₹{item.total_amount:,.2f}, "
                f"Delivery: {item.delivery_date or 'N/A'})"
            )

            # Add measurements if available
            if item.measurements_data:
                try:
                    measurements = json.loads(item.measurements_data)
                    if measurements:
                        meas_lines = "\n   ".join(
                            f"- {m['parameter_name']}: {m['value']}"
                            for m in measurements if m.get("value")
                        )
                        item_text += f"\n   📏 Measurements:\n   {meas_lines}"
                except Exception:
                    pass  # fail silently if data is malformed

            items_text += item_text + "\n"

        # Compose message (no parent delivery_date here)
        message = (
            f"🧵 *New Boutique Order Created!*\n"
            f"👤 Customer: {customer}\n"
            f"📦 Order #: {order_number}\n"
            f"🏢 Boutique: {boutique}\n"
            f"📅 Order Date: {order_date}\n\n"
            f"💰 Total Amount: ₹{self.total_amount:,.2f}\n"
            f"🧾 Pending Amount: ₹{self.pending_amount:,.2f}\n\n"
            f"🧥 *Items Ordered:*\n{items_text}"
        )

        # WhatsApp API Payload
        payload = f"token={token}&to={admin_number}&body={message}"
        payload = payload.encode('utf8').decode('iso-8859-1')
        headers = {'content-type': "application/x-www-form-urlencoded"}

        try:
            conn = http.client.HTTPSConnection("api.ultramsg.com", context=ssl._create_unverified_context())
            conn.request("POST", f"/{instance_id}/messages/chat", payload, headers)
            res = conn.getresponse()
            data = res.read()
            frappe.logger().debug(f"WhatsApp message response: {data.decode('utf-8')}")
        except Exception as e:
            frappe.log_error(f"WhatsApp message failed: {str(e)}", "Boutique Order WhatsApp Error")

    def send_email_to_admin(self):
        current_user = frappe.session.user
        admin_email = frappe.db.get_value("User", current_user, "email")

        customer_doc = frappe.get_doc("Customer", self.customer)
        customer_email = customer_doc.email

        subject = f"{self.boutique} - #{self.order_number}"

        items_html = ""
        for item in self.order_items:
            measurements_html = ""
            if item.measurements_data:
                try:
                    measurements = json.loads(item.measurements_data)
                    if measurements:
                        measurements_html = "<ul style='margin: 6px 0 0 14px;'>"
                        for m in measurements:
                            if m.get("value"):
                                measurements_html += f"<li>{frappe.utils.escape_html(m['parameter_name'])}: {frappe.utils.escape_html(m['value'])}</li>"
                        measurements_html += "</ul>"
                except Exception:
                    pass

            # Show design image if available
            image_html = ""
            if item.design_image:
                image_html = f"<br><img src='{item.design_image}' alt='Design Image' style='max-width:200px;margin-top:5px;border:1px solid #ccc;'>"

            # Add delivery date per item
            items_html += (
                f"<li><strong>{item.garment_type}</strong> "
                f"(Qty: {item.quantity}, ₹{item.total_amount:,.2f}, "
                f"Delivery: {item.delivery_date or 'N/A'})"
                f"{measurements_html}{image_html}</li>"
            )

        # Removed parent delivery date from header
        message = f"""
            <h3>New Order Created</h3>
            <p><strong>Customer:</strong> {self.customer}</p>
            <p><strong>Boutique:</strong> {self.boutique}</p>
            <p><strong>Order Date:</strong> {self.order_date}</p>
            <p><strong>Total:</strong> ₹{self.total_amount:,.2f}</p>
            <p><strong>Pending Amount:</strong> ₹{self.pending_amount:,.2f}</p>
            <p><strong>Items:</strong></p>
            <ul>{items_html}</ul>
        """

        frappe.sendmail(
            recipients=[admin_email, customer_email],
            subject=subject,
            message=message
        )

@frappe.whitelist()
def get_previous_orders_with_measurements(customer, garment_type):
    result = []
    orders = frappe.get_all(
        "Boutique Order",
        filters={"customer": customer},
        order_by="creation desc",
        limit=10
    )
    for order in orders:
        order_doc = frappe.get_doc("Boutique Order", order.name)
        for item in order_doc.order_items:
            if item.garment_type == garment_type and item.measurements_data:
                result.append({
                    "order_name": order.name,
                    "order_date": order_doc.order_date,
                    "display": f"{order_doc.order_date} - {order.name}"
                })
                break
    return result

@frappe.whitelist()
def get_measurements_from_order(customer, garment_type, order_name):
    order_doc = frappe.get_doc("Boutique Order", order_name)
    for item in order_doc.order_items:
        if item.garment_type == garment_type and item.measurements_data:
            return item.measurements_data
    return "[]"

@frappe.whitelist()
def get_user_boutique_info():
    """
    Get boutique information for current user based on their role
    Returns: {
        "role": "Boutique Manager|Boutique Owner|Admin",
        "boutiques": [...],
        "auto_assign": True/False,
        "boutique_id": "..." (if auto_assign is True)
    }
    """
    current_user = frappe.session.user
    user_doc = frappe.get_doc("User", current_user)
    user_roles = frappe.get_roles(current_user)
    
    result = {
        "role": None,
        "boutiques": [],
        "auto_assign": False,
        "boutique_id": None,
        "message": None
    }
    
    # Check if Boutique Manager
    if "Boutique Manager" in user_roles:
        result["role"] = "Boutique Manager"
        
        # Find manager record
        manager_list = frappe.get_all(
            "Boutique  Manager",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        
        if manager_list:
            manager_name = manager_list[0].name
            
            # Find boutique assigned to this manager
            boutiques = frappe.get_all(
                "Boutique Details",
                filters={"manager": manager_name},
                fields=["name", "botique_name"]
            )
            
            if boutiques:
                result["auto_assign"] = True
                result["boutique_id"] = boutiques[0].name
                result["message"] = f"Auto-assigned to: {boutiques[0].botique_name}"
            else:
                result["message"] = "No boutique assigned. Contact administrator."
        else:
            result["message"] = "Manager record not found. Contact administrator."
    
    # Check if Boutique Owner
    elif "Boutique Owner" in user_roles:
        result["role"] = "Boutique Owner"
        
        # Find owner record
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name", "owner_name"]
        )
        
        if owner_list:
            owner_name = owner_list[0].name
            
            # Find all boutiques owned by this owner
            boutiques = frappe.get_all(
                "Boutique Details",
                filters={"owner_name": owner_name},
                fields=["name", "botique_name"],
                order_by="botique_name"
            )
            
            result["boutiques"] = boutiques
            
            if len(boutiques) == 0:
                result["message"] = "No boutiques found. Create a boutique first."
            elif len(boutiques) == 1:
                result["auto_assign"] = True
                result["boutique_id"] = boutiques[0].name
                result["message"] = f"Auto-selected: {boutiques[0].botique_name}"
            else:
                result["message"] = f"Select from your {len(boutiques)} boutiques"
        else:
            result["message"] = "Owner record not found. Contact administrator."
    
    # Admin or System Manager
    else:
        result["role"] = "Admin"
        result["message"] = "Full access - all boutiques available"
    
    return result

@frappe.whitelist()
def validate_user_boutique_access(boutique_id):
    """
    Validate if current user has access to the specified boutique
    """
    if not boutique_id:
        return {"valid": False, "message": "Boutique ID is required"}
    
    current_user = frappe.session.user
    user_roles = frappe.get_roles(current_user)
    
    # Admin always has access
    if "System Manager" in user_roles or "Administrator" in user_roles:
        return {"valid": True, "message": "Admin access granted"}
    
    try:
        boutique_doc = frappe.get_doc("Boutique Details", boutique_id)
    except frappe.DoesNotExistError:
        return {"valid": False, "message": "Boutique not found"}
    
    user_doc = frappe.get_doc("User", current_user)
    
    # Check if Boutique Manager
    if "Boutique Manager" in user_roles:
        manager_list = frappe.get_all(
            "Boutique  Manager",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        
        if manager_list and boutique_doc.manager == manager_list[0].name:
            return {"valid": True, "message": "Manager access granted"}
        else:
            return {"valid": False, "message": "You are not the manager of this boutique"}
    
    # Check if Boutique Owner
    if "Boutique Owner" in user_roles:
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        
        if owner_list and boutique_doc.owner_name == owner_list[0].name:
            return {"valid": True, "message": "Owner access granted"}
        else:
            return {"valid": False, "message": "You are not the owner of this boutique"}
    
    return {"valid": False, "message": "Insufficient permissions for this boutique"}

