(() => {
  const panel = document.getElementById('portfolio-breadth');
  const results = JSON.parse(panel.querySelector('#equity-portfolio-data').textContent);
  const table = panel.querySelector('table');
  const metric = panel.querySelector('[name="metric"]');
  const dates = Array.from(panel.querySelectorAll('[name="period"]'));

  function render() {
    const breadth = results[panel.querySelector('input:checked').value];
    const [left, right] = dates.map(select => {
      const period = breadth.periods[select.value];
      select.previousElementSibling.textContent = period.label;
      return period;
    });
    const second = new Map(right.rows.map(row => [row.model, row.metrics]));
    const body = table.tBodies[0];
    body.replaceChildren();
    for (const {model, metrics} of left.rows) {
      const row = body.insertRow();
      const name = document.createElement('th');
      name.scope = 'row';
      name.textContent = model;
      row.append(name);
      row.insertCell().textContent = metrics[metric.value];
      row.insertCell().textContent = second.get(model)[metric.value];
    }
    const measure = metric.selectedOptions[0].textContent;
    table.removeAttribute('aria-labelledby');
    table.setAttribute('aria-label', measure + ', ' + breadth.count + ' candidates per side');
  }

  render();
  panel.querySelectorAll('.equity-static').forEach(element => element.hidden = true);
  panel.querySelectorAll('.equity-options, select').forEach(element => element.hidden = false);
  panel.addEventListener('change', render);
})();
