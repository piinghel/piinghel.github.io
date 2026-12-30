(() => {
  const panel = document.getElementById('portfolio-breadth');
  const results = JSON.parse(panel.querySelector('#equity-portfolio-data').textContent);
  const table = panel.querySelector('table');
  const metric = panel.querySelector('[name="metric"]');
  const dates = Array.from(panel.querySelectorAll('[name="period"]'));
  const period = panel.querySelector('[name="window"]');
  const all = panel.querySelector('#all-measures');

  function render() {
    const breadth = results[panel.querySelector('[name="equity-breadth"]:checked').value];
    panel.querySelector('.equity-measure').hidden = all.checked;
    panel.querySelector('.equity-window').hidden = !all.checked;
    table.querySelector('.equity-dates').hidden = all.checked;
    table.querySelector('.equity-metrics').hidden = !all.checked;
    table.classList.toggle('show-metrics', all.checked);
    const [left, right] = dates.map(select => {
      const sample = breadth.periods[select.value];
      select.previousElementSibling.textContent = sample.label;
      return sample;
    });
    const sample = all.checked ? breadth.periods[period.value] : left;
    const second = new Map(right.rows.map(row => [row.model, row.metrics]));
    const body = table.tBodies[0];
    body.replaceChildren();
    for (const {model, metrics} of sample.rows) {
      const row = body.insertRow();
      const name = document.createElement('th');
      name.scope = 'row';
      name.textContent = model;
      row.append(name);
      const [grossReturn, grossSharpe, netReturn, volatility, netSharpe, turnover] = metrics;
      const values = all.checked
        ? [grossSharpe, netSharpe, grossReturn, netReturn, volatility, turnover]
        : [metrics[metric.value], second.get(model)[metric.value]];
      for (const value of values) row.insertCell().textContent = value;
    }
    const measure = all.checked ? 'All measures, ' + sample.label : metric.selectedOptions[0].textContent;
    table.removeAttribute('aria-labelledby');
    table.setAttribute('aria-label', measure + ', ' + breadth.count + ' candidates per side');
  }

  render();
  panel.querySelectorAll('.equity-static').forEach(element => element.hidden = true);
  panel.querySelectorAll('.equity-options, select').forEach(element => element.hidden = false);
  panel.addEventListener('change', event => {
    if (dates.includes(event.target)) period.value = event.target.value;
    render();
  });
})();
