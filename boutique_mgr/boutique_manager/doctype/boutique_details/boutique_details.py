import frappe
from frappe.model.document import Document
from frappe.utils import cint  # ✅ Required to convert string to int safely

class BoutiqueDetails(Document):

    def before_insert(self):
        # Validate owner permission - Boutique Owners can only create boutiques for themselves
        self.validate_owner_permission()
        
        # Set the document owner to current user for if_owner permission to work
        current_user = frappe.session.user
        user_roles = frappe.get_roles(current_user)
        
        if "Boutique Owner" in user_roles:
            # For Boutique Owners, set them as the document owner
            self.owner = current_user
        
        # Restrict boutique owner limit dynamically from boutique_limit field
        try:
            owner_doc = frappe.get_doc("Boutique Owner", self.owner_name)
        except frappe.DoesNotExistError:
            frappe.throw(f"Boutique Owner '{self.owner_name}' not found. Please select a valid Boutique Owner.")

        # Get boutique limit from the owner document
        boutique_limit = cint(owner_doc.boutique_limit or 0)

        # Count existing boutiques under the same owner
        existing_count = frappe.db.count("Boutique Details", {"owner_name": self.owner_name})

        # Check against the allowed limit
        if boutique_limit and existing_count >= boutique_limit:
            frappe.throw(f"Cannot create more boutiques. Limit of {boutique_limit} reached for this owner.")

    def validate_owner_permission(self):
        """Ensure Boutique Owners can only create boutiques for themselves"""
        current_user = frappe.session.user
        user_roles = frappe.get_roles(current_user)
        
        # Skip validation for System Manager and Boutique Admin
        if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
            return
        
        # For Boutique Owners, they can only create boutiques for themselves
        if "Boutique Owner" in user_roles:
            user_doc = frappe.get_doc("User", current_user)
            owner_list = frappe.get_all(
                "Boutique Owner",
                filters={"email": user_doc.email},
                fields=["name"]
            )
            
            if owner_list and owner_list[0].name != self.owner_name:
                frappe.throw("You can only create boutiques for yourself as a Boutique Owner.")
            elif not owner_list:
                frappe.throw("No Boutique Owner record found for your user. Contact administrator.")

    def after_insert(self):
        create_boutique_permissions(self)

    def on_update(self):
        create_boutique_permissions(self)




def create_boutique_permissions(doc):
    # --- OWNER ---
    owner_email = frappe.get_value("Boutique Owner", doc.owner_name, "email")
    owner_user = None
    if owner_email:
        owner_user = frappe.db.get_value("User", {"email": owner_email}, "name")

    # --- MANAGER ---
    manager_email = frappe.get_value("Boutique  Manager", doc.manager, "email")  # double space respected
    manager_user = None
    if manager_email:
        manager_user = frappe.db.get_value("User", {"email": manager_email}, "name")

    # Clear old permissions for this boutique
    frappe.db.delete("User Permission", {
        "allow": "Boutique Details",
        "for_value": doc.name
    })

    # Only create User Permissions for non-Boutique Details doctypes
    # Boutique Details creation will be handled by role permissions + server-side validation
    doctypes = ["Customer", "Garment Type", "Boutique Order", "Alteration Details", "Order Item Board", "Boutique Vendor"]

    # Assign permissions to Owner (excluding Boutique Details to allow creation)
    if owner_user:
        for doctype in doctypes:
            frappe.get_doc({
                "doctype": "User Permission",
                "user": owner_user,
                "allow": "Boutique Details",
                "for_value": doc.name,
                "apply_to_all_doctypes": 0,
                "applicable_for": doctype
            }).insert(ignore_permissions=True, ignore_links=True)

    # Assign permissions to Manager (excluding Boutique Details)
    if manager_user:
        for doctype in doctypes:
            frappe.get_doc({
                "doctype": "User Permission",
                "user": manager_user,
                "allow": "Boutique Details",
                "for_value": doc.name,
                "apply_to_all_doctypes": 0,
                "applicable_for": doctype
            }).insert(ignore_permissions=True, ignore_links=True)


def has_permission(doc, user=None, permission_type=None):
    """
    Custom permission logic for Boutique Details
    - Boutique Owners can only see/access their own boutiques
    - Managers can only see/access boutiques they manage
    - Admins can see all
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # Admin access
    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return True
    
    # For new document creation, allow if user has Boutique Owner role
    if not doc or doc.is_new():
        return "Boutique Owner" in user_roles or "Boutique Manager" in user_roles
    
    # For existing documents, check ownership
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if owner_list and owner_list[0].name == doc.owner_name:
            return True
    
    # For managers, check if they manage this boutique
    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all(
            "Boutique  Manager", 
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if manager_list and manager_list[0].name == doc.manager:
            return True
    
    return False

def get_permission_query_conditions(user=None):
    """
    Define query conditions for list view filtering
    - Owners can only see their own boutiques
    - Managers can only see boutiques they manage
    - Admins can see all
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # Admin access - no restrictions
    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return None  # No restrictions
    
    conditions = []
    
    # Boutique Owner - only their own boutiques
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if owner_list:
            conditions.append(f"`tabBoutique Details`.owner_name = '{owner_list[0].name}'")
    
    # Boutique Manager - only boutiques they manage
    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all(
            "Boutique  Manager",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if manager_list:
            conditions.append(f"`tabBoutique Details`.manager = '{manager_list[0].name}'")
    
    # If user has both roles, use OR condition
    if len(conditions) > 1:
        return f"({' OR '.join(conditions)})"
    elif len(conditions) == 1:
        return conditions[0]
    else:
        # User has neither role - no access
        return "1 = 0"

@frappe.whitelist()
def get_boutique_managers(doctype, txt, searchfield, start, page_len, filters):
    """
    Custom query for Boutique Manager link field - filter by owner
    """
    # Get current user context
    current_user = frappe.session.user
    user_roles = frappe.get_roles(current_user)
    
    conditions = []
    values = []
    
    # If Boutique Owner, only show managers they created
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", current_user)
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if owner_list:
            conditions.append("created_by_owner = %s")
            values.append(owner_list[0].name)
    
    # Search filter
    if txt:
        conditions.append("manager_name LIKE %s")
        values.append(f"%{txt}%")
    
    where_clause = " AND ".join(conditions) if conditions else "1=1"
    values.extend([start, page_len])
    
    return frappe.db.sql(f"""
        SELECT name, manager_name, email
        FROM `tabBoutique  Manager`
        WHERE {where_clause}
        ORDER BY manager_name
        LIMIT %s, %s
    """, values)
