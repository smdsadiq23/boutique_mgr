# Copyright (c) 2025, Sada and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
import re

class BoutiqueVendor(Document):
    def validate(self):
        self.validate_phone_number()
        self.validate_email_id()

    def validate_phone_number(self):
        if self.phone_number:
            if not re.fullmatch(r"\d{10}", self.phone_number):
                frappe.throw("Phone Number must be exactly 10 digits long.")

    def validate_email_id(self):
        if self.email_id:
            if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", self.email_id):
                frappe.throw("Please enter a valid Email ID.")

