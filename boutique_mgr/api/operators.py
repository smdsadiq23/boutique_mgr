import frappe
from frappe import _
import json

# Get all operators
@frappe.whitelist(allow_guest=True)
def get_operators():
    ops = frappe.get_all(
        "Operator",
        fields=[
           "name","name1", "email", "mobile", "gender",
            "target","passcode","bonus", "incentive"
        ],
        order_by="modified desc"
    )

    result = []
    for op in ops:
        doc = frappe.get_doc("Operator", op.name)
        roles = [r.role for r in doc.roles]
        result.append({
            **op,
            "roles": roles or []
        })

    return {"data": result}

# Get single operator
@frappe.whitelist(allow_guest=True)
def get_operator(name):
    doc = frappe.get_doc("Operator", name)
    data = doc.as_dict()
    data["roles"] = [r.role for r in doc.roles]
    return {"data": data}

# Create / Update Operator
from frappe.utils.password import update_password
@frappe.whitelist(allow_guest=True)
def create_or_update_operator(**kwargs):
    try:
        raw = frappe.local.request.get_data(as_text=True) or ""
        try:
            payload = json.loads(raw) if raw.strip() else None
        except Exception:
            payload = None

        if not payload:
            payload = frappe._dict(kwargs)

        data = frappe._dict(payload or {})

        name_label = data.get("name1") or data.get("name") or data.get("full_name")
        email = data.get("email")
        passcode = data.get("passcode")

        if not name_label:
            frappe.throw(_("Operator name is required"))
        if not email:
            frappe.throw(_("Operator email is required"))
        if not passcode:
            frappe.throw(_("Operator passcode is required"))

        #OPERATOR 
        operator_id = data.get("operator_id")
        if operator_id and frappe.db.exists("Operator", operator_id):
            op = frappe.get_doc("Operator", operator_id)
        else:
            op = frappe.new_doc("Operator")

        op.name1 = name_label
        op.email = email
        op.mobile = data.get("mobile")
        op.gender = data.get("gender")
        op.target = data.get("target")
        op.passcode = passcode
        op.bonus = data.get("bonus")
        op.incentive = data.get("incentive")

        roles_list = data.get("roles") or []
        if isinstance(roles_list, str):
            roles_list = [r.strip() for r in roles_list.split(",") if r.strip()]

        op.roles = []
        for r in roles_list:
            op.append("roles", {"role": r})

        op.save(ignore_permissions=True)

        #USER 
        if not frappe.db.exists("User", email):
            user = frappe.get_doc({
                "doctype": "User",
                "email": email,
                "first_name": name_label,
                "enabled": 1,
                "send_welcome_email": 0,
                "user_type": "System User",
                "roles": [
                    {"role": "Operator"}  
                ]
            })
            user.insert(ignore_permissions=True)
        else:
            user = frappe.get_doc("User", email)
            user.enabled = 1
            user.first_name = name_label
            user.save(ignore_permissions=True)

        # Correct password setting
        update_password(user=user.name, pwd=passcode)

        frappe.db.commit()

        return {
            "status": "success",
            "message": "Operator + User created successfully",
            "operator_id": op.name,
            "user": user.name
        }

    except Exception as e:
        frappe.logger().error(f"Operator Creation Failed: {str(e)}")
        frappe.throw(_("Failed to create/update operator: {0}").format(str(e)))

# Delete Operator
@frappe.whitelist()
def delete_operator(name):
    try:
        op = frappe.get_doc("Operator", name)
        user_email = op.email
    except Exception:
        user_email = None

    frappe.delete_doc("Operator", name, force=True, ignore_permissions=True)

    # Disable linked user
    if user_email and frappe.db.exists("User", user_email):
        user = frappe.get_doc("User", user_email)
        user.enabled = 0
        user.save(ignore_permissions=True)

    frappe.db.commit()
    return {"status": "deleted", "name": name}

@frappe.whitelist()
def get_logged_operator():
    email = frappe.session.user

    # Not logged in
    if not email or email == "Guest":
        return {
            "is_operator": False,
            "roles": []
        }

    #CHECK ONLY OPERATOR DOCTYPE
    operator_name = frappe.db.get_value(
        "Operator",
        {"email": email},
        "name"
    )

    #MAIN LOGIN (ADMIN / SYSTEM USER)
    if not operator_name:
        return {
            "is_operator": False,
            "roles": []
        }

    # ✅ OPERATOR LOGIN
    doc = frappe.get_doc("Operator", operator_name)

    return {
        "is_operator": True,
        "operator_id": doc.name,
        "name": doc.name1,
        "email": doc.email,
        "roles": [r.role for r in doc.roles]
    }
