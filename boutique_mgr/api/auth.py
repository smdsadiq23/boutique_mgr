import frappe

@frappe.whitelist(allow_guest=True)
def frappe_login(usr, pwd):
    try:
        frappe.local.login_manager.authenticate(usr, pwd)
        frappe.local.login_manager.post_login()
        return {"success": True}
    except Exception:
        return {"success": False}

@frappe.whitelist()
def get_logged_user():
    user = frappe.session.user
    if user == "Guest":
        return {"success": False}

    doc = frappe.get_doc("User", user)
    return {
        "success": True,
        "data": {
            "email": doc.email,
            "first_name": doc.first_name,
            "roles": doc.roles
        }
    }
