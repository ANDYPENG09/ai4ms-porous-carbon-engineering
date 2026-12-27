// Run only the pinned XRD-FileConventor script. XY comes from the verified archive on stdin.
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const {createHash} = require('node:crypto');

const html = fs.readFileSync(process.argv[2]);
const digest = createHash('sha256').update(html).digest('hex');
if (digest !== 'f6eeb6ad093e5d2a115a9e9ce56be4aedd8946145da41233201a82d5e3d5d364') {
  throw new Error('Expected XRD-FileConventor.html at d01425c53dd4a963a0b0d3d5b630ca3ac0361a85');
}

// Stub the idle chart and listeners. Use the real XY reader and writer.
const element = {
  addEventListener() {},
  getBoundingClientRect: () => ({width: 800}),
  getContext: () => ({setTransform() {}, clearRect() {}, fillRect() {}, fillText() {}})
};
const app = {window: element, document: {getElementById: () => element}};
vm.runInNewContext(html.toString().match(/<script>([\s\S]*?)<\/script>/)[1], app);
app.D = app.parseFile('Zn polymer_exported.xy', fs.readFileSync(0, 'utf8'));
process.stdout.write(app.writers.xy().text);
