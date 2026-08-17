// StreakKeeper — small progressive-enhancement script. No framework, no build step.

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav__toggle");
  const links = document.querySelector(".nav__links");
  if (toggle && links) {
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  function getCookie(name) {
    const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
    return match ? decodeURIComponent(match[2]) : null;
  }
  const csrftoken = getCookie("csrftoken");

  document.querySelectorAll("[data-checkin-toggle]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.dataset.checkinToggle;
      btn.disabled = true;
      try {
        const res = await fetch(url, {
          method: "POST",
          headers: {
            "X-CSRFToken": csrftoken,
            "X-Requested-With": "XMLHttpRequest",
            Accept: "application/json",
          },
        });
        if (!res.ok) throw new Error("Request failed");
        const data = await res.json();

        btn.classList.toggle("is-checked", data.checked);
        const checkedLabel = btn.dataset.labelChecked ?? "✓";
        const uncheckedLabel = btn.dataset.labelUnchecked ?? "";
        btn.textContent = data.checked ? checkedLabel : uncheckedLabel;
        btn.setAttribute("aria-pressed", data.checked ? "true" : "false");

        const streakEl = document.querySelector(`[data-streak-for="${btn.dataset.habitId}"]`);
        if (streakEl) {
          streakEl.textContent = data.streak === 1 ? "1 day" : `${data.streak} days`;
        }
      } catch (err) {
        // Fall back to a normal form submit if the fetch failed for any reason.
        const form = btn.closest("form");
        if (form) form.submit();
      } finally {
        btn.disabled = false;
      }
    });
  });
});
