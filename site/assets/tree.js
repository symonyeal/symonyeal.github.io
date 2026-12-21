// Crate selection: pressing a crate marks the projects whose data-crates name it and dims the rest.
// Pressing it again, or Escape, clears the selection. Without script the page loses only this marking.
(() => {
  const B = [...document.querySelectorAll(".crate")], N = [...document.querySelectorAll(".app .tree .node")];
  const set = (c) => {
    B.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.crate === c)));
    N.forEach((n) => {
      const on = c && n.dataset.crates.split(" ").includes(c);
      n.classList.toggle("on", Boolean(on));
      n.classList.toggle("dim", Boolean(c) && !on);
    });
  };
  B.forEach((b) => b.addEventListener("click", () => set(b.getAttribute("aria-pressed") === "true" ? null : b.dataset.crate)));
  document.addEventListener("keydown", (k) => { if (k.key === "Escape") set(null); });
})();
