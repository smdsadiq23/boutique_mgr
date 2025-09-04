import frappe

def get_permission_query_conditions(user=None):
    """
    Filter Order Item Board based on boutique access
    - Owners can only see order items from their boutiques
    - Managers can only see order items from boutiques they manage
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return None

    boutique_names = []

    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all(
            "Boutique Owner", 
            filters={"email": user_doc.email}, 
            fields=["name"]
        )
        if owner_list:
            owner_boutiques = frappe.get_all(
                "Boutique Details",
                filters={"owner_name": owner_list[0].name},
                fields=["name"]
            )
            boutique_names.extend([b.name for b in owner_boutiques])

    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all(
            "Boutique  Manager",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if manager_list:
            managed_boutiques = frappe.get_all(
                "Boutique Details",
                filters={"manager": manager_list[0].name},
                fields=["name"]
            )
            boutique_names.extend([b.name for b in managed_boutiques])
    if boutique_names:
        escaped = ",".join([frappe.db.escape(b) for b in boutique_names])
        return f"""
            `tabOrder Item Board`.boutique_order IN (
                SELECT name FROM `tabBoutique Order`
                WHERE boutique IN ({escaped})
            )
        """
    else:
        return "1 = 0" 
