import frappe

def get_permission_query_conditions(user=None):
    """
    Filter garment types based on boutique access
    - Owners can only see garment types from their boutiques
    - Managers can only see garment types from boutiques they manage
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # Admin access - no restrictions
    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return None
    
    conditions = []
    
    # Get accessible boutiques for this user
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all("Boutique Owner", 
            filters={"email": user_doc.email}, fields=["name"])
        if owner_list:
            # Get all boutiques owned by this owner
            owner_boutiques = frappe.get_all("Boutique Details",
                filters={"owner_name": owner_list[0].name}, fields=["name"])
            if owner_boutiques:
                boutique_names = [f"'{b.name}'" for b in owner_boutiques]
                conditions.append(f"`tabGarment Type`.boutique IN ({','.join(boutique_names)})")
    
    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all("Boutique  Manager",
            filters={"email": user_doc.email}, fields=["name"])
        if manager_list:
            # Get boutiques managed by this manager
            managed_boutiques = frappe.get_all("Boutique Details",
                filters={"manager": manager_list[0].name}, fields=["name"])
            if managed_boutiques:
                boutique_names = [f"'{b.name}'" for b in managed_boutiques]
                conditions.append(f"`tabGarment Type`.boutique IN ({','.join(boutique_names)})")
    
    # Return combined conditions
    if len(conditions) > 1:
        return f"({' OR '.join(conditions)})"
    elif len(conditions) == 1:
        return conditions[0]
    else:
        return "1 = 0"  # No access