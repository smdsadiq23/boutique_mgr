import frappe

@frappe.whitelist()
def get_logged_user_context():
    user = frappe.session.user

    # Guest
    if not user or user == "Guest":
        return {
            "logged_in": False
        }

    #Check if Operator
    operator = frappe.db.get_value("Operator", {"email": user}, "name")
    if operator:
        doc = frappe.get_doc("Operator", operator)
        return {
            "logged_in": True,
            "type": "operator",
            "roles": [r.role for r in doc.roles]
        }

    #Else ADMIN / OWNER
    roles = frappe.get_roles(user)
    return {
        "logged_in": True,
        "type": "admin",
        "roles": roles
    }
