import frappe

def fix_desk_user_role():
    """Fix Desk User role for existing manager"""
    user = frappe.get_doc("User", {"email": "mgr03@test.com"})
    user.add_roles("Desk User")
    user.save(ignore_permissions=True)
    frappe.db.commit()
    print("✅ Added Desk User role to mgr03@test.com")

def execute():
    fix_desk_user_role()