// Synthetic readings only. No Home Assistant or network required.
const assert = require("node:assert/strict");
let Panel;
global.customElements = {get: () => undefined, define: (_, ctor) => { Panel = ctor; }};
global.HTMLElement = class {
  attachShadow() { this.shadowRoot = { addEventListener() {} }; }
};
require("../examples/heat-pump-panel.js");
for (const panel of ["water", "plant", "curve", "modes", "energy"]) {
  const card = new Panel();
  card.setConfig({ panel, prefix: "sample", entities: { leaving_water: "sensor.test_supply" } });
  assert.equal(card.idFor("leaving_water"), "sensor.test_supply");
  assert.equal(card.idFor("internal_pump"), "binary_sensor.sample_internal_pump");
  assert.equal(card.idFor("returning_water"), "sensor.sample_returning_water");
  card.hass = { states: {}, config: {time_zone:"UTC"} };
  assert.equal(card.stale, true);
  card.hass = { states: {
    "sensor.sample_last_reading": {state:new Date().toISOString()},
    "sensor.test_supply": {state:"32"},
    "sensor.sample_returning_water": {state:"28"}
  }, config: {time_zone:"UTC"} };
  assert.equal(card.stale, false);
  assert.match(card.shadowRoot.innerHTML, /<ha-card>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML, /NaN|undefined|Infinity/);
  if (panel === "water") assert.match(card.shadowRoot.innerHTML, /32/);
  console.log(panel, "OK");
}
