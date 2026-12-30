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

// The optional Advisor card must work without the panel resource or a live pump.
require("../examples/heat-pump-advisor.js");
const advisor=new Panel();
advisor.setConfig({prefix:"lab",entities:{assessment:"sensor.other"}});
assert.equal(advisor.id("assessment"),"sensor.other");
advisor.hass={language:"en",states:{}};
assert.match(advisor.shadowRoot.innerHTML,/Unavailable/);
assert.doesNotMatch(advisor.shadowRoot.innerHTML,/NaN|undefined|Infinity/);
const demo={};
for(const [i,key] of ["cold_weather","middle_range","mild_weather"].entries()){
  demo[advisor.id(key)]={state:["collecting","keep","review_lower"][i],attributes:{
    days:6,hours:15,curve:9,room_target_c:22,review_point:2,agreeing_days:5,
    outdoor_point_c:i*9,water_point_c:33-i*4,median_room_error_c:0.7
  }};
}
advisor.hass={language:"el",states:demo};
assert.match(advisor.shadowRoot.innerHTML,/Εξέτασε χαμηλότερη/);
assert.match(advisor.shadowRoot.innerHTML,/5 από 6/);
assert.match(advisor.shadowRoot.innerHTML,/<svg/);
demo[advisor.id("mild_weather")].state="unavailable";
advisor.hass={language:"en",states:demo};
assert.doesNotMatch(advisor.shadowRoot.innerHTML,/<svg|Consider lower/);
console.log("advisor OK");
const coverage=advisor.coverageView({coverage:{used_h:12.99,excluded_h:9.33,reasons_h:{long_open:3.18}},reference_quality:"stale",prolonged_open:true,open_minutes:82,evidence:"ambiguous"},en=>en);
for (const part of ["12.99 h","9.33 h","3.18 h","Stale","82 min","Cause uncertain"]) assert.ok(coverage.includes(part));
assert.equal(advisor.coverageView({},en=>en),"");
