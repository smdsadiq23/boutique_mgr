// ***********************************************
// This example commands.js shows you how to
// create various custom commands and overwrite
// existing commands.
//
// For more comprehensive examples of custom
// commands please read more here:
// https://on.cypress.io/custom-commands
// ***********************************************
//
//
// -- This is a parent command --
// Cypress.Commands.add('login', (email, password) => { ... })
//
//
// -- This is a child command --
// Cypress.Commands.add('drag', { prevSubject: 'element'}, (subject, options) => { ... })
//
//
// -- This is a dual command --
// Cypress.Commands.add('dismiss', { prevSubject: 'optional'}, (subject, options) => { ... })
//
//
// -- This will overwrite an existing command --
// Cypress.Commands.overwrite('visit', (originalFn, url, options) => { ... })

// Command to login via Frappe API
Cypress.Commands.add("login", (username, password) => {
  cy.log("Base URL: " + Cypress.config("baseUrl"));  // debug log
  cy.request("POST", `${Cypress.config("baseUrl")}/api/method/login`, {
    usr: username,
    pwd: password,
  }).then((resp) => {
    expect(resp.status).to.eq(200);
  });
});



