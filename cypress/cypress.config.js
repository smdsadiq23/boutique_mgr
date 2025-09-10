// cypress.config.js
const { defineConfig } = require('cypress');

module.exports = defineConfig({
  e2e: {
    baseUrl: "http://127.0.0.1:8004",
    supportFile: "cypress/support/e2e.js",  // Cypress v14 support file
    specPattern: "cypress/e2e/**/*.cy.{js,jsx,ts,tsx}", // test file pattern
  },
});
