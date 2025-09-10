describe("Boutique App - Boutique Order Tests", () => {

  beforeEach(() => {
    cy.login("owner1000@gmail.com", "new@123");
    cy.visit("/app/boutique-order");
    cy.contains("Boutique Order").should("be.visible");
  });

  it("opens the New Boutique Order form", () => {
    cy.contains("New")
      .should("be.visible")
      .should("not.have.css", "pointer-events", "none") 
      .click();

    cy.url().should("include", "/app/boutique-order/new-boutique-order");
    cy.get("h1").should("contain.text", "New Boutique Order");
  });

  it("creates a Boutique Order with mandatory fields", () => {
    cy.contains("New")
      .should("be.visible")
      .should("not.have.css", "pointer-events", "none")
      .click();

    cy.get('[data-fieldname="customer"] input').type("Test Customer{enter}");
    cy.get('[data-fieldname="boutique"] input').type("Test Boutique{enter}");
    cy.get('[data-fieldname="order_date"] input').clear().type("2025-09-10");
    cy.get('[data-fieldname="delivery_date"] input').clear().type("2025-09-15");

    cy.contains("Save").click();
    cy.get(".indicator-pill.green").should("contain.text", "Draft");
  });

  it("validates delivery date must be after order date", () => {
    cy.contains("New")
      .should("be.visible")
      .should("not.have.css", "pointer-events", "none")
      .click();

    cy.get('[data-fieldname="customer"] input').type("Test Customer{enter}");
    cy.get('[data-fieldname="boutique"] input').type("Test Boutique{enter}");
    cy.get('[data-fieldname="order_date"] input').clear().type("2025-09-10");
    cy.get('[data-fieldname="delivery_date"] input').clear().type("2025-09-05");

    cy.contains("Save").click();
    cy.get(".msgprint").should("contain.text", "Delivery Date must be after Order Date.");
  });

});
