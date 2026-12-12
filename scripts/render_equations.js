async (formulas) => {
  // Share glyphs within one article. Each page must work on its own.
  const output = MathJax.startup.output;
  output.clearFontCache();
  const rendered = {};
  for (const [source, tex] of Object.entries(formulas)) {
    const display = source.startsWith("\\[");
    const container = await MathJax.tex2svgPromise(tex, {display});
    const svg = container.querySelector("svg");
    const math = container.querySelector("math");
    if (!svg || !math || container.querySelector('merror, [data-mjx-error], [fill="red"]')) {
      throw new Error("Cannot render " + tex);
    }
    svg.removeAttribute("role");
    const classes = display ? "equation display" : "equation";
    rendered[source] = '<span class="' + classes + '">' + svg.outerHTML +
      '<span class="math-accessible">' + math.outerHTML + '</span></span>';
  }
  return {glyphs: output.fontCache.getCache().outerHTML, formulas: rendered};
}
