import frappe

def check_field_definitions():
    """Check if boutique field definitions are updated correctly"""
    
    print("=== Checking Field Definitions ===\n")
    
    # Check Customer boutique field
    print("Customer boutique field definition:")
    customer_meta = frappe.get_meta("Customer")
    boutique_field = customer_meta.get_field("boutique")
    if boutique_field:
        print(f"  Required: {boutique_field.reqd}")
        print(f"  Field Type: {boutique_field.fieldtype}")
        print(f"  Options: {boutique_field.options}")
    else:
        print("  ❌ Boutique field not found in Customer doctype")
    
    print()
    
    # Check Garment Type boutique field
    print("Garment Type boutique field definition:")
    garment_meta = frappe.get_meta("Garment Type")
    boutique_field = garment_meta.get_field("boutique")
    if boutique_field:
        print(f"  Required: {boutique_field.reqd}")
        print(f"  Field Type: {boutique_field.fieldtype}")
        print(f"  Options: {boutique_field.options}")
    else:
        print("  ❌ Boutique field not found in Garment Type doctype")

def reload_doctypes():
    """Reload doctypes to refresh field definitions"""
    
    print("\n=== Reloading DocTypes ===")
    
    try:
        # Clear cache for these doctypes
        frappe.clear_cache(doctype="Customer")
        frappe.clear_cache(doctype="Garment Type")
        
        # Reload doctype definitions
        frappe.reload_doctype("Customer")
        frappe.reload_doctype("Garment Type")
        
        print("✅ DocTypes reloaded successfully")
        
        # Check again after reload
        check_field_definitions()
        
    except Exception as e:
        print(f"❌ Error reloading doctypes: {str(e)}")

def execute():
    """Main execution function"""
    check_field_definitions()
    reload_doctypes()