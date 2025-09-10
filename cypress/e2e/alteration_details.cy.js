describe("Alteration Details Doctype Test", () => {
  it("logs in and opens Alteration Details list", () => {
    cy.login("owner1000@gmail.com", "new@123");
    cy.visit("/app/alteration-details");
    cy.contains("Alteration Details").should("be.visible");
  });
});
