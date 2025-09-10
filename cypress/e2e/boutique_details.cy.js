describe("Boutique Details Doctype Test", () => {
  it("logs in and opens Boutique Details list", () => {
    cy.login("owner1000@gmail.com", "new@123");
    cy.visit("/app/boutique-details");
    cy.contains("Boutique Details").should("be.visible");
  });
});
