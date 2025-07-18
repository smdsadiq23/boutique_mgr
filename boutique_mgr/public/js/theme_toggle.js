function loadTheme(theme) {
    const existing = document.getElementById("theme-css");
    if (existing) existing.remove();

    const link = document.createElement("link");
    link.id = "theme-css";
    link.rel = "stylesheet";
    link.href = `/assets/boutique_mgr/css/${theme}.css`;
    document.head.appendChild(link);
}

function createThemeToggleButton() {
    const currentTheme = "light" || localStorage.getItem("appTheme") || "light";
    loadTheme(currentTheme);

    // const $toolbar = $('.navbar-nav');
    // if ($toolbar.find('#theme-toggle').length) return;

    // const btn = $(`
    //     <li id="theme-toggle" class="dropdown">
    //         <a class="dropdown-toggle no-ul" title="Toggle Theme" role="button" style="cursor:pointer">
    //             ${currentTheme === "light" ? "🌙" : "☀️"}
    //         </a>
    //     </li>
    // `);

    // btn.on('click', function () {
    //     const current = localStorage.getItem("appTheme") || "light";
    //     const next = current === "light" ? "dark" : "light";
    //     localStorage.setItem("appTheme", next);
    //     loadTheme(next);
    //     $(this).find('a').html(next === "light" ? "🌙" : "☀️");
    // });

    // $toolbar.prepend(btn);
}

// Wait for toolbar to be available in Frappe Desk
$(document).ready(() => {
    const waitForToolbar = setInterval(() => {
        if ($('.navbar-nav').length) {
            clearInterval(waitForToolbar);
            createThemeToggleButton();
        }
    }, 100);
});
