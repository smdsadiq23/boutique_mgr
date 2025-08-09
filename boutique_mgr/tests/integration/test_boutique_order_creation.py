import frappe

def test_boutique_order_creation():
    """Test creating a Boutique Order to verify email error is resolved"""
    
    print("=== Testing Boutique Order Creation ===\n")
    
    try:
        # Switch to owner1@test.com to test order creation
        frappe.set_user("owner1@test.com")
        
        # Get owner's boutiques
        owner_boutiques = frappe.get_all("Boutique Details", 
            filters={"owner_name": "Owner 1"}, 
            fields=["name", "botique_name"])
        
        if owner_boutiques:
            boutique = owner_boutiques[0]
            print(f"Testing order creation for boutique: {boutique.botique_name}")
            
            # Get a customer for this boutique (or create if none exists)
            customers = frappe.get_all("Customer", 
                filters={"boutique": boutique.name}, 
                fields=["name", "customer_name"])
            
            customer = None
            if customers:
                customer = customers[0]
                print(f"Using existing customer: {customer.customer_name}")
            else:
                # Create a test customer first
                test_customer = frappe.get_doc({
                    "doctype": "Customer",
                    "customer_name": "Test Customer",
                    "phone_number": "9876543210",
                    "email": "test@customer.com",
                    "boutique": boutique.name
                })
                test_customer.insert(ignore_permissions=True)
                customer = {"name": test_customer.name, "customer_name": test_customer.customer_name}
                print(f"Created test customer: {customer['customer_name']}")
            
            # Get or create a garment type for this boutique
            garment_types = frappe.get_all("Garment Type", 
                filters={"boutique": boutique.name}, 
                fields=["name", "garment_type_name"])
            
            garment_type = None
            if garment_types:
                garment_type = garment_types[0]
                print(f"Using existing garment type: {garment_type.garment_type_name}")
            else:
                # Create a test garment type
                test_garment = frappe.get_doc({
                    "doctype": "Garment Type",
                    "garment_type_name": "Test Shirt",
                    "boutique": boutique.name
                })
                test_garment.insert(ignore_permissions=True)
                garment_type = {"name": test_garment.name, "garment_type_name": test_garment.garment_type_name}
                print(f"Created test garment type: {garment_type['garment_type_name']}")
            
            # Create a test boutique order with all required fields
            order = frappe.get_doc({
                "doctype": "Boutique Order",
                "customer": customer["name"],
                "boutique": boutique.name,
                "order_number": "TEST-001",
                "order_date": frappe.utils.today(),
                "delivery_date": frappe.utils.add_days(frappe.utils.today(), 7),
                "status": "Draft",
                "order_items": [
                    {
                        "garment_type": garment_type["name"],
                        "quantity": 1,
                        "price_per_quantity": 1000,
                        "total_amount": 1000
                    }
                ]
            })
            
            order.insert(ignore_permissions=True)
            print(f"✅ Successfully created Boutique Order: {order.name}")
            
            # Check if order was created with proper boutique assignment
            created_order = frappe.get_doc("Boutique Order", order.name)
            print(f"   Order Number: {created_order.order_number}")
            print(f"   Customer: {created_order.customer}")
            print(f"   Boutique: {created_order.boutique}")
            print(f"   Status: {created_order.status}")
            
            frappe.db.commit()
            
        else:
            print("❌ No boutiques found for Owner 1")
            
    except Exception as e:
        print(f"❌ Error creating Boutique Order: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Reset to Administrator
        frappe.set_user("Administrator")

def test_email_notification():
    """Test if email notifications work without throwing errors"""
    
    print("\n=== Testing Email Notification ===")
    
    try:
        # Check if we can send a test email (this should not fail now)
        frappe.sendmail(
            recipients=["test@example.com"],
            subject="Test Email",
            message="This is a test email to verify email account setup",
            now=False  # Don't actually send, just queue
        )
        print("✅ Email queuing works without errors")
        
    except Exception as e:
        print(f"❌ Email error: {str(e)}")

def execute():
    """Main execution function"""
    test_boutique_order_creation()
    test_email_notification()