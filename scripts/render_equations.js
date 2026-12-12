async (formulas) => {
  const rendered = {};
  for (const [source, tex] of Object.entries(formulas)) {
    const display = source.startsWith("\\[");
    const container = await MathJax.tex2svgPromise(tex, {display});
    const svg = container.querySelector("svg");
    if (!svg || svg.querySelector('[data-mml-node="merror"], [data-mjx-error], [fill="red"]')) {
      throw new Error("Cannot render " + tex);
    }
    svg.setAttribute("aria-hidden", "true");
    svg.removeAttribute("role");
    const math = await MathJax.tex2mmlPromise(tex, {display});
    const classes = display ? "equation display" : "equation";
    rendered[source] = '<span class="' + classes + '">' + svg.outerHTML +
      '<span class="math-accessible">' + math + '</span></span>';
  }
  return rendered;
}
