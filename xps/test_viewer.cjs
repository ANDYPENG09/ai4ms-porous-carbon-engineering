// Offline smoke test. The minimal DOM exercises the imported tables and labels, not canvas pixels.
const assert = require('node:assert/strict');
const {test} = require('node:test');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');

function viewer() {
  const html = readFileSync(join(__dirname, 'index.html'), 'utf8');
  const elements = new Map();
  const element = () => ({
    style: {}, children: [], addEventListener() {}, setAttribute() {},
    append(...items) { this.children.push(...items); },
    prepend(...items) { this.children.unshift(...items); },
    replaceChildren() { this.children = []; }
  });
  const document = {
    createElement: element, createTextNode: text => text,
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, element());
      return elements.get(id);
    }
  };
  const context = vm.createContext({document, ResizeObserver: class {observe() {}}});
  vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
  return vm.runInContext('({demo, parseCSV, fromCSV, $, show(d){data=d;selected=d.initial;render();}})', context);
}

function fixture() {
  const tables = new Map([
    ['sample_metadata.csv', []], ['element_quantification.csv', []], ['nominal_components.csv', []],
    ['N1s_point_data.csv', []], ['sensitivity_models.csv', []]
  ]);
  for (const sample of ['01', '02']) {
    const acid = sample === '02';
    tables.get('sample_metadata.csv').push({original_sample_number: sample,
      sample_name: acid ? 'S-Acid' : 'S', acid_treatment: acid ? 'yes' : '', carbon_support: 'Demo-C'});
    tables.get('element_quantification.csv').push({sample, element_region: 'N1s', instrument_at_pct: '1.5'});
    tables.get('nominal_components.csv').push({sample, candidate_code: 'PN', center_eV: '398',
      FWHM_eV: '1', N1s_area_pct: '100', near_bound: 'False'});
    for (const e of ['397','398','399']) {
      tables.get('N1s_point_data.csv').push({sample, binding_energy_calibrated_eV: e, measured_cps: '2',
        effective_background_cps: '1', fit_cps: '2', residual_cps: '0', in_fit: 'True', PN_net_cps: '1'});
    }
    tables.get('sensitivity_models.csv').push({sample, selected_peak_count: 'True', num_peaks: '1'});
  }
  return tables;
}

test('synthetic startup and imported support, unknown model agreement', () => {
  const app = viewer();
  assert.equal(app.$('sample-list').children.length, 4);
  const tables = fixture();
  tables.get('sensitivity_models.csv')[0].num_peaks = '2';
  app.show(app.fromCSV(tables));
  assert.equal(app.$('sample-list').children.length, 2);
  assert.match(app.$('comparison').textContent, /Demo-C/);
  assert.equal(app.$('fit-note').className, 'note');
  app.show(app.demo());
  assert.equal(app.$('source').textContent, '合成示例');
});

test('CSV accepts quoted names and rejects missing or repeated columns', () => {
  const {parseCSV} = viewer();
  const name = 'sample_metadata.csv';
  const header = 'original_sample_number,sample_name,carbon_support,acid_treatment';
  assert.equal(parseCSV(header+'\n01,"demo, 1",C,', name)[0].sample_name, 'demo, 1');
  assert.throws(() => parseCSV(header+',sample_name', name));
  assert.throws(() => parseCSV('sample_name', name));
});

test('reject ambiguous N1s, orphan samples, repeated component codes and invalid widths', () => {
  const {fromCSV} = viewer();
  const tables = fixture();
  const q = tables.get('element_quantification.csv');
  q.push(q[0]);
  assert.throws(() => fromCSV(tables));
  q.pop();
  q.push({...q[0], sample: '03'});
  assert.throws(() => fromCSV(tables));
  q.pop();
  const p = tables.get('nominal_components.csv');
  p[0].N1s_area_pct = '50';
  p.push(p[0]);
  assert.throws(() => fromCSV(tables));
  p.pop();
  p[0].N1s_area_pct = '100';
  p[0].FWHM_eV = '0';
  assert.throws(() => fromCSV(tables));
});
