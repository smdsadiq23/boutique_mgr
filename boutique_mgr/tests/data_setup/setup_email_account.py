import frappe

def setup_dummy_email_account():
    """Create a dummy email account for outgoing emails"""
    
    print("=== Setting up Dummy Email Account ===")
    
    try:
        # Check if email account already exists
        if frappe.db.exists("Email Account", "Boutique Default"):
            print("Email account 'Boutique Default' already exists")
            existing = frappe.get_doc("Email Account", "Boutique Default")
            existing.default_outgoing = 1
            existing.enable_outgoing = 1
            existing.save(ignore_permissions=True)
            print("✅ Updated existing email account as default outgoing")
        else:
            # Create new email account by directly inserting to database to avoid validation
            frappe.db.sql("""
                INSERT INTO `tabEmail Account` (
                    name, email_id, email_account_name, service,
                    smtp_server, smtp_port, use_tls, use_ssl,
                    default_outgoing, enable_outgoing, no_smtp_authentication,
                    creation, modified, modified_by, owner, docstatus
                ) VALUES (
                    'Boutique Default', 'noreply@boutique.local', 'Boutique Default', 'Custom',
                    'localhost', 25, 0, 0,
                    1, 1, 1,
                    NOW(), NOW(), 'Administrator', 'Administrator', 0
                )
            """)
            
            print("✅ Created dummy email account: Boutique Default")
        
        frappe.db.commit()
        print("✅ Email account setup completed")
        
    except Exception as e:
        print(f"❌ Error setting up email account: {str(e)}")

def check_email_settings():
    """Check current email settings"""
    
    print("\n=== Current Email Settings ===")
    
    # Get default outgoing email account
    default_outgoing = frappe.db.get_value("Email Account", 
        {"default_outgoing": 1}, ["name", "email_id", "enable_outgoing"])
    
    if default_outgoing:
        print(f"✅ Default outgoing email: {default_outgoing[0]} ({default_outgoing[1]})")
        print(f"   Enabled: {default_outgoing[2]}")
    else:
        print("❌ No default outgoing email account found")
    
    # List all email accounts
    all_accounts = frappe.get_all("Email Account", 
        fields=["name", "email_id", "default_outgoing", "enable_outgoing"])
    
    print(f"\nAll email accounts ({len(all_accounts)}):")
    for account in all_accounts:
        status = []
        if account.default_outgoing:
            status.append("Default Outgoing")
        if account.enable_outgoing:
            status.append("Outgoing Enabled")
        status_str = ", ".join(status) if status else "Inactive"
        print(f"  - {account.name} ({account.email_id}) - {status_str}")

def execute():
    """Main execution function"""
    setup_dummy_email_account()
    check_email_settings()