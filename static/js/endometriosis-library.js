// Progressive enhancement only: the library remains usable without JavaScript.
document.addEventListener("DOMContentLoaded", () => {
  const search = document.querySelector('input[name="q"]');
  if (!search) return;
  search.setAttribute("autocomplete", "off");
});
