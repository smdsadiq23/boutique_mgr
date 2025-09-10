import frappe

def get_permission_query_conditions(user=None):
    """
    Filter Boutique Vendor based on boutique access
    - Owners can only see vendors from their boutiques
    - Managers can only see vendors from boutiques they manage
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)

    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return None

    conditions = []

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
            if owner_boutiques:
                boutique_names = [f"'{b.name}'" for b in owner_boutiques]
                conditions.append(f"`tabBoutique Vendor`.boutique IN ({','.join(boutique_names)})")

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
            if managed_boutiques:
                boutique_names = [f"'{b.name}'" for b in managed_boutiques]
                conditions.append(f"`tabBoutique Vendor`.boutique IN ({','.join(boutique_names)})")

    if len(conditions) > 1:
        return f"({' OR '.join(conditions)})"
    elif len(conditions) == 1:
        return conditions[0]
    else:
        return "1 = 0"  
