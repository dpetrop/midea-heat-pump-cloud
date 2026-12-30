// version: 7
// last_modified: 2026-12-31
// Standalone Lovelace card. No cloud requests or appliance actions.
const bands = ["cold_weather", "middle_range", "mild_weather"];
const colors = {keep:"#52dfc2", collecting:"#83caff", review_lower:"#ffb572", review_higher:"#ffb572"};
const basic=["dwelling", "area", "emitter", "schedule", "controller", "drafts"];
const groups=[["dwelling", "area", "height", "built", "insulation", "glazing", "walls", "facade", "material", "frame", "orientation", "shading", "above", "below", "roof_insulated", "floor_insulated", "thermal_break", "low_e", "argon", "thickness", "ach", "design_delta", "wall_area", "wall_u", "window_area", "window_u", "floor_area", "floor_u", "roof_area", "roof_u"], ["emitter", "rated", "minimum", "zones", "buffer", "loss", "valves", "secondary_pump", "dhw", "backup", "floor_finish", "screed", "spacing"], ["schedule", "controller", "drafts", "other_heat", "day_temp", "night_temp", "settling", "tolerance", "reference", "windows", "solar"]];
const catalog={
  "en": {
    "names": {
      "minutes": "Polling interval in minutes",
      "curve": "Read heating curve points",
      "advisor": "Heat Pump Advisor",
      "reference": "Reference temperature (optional)",
      "windows": "Window contacts (optional)",
      "emitter": "Heating system",
      "area": "Heated area (0 if unknown)",
      "settling": "Settling time",
      "tolerance": "Room comfort tolerance",
      "dwelling": "Home type",
      "insulation": "Insulation",
      "glazing": "Windows",
      "floor_finish": "Floor finish",
      "schedule": "Heating schedule",
      "controller": "Controller location",
      "drafts": "Exposed to drafts",
      "dhw": "Domestic hot water",
      "backup": "Backup heater",
      "other_heat": "Other heating",
      "valves": "Zone valves",
      "secondary_pump": "Secondary pump",
      "height": "Ceiling height",
      "built": "Build / renovation year",
      "walls": "Exposed sides",
      "rated": "Rated power",
      "minimum": "Minimum output",
      "zones": "Zones",
      "buffer": "Buffer volume",
      "loss": "Design heat loss",
      "screed": "Screed thickness",
      "spacing": "Pipe spacing",
      "day_temp": "Day preference",
      "night_temp": "Night preference",
      "facade": "Exterior insulation",
      "material": "Insulation material",
      "frame": "Window frame",
      "orientation": "Main glazing orientation",
      "shading": "Shading",
      "above": "Space above",
      "below": "Space below",
      "roof_insulated": "Roof insulation",
      "floor_insulated": "Floor insulation",
      "thermal_break": "Frame thermal break",
      "low_e": "Low-E glazing",
      "argon": "Argon filling",
      "thickness": "Insulation thickness",
      "ach": "Effective air changes",
      "design_delta": "Design indoor minus outdoor",
      "wall_area": "Net external walls area",
      "wall_u": "Net external walls U-value",
      "window_area": "Windows area",
      "window_u": "Windows U-value",
      "floor_area": "Exposed floor area",
      "floor_u": "Exposed floor U-value",
      "roof_area": "Exposed roof area",
      "roof_u": "Exposed roof U-value",
      "solar": "Solar irradiance (W/m²)"
    },
    "choices": {
      "emitter": {
        "unknown": "Unknown",
        "underfloor": "Underfloor",
        "radiators": "Radiators",
        "fan_coils": "Fan coils",
        "mixed": "Mixed"
      },
      "dwelling": {
        "unknown": "Unknown",
        "flat": "Apartment",
        "house": "House",
        "maisonette": "Maisonette"
      },
      "insulation": {
        "unknown": "Unknown",
        "none": "None",
        "partial": "Partial",
        "full": "Full"
      },
      "glazing": {
        "unknown": "Unknown",
        "single": "Single",
        "double": "Double",
        "triple": "Triple"
      },
      "floor_finish": {
        "unknown": "Unknown",
        "tile": "Tile",
        "wood": "Wood",
        "carpet": "Carpet",
        "mixed": "Mixed"
      },
      "schedule": {
        "unknown": "Unknown",
        "continuous": "Continuous",
        "scheduled": "Scheduled"
      },
      "controller": {
        "unknown": "Unknown",
        "hall": "Hallway",
        "living": "Living room",
        "bedroom": "Bedroom",
        "other": "Other"
      },
      "drafts": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "dhw": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "backup": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "other_heat": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "valves": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "secondary_pump": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "facade": {
        "unknown": "Unknown",
        "yes": "Yes",
        "partial": "Partial",
        "no": "No"
      },
      "material": {
        "unknown": "Unknown",
        "eps": "EPS",
        "graphite": "Graphite EPS",
        "xps": "XPS",
        "wool": "Mineral wool",
        "other": "Other"
      },
      "frame": {
        "unknown": "Unknown",
        "aluminium": "Aluminium",
        "pvc": "PVC",
        "wood": "Wood",
        "mixed": "Mixed"
      },
      "orientation": {
        "unknown": "Unknown",
        "north": "North",
        "south": "South",
        "east": "East",
        "west": "West",
        "mixed": "Mixed"
      },
      "shading": {
        "unknown": "Unknown",
        "none": "None",
        "fixed": "Fixed",
        "movable": "Movable",
        "mixed": "Mixed"
      },
      "above": {
        "unknown": "Unknown",
        "heated": "Heated",
        "unheated": "Unheated",
        "outside": "Outside"
      },
      "below": {
        "unknown": "Unknown",
        "heated": "Heated",
        "unheated": "Unheated",
        "outside": "Outside"
      },
      "roof_insulated": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "floor_insulated": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "thermal_break": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "low_e": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      },
      "argon": {
        "unknown": "Unknown",
        "yes": "Yes",
        "no": "No"
      }
    }
  },
  "el": {
    "names": {
      "minutes": "Διάστημα ανάγνωσης σε λεπτά",
      "curve": "Ανάγνωση σημείων αντιστάθμισης",
      "advisor": "Heat Pump Advisor",
      "reference": "Θερμοκρασία αναφοράς (προαιρετικά)",
      "windows": "Επαφές παραθύρων (προαιρετικά)",
      "emitter": "Σύστημα θέρμανσης",
      "area": "Θερμαινόμενη επιφάνεια (0 αν άγνωστη)",
      "settling": "Χρόνος σταθεροποίησης",
      "tolerance": "Ανοχή θερμοκρασίας χώρου",
      "dwelling": "Κατοικία",
      "insulation": "Μόνωση",
      "glazing": "Υαλοπίνακες",
      "floor_finish": "Δάπεδο",
      "schedule": "Πρόγραμμα",
      "controller": "Θέση χειριστηρίου",
      "drafts": "Ρεύματα αέρα",
      "dhw": "Ζεστό νερό χρήσης",
      "backup": "Εφεδρική αντίσταση",
      "other_heat": "Άλλη πηγή θέρμανσης",
      "valves": "Ηλεκτροβάνες",
      "secondary_pump": "Δεύτερος κυκλοφορητής",
      "height": "Ύψος οροφής",
      "built": "Έτος κατασκευής ή ανακαίνισης",
      "walls": "Εξωτερικές πλευρές",
      "rated": "Ονομαστική ισχύς",
      "minimum": "Ελάχιστη ισχύς",
      "zones": "Ζώνες",
      "buffer": "Δοχείο αδρανείας",
      "loss": "Απώλειες μελέτης",
      "screed": "Πάχος τσιμεντοκονίας",
      "spacing": "Βήμα σωλήνων",
      "day_temp": "Άνεση ημέρας",
      "night_temp": "Άνεση νύχτας",
      "facade": "Θερμοπρόσοψη",
      "material": "Υλικό θερμομόνωσης",
      "frame": "Πλαίσιο κουφώματος",
      "orientation": "Προσανατολισμός μεγάλων ανοιγμάτων",
      "shading": "Σκίαση",
      "above": "Χώρος πάνω",
      "below": "Χώρος κάτω",
      "roof_insulated": "Μόνωση οροφής",
      "floor_insulated": "Μόνωση δαπέδου",
      "thermal_break": "Θερμοδιακοπή πλαισίου",
      "low_e": "Ενεργειακά τζάμια Low-E",
      "argon": "Αέριο Argon",
      "thickness": "Πάχος μόνωσης",
      "ach": "Αλλαγές αέρα",
      "design_delta": "Διαφορά μέσα και έξω στη μελέτη",
      "wall_area": "Καθαροί εξωτερικοί τοίχοι · επιφάνεια",
      "wall_u": "Καθαροί εξωτερικοί τοίχοι · U",
      "window_area": "Κουφώματα · επιφάνεια",
      "window_u": "Κουφώματα · U",
      "floor_area": "Εκτεθειμένο δάπεδο · επιφάνεια",
      "floor_u": "Εκτεθειμένο δάπεδο · U",
      "roof_area": "Εκτεθειμένη οροφή · επιφάνεια",
      "roof_u": "Εκτεθειμένη οροφή · U",
      "solar": "Ηλιακή ακτινοβολία (W/m²)"
    },
    "choices": {
      "emitter": {
        "unknown": "Άγνωστο",
        "underfloor": "Ενδοδαπέδια",
        "radiators": "Σώματα",
        "fan_coils": "Fan coils",
        "mixed": "Μικτό"
      },
      "dwelling": {
        "unknown": "Άγνωστο",
        "flat": "Διαμέρισμα",
        "house": "Μονοκατοικία",
        "maisonette": "Μεζονέτα"
      },
      "insulation": {
        "unknown": "Άγνωστο",
        "none": "Χωρίς",
        "partial": "Μερική",
        "full": "Πλήρης"
      },
      "glazing": {
        "unknown": "Άγνωστο",
        "single": "Μονοί",
        "double": "Διπλοί",
        "triple": "Τριπλοί"
      },
      "floor_finish": {
        "unknown": "Άγνωστο",
        "tile": "Πλακάκι",
        "wood": "Ξύλο",
        "carpet": "Μοκέτα",
        "mixed": "Μικτό"
      },
      "schedule": {
        "unknown": "Άγνωστο",
        "continuous": "Συνεχές",
        "scheduled": "Με ωράριο"
      },
      "controller": {
        "unknown": "Άγνωστο",
        "hall": "Διάδρομος",
        "living": "Σαλόνι",
        "bedroom": "Υπνοδωμάτιο",
        "other": "Άλλο"
      },
      "drafts": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "dhw": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "backup": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "other_heat": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "valves": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "secondary_pump": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "facade": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "partial": "Μερική",
        "no": "Όχι"
      },
      "material": {
        "unknown": "Άγνωστο",
        "eps": "EPS",
        "graphite": "Γραφιτούχο EPS",
        "xps": "XPS",
        "wool": "Πετροβάμβακας",
        "other": "Άλλο"
      },
      "frame": {
        "unknown": "Άγνωστο",
        "aluminium": "Αλουμίνιο",
        "pvc": "PVC",
        "wood": "Ξύλο",
        "mixed": "Μικτό"
      },
      "orientation": {
        "unknown": "Άγνωστο",
        "north": "Βορράς",
        "south": "Νότος",
        "east": "Ανατολή",
        "west": "Δύση",
        "mixed": "Μικτός"
      },
      "shading": {
        "unknown": "Άγνωστο",
        "none": "Χωρίς",
        "fixed": "Σταθερή",
        "movable": "Κινητή",
        "mixed": "Μικτή"
      },
      "above": {
        "unknown": "Άγνωστο",
        "heated": "Θερμαινόμενος",
        "unheated": "Μη θερμαινόμενος",
        "outside": "Εξωτερικός"
      },
      "below": {
        "unknown": "Άγνωστο",
        "heated": "Θερμαινόμενος",
        "unheated": "Μη θερμαινόμενος",
        "outside": "Εξωτερικός"
      },
      "roof_insulated": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "floor_insulated": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "thermal_break": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "low_e": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      },
      "argon": {
        "unknown": "Άγνωστο",
        "yes": "Ναι",
        "no": "Όχι"
      }
    }
  }
};
const path="config/config_entries/options/flow";
const esc=s=>String(s??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const number = v => v == null || v === "" || !Number.isFinite(+v) ? null : +v;
const fmt = n => number(n) === null ? "—" : String(Math.round(n*10)/10);
const css = `
:host{display:block;min-width:0;font:14px/1.45 system-ui,sans-serif;color:#f1f6fc}
*{box-sizing:border-box}
ha-card{display:block;color:inherit;background:#101b29;border:1px solid #293a4c;border-radius:22px;overflow:hidden;container-type:inline-size}
main{padding:clamp(13px,4cqw,22px);font-variant-numeric:tabular-nums}
header,.row,nav{display:flex;align-items:center;justify-content:space-between;gap:8px}
h2,h3,p{margin:0}h2{font-size:clamp(18px,5.2cqw,23px);font-weight:650;letter-spacing:-.6px}
h3{font-size:16px;line-height:1.35}small,p,label{color:#b4c6da;font-size:13px}small{display:block;font-size:12px}
button,input,select,a{font:inherit;border:0;border-radius:11px;color:inherit;min-height:44px;background:#1c2b3c;padding:9px;min-width:0}
button,a{cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:2px solid #84fff1;outline-offset:1px}
nav{margin:16px 0;background:#0b141f;padding:4px;border-radius:14px;gap:3px}
nav button{flex:1;background:none;color:#b9c9dd;font-weight:600}
nav button[aria-pressed=true]{background:#1b4549;color:#81f5df}
.tag{color:#88ead9;font-size:11px;font-weight:700;letter-spacing:1px}
.badge{background:#26364b;border-radius:8px;padding:4px 8px;color:#c4d6eb;font-size:11px}
svg{display:block;width:100%;margin:5px 0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.grid button{padding:10px 8px;display:grid;align-content:start;text-align:left;border:1px solid transparent;gap:5px;line-height:1.3}
.grid button[aria-pressed=true]{border-color:var(--tone);background:#243448}
b{font-weight:640}strong{font-size:15px}
i{display:block;height:5px;background:#35475a;border-radius:4px;overflow:hidden;margin:5px 0}
i span{display:block;height:100%;background:var(--tone)}
.detail{margin-top:13px;border-radius:14px;background:#192739;padding:15px;border-left:3px solid var(--tone)}
.detail p,form p{margin:9px 0}
.stats{display:flex;flex-wrap:wrap;gap:12px 20px;margin-top:12px}
.stats b{font-size:16px}
details{background:#142333;border-radius:12px;padding:0 12px}summary{cursor:pointer;min-height:44px;padding:13px 0;color:#9be5de;font-weight:600}.advanced{display:grid;gap:12px;padding-bottom:15px}
form{display:grid;gap:12px}
input,select{display:block;width:100%;margin-top:5px;color:#fff;border:1px solid #35485d;font-size:16px}
.save{background:#66e0c8;color:#072320;font-weight:700}
a{display:block;text-align:center;text-decoration:none}
form .row b{overflow-wrap:anywhere;max-width:65%}form .row small{max-width:50%}select[multiple]{min-height:84px}
.metric{padding:10px 0;border-bottom:1px solid #293a4c}.metric b{color:#7ee7d9;white-space:nowrap}nav button{padding:5px;font-size:13px}
footer{padding-top:13px;color:#9eb3c9;font-size:12px}
@container(max-width:355px){.grid{gap:4px}.grid button{font-size:12px;padding:8px 5px}small{font-size:11px}nav button{font-size:13px}.detail{padding:11px}}
`;
class HeatPumpAdvisor extends HTMLElement {
  constructor(){
    super();
    this.attachShadow({mode:"open"});
    this.index = null;
    this.profile = false;this.tab='curve';
    this.shadowRoot.addEventListener("click", e=>{
      const b=e.target.closest("button");
      if(!b || b.type==="submit") return;
      if(b.dataset.band!=null) this.index=+b.dataset.band;
      else if(b.hasAttribute("data-back")){this.readForm(b.form);this.step--;this.draw();return;}
      else if(b.dataset.tab==="profile"){if(!this.profile)this.openProfile();return;}
      else {this.request=null;this.tab=b.dataset.tab;this.profile=false;}
      this.draw();
      this.shadowRoot.querySelector(b.dataset.band!=null ? "[data-band][aria-pressed=true]" : "nav [aria-pressed=true]")?.focus({preventScroll:true});
    });
    this.shadowRoot.addEventListener("change",e=>{
      if(e.target.name==="emitter"){this.readForm(e.target.form);this.draw();}
    });
    this.shadowRoot.addEventListener("invalid",e=>{const box=e.target.closest("details");if(box)box.open=true;},true);
    this.shadowRoot.addEventListener("submit", e=>{ e.preventDefault(); this.save(e.target); });
  }
  setConfig(config){
    this.cfg=config; this.last=""; this.profile=false; this.index=null;this.tab="curve";this.flow=null;
    if(this.h) this.draw();
  }
  getCardSize(){return 10}
  getGridOptions(){return {columns:12,rows:"auto",min_columns:6}}
  id(key){return this.cfg.entities?.[key] || "sensor."+(this.cfg.prefix||"midea_heat_pump")+"_advisor_"+key}
  get(key){return this.h.states[this.id(key)]}
  set hass(h){
    this.h=h;
    const hash=JSON.stringify([h.language,h.user?.is_admin,...[...bands,"assessment"].map(k=>this.get(k))]);
    if(this.last===hash || (this.profile && this.shadowRoot.querySelector?.("form"))) return;
    this.last=hash; this.draw();
  }
  get greek(){return (this.cfg.language||this.h.language||"en").startsWith("el")}
  draw(){
    const t=(en,el)=>this.greek?el:en;
    const data=bands.map(k=>this.get(k));
    const a=data.map(d=>!d||["unavailable","unknown"].includes(d.state)?{}:d.attributes||{});
    const states=data.map(d=>d?.state||"unavailable");
    const chosen=this.index ?? Math.max(0,states.findIndex(s=>s==="review_lower"||s==="review_higher"));
    if(states[chosen]!=="unavailable" && states[chosen]!=="unknown") this.index=chosen;
    const attr=a[chosen], state=states[chosen], profile=this.get("assessment")?.attributes||{};
    const tone=s=>Object.hasOwn(colors,s)?colors[s]:"#c3afff";
    const text={
      keep:t("Keep this section","Διατήρησε τη ρύθμιση"),
      settling:t("Room approaching target · Wait","Ο χώρος πλησιάζει τον στόχο"),
      check_zones:t("Review individual circuits","Έλεγξε τα επιμέρους κυκλώματα"),
      collecting:t("Collecting data","Συλλογή στοιχείων"),
      mixed:t("Mixed results","Ασυνεπή στοιχεία"),
      review_lower:t("Consider lower water temperature","Εξέτασε χαμηλότερη προσαγωγή"),
      review_higher:t("Consider higher water temperature","Εξέτασε υψηλότερη προσαγωγή"),
      check_rooms:t("Compare rooms","Σύγκρινε τους χώρους"),
      check_water:t("Check supply and target","Έλεγξε προσαγωγή και στόχο"),
      compare_ends:t("Compare both endpoints","Σύγκρινε τα δύο άκρα"),
      check_inputs:t("Check curve inputs","Έλεγξε τις εισόδους")
    };
    const x1=number(a[0].outdoor_point_c), x2=number(a[2].outdoor_point_c);
    const y1=number(a[0].water_point_c), y2=number(a[2].water_point_c);
    const valid=[x1,x2,y1,y2].every(v=>v!==null)&&x2>x1&&y1>y2;
    const point=i=>fmt(x1+(x2-x1)*i/3);
    const chart=valid?`<svg viewBox="0 0 340 164" aria-label="${t("Heating curve","Καμπύλη αντιστάθμισης")}" role="img">
      ${states.map((s,i)=>`<rect x="${26+96*i}" y="27" width="95" height="102" rx="6" fill="${tone(s)}" opacity="${chosen===i ? .14 : .045}"/>`).join("")}
      ${[42,78,114].map(y=>`<path d="M26 ${y}H314" stroke="#43546a" stroke-dasharray="3 4"/>`).join("")}
      ${states.map((s,i)=>`<path d="M${26+96*i} ${42+i*24}l96 24" stroke="${tone(s)}" stroke-width="${chosen===i?5:3}" stroke-linecap="round"/>`).join("")}
      <circle cx="26" cy="42" r="5" fill="${tone(states[0])}"/><circle cx="314" cy="114" r="5" fill="${tone(states[2])}"/>
      <g font-size="14" font-weight="650" fill="#ecf5ff"><text x="16" y="20">${fmt(y1)}°C</text><text x="326" y="99" text-anchor="end">${fmt(y2)}°C</text></g>
      <g fill="#bfd0e1" text-anchor="middle" font-size="12">${[0,1,2,3].map(i=>`<text x="${26+i*96}" y="146">${point(i)}°</text>`).join("")}</g></svg>`:"";
    const labels=t(["Cold","Middle","Mild"],["Ψυχρό","Μεσαίο","Ήπιο"]);
    const btn=(k,v)=>`<button type="button" data-tab="${k}" aria-pressed="${this.tab===k}">${v}</button>`;
    const stat=(l,v)=>`<div><small>${l}</small><b>${v}</b></div>`;
    const days=number(attr.days)||0, hours=number(attr.hours)||0;
    const advisory=attr.review_point && ["review_lower","review_higher"].includes(state);
    const reason=advisory?t(`Point ${fmt(attr.review_point)} · ${fmt(attr.outdoor_point_c)}°C outdoors, ${fmt(attr.water_point_c)}°C water. ${fmt(attr.agreeing_days)} of ${days} days outside comfort tolerance in this direction.`,`Σημείο ${fmt(attr.review_point)} · Στους ${fmt(attr.outdoor_point_c)}°C έξω, ο στόχος νερού είναι ${fmt(attr.water_point_c)}°C. Σε ${fmt(attr.agreeing_days)} από ${days} ημέρες ο χώρος ήταν ${state==="review_lower"?"θερμότερος":"ψυχρότερος"} από το όριο άνεσης.`):
    ({
      settling:t("The floor may still be responding. Wait before changing the curve.","Η ενδοδαπέδια μπορεί να αποκρίνεται ακόμη. Περίμενε πριν αλλάξεις την καμπύλη."),
      check_zones:t("Mixed emitters can require different water temperatures.","Σε μικτό σύστημα τα κυκλώματα μπορεί να χρειάζονται διαφορετική προσαγωγή."),
      collecting:days>=5 && hours>=10 ? t("Waiting for recent, comparable days and room trends.","Αναμονή για πρόσφατες συγκρίσιμες ημέρες και τάση χώρου.") : t(`Still needed: ${Math.max(0,5-days)} days and ${fmt(Math.max(0,10-hours))} h. At least one day in the last week.`,`Απομένουν ${Math.max(0,5-days)} ημέρες και ${fmt(Math.max(0,10-hours))} ώρες. Χρειάζεται και πρόσφατη μέτρηση εντός εβδομάδας.`),
      keep:t("At least 80% of days within tolerance.","Τουλάχιστον 80% των ημερών εντός ανοχής."),
      mixed:t("No consistent direction on 80% of days.","Δεν υπάρχει συμφωνία στο 80% των ημερών."),
      check_water:t("Water deviation exceeds 2°C.","Η απόκλιση νερού ξεπερνά τους 2°C."),
      check_rooms:t("Verify the room sensor and draft exposure.","Έλεγξε τον αισθητήρα αναφοράς και την έκθεση σε ρεύματα."),
      compare_ends:t("Check both ends before changing the slope.","Έλεγξε και τα δύο άκρα πριν αλλάξεις κλίση.")
    })[state]||t("Verify Advisor, curve points and sensor readings in Configure.","Έλεγξε Advisor, σημεία καμπύλης και αισθητήρες στο Configure.");
    const err=number(attr.median_room_error_c);
    const body=`<div class="row"><b>${t("Curve","Καμπύλη")} ${fmt(attr.curve)}</b><small>${t("Water / Outdoor °C","Νερό / Εξωτερική °C")}</small></div>${chart}
      <div class="grid">${a.map((v,i)=>{
        const pc=Math.max(0,Math.min(1,(number(v.learning_pct)||0)/100));
        return `<button type="button" data-band="${i}" style="--tone:${tone(states[i])}" aria-pressed="${chosen===i}">
        <b style="color:var(--tone)">${labels[i]}</b><small>${valid?point(i)+"–"+point(i+1)+"°C":"—"}</small>
        <i><span style="width:${100*pc}%"></span></i><small>${fmt(v.days)} ${t("d","ημ.")} · ${fmt(v.hours)} h</small></button>`}).join("")}</div>
      <div class="detail" style="--tone:${tone(state)}" aria-live="polite">
      <h3 style="color:var(--tone)">${Object.hasOwn(text,state)?text[state]:t("Unavailable","Μη διαθέσιμο")}</h3>
      <p>${reason}</p>
      <div class="stats">${stat(t("Room target","Στόχος χώρου"),fmt(attr.room_target_c)+"°C")}${stat(t("Room error","Απόκλιση"),(err>0?"+":"")+fmt(err)+"°C")}${stat(t("Water deviation","Διαφορά νερού"),fmt(attr.median_water_deviation_c)+"°C")}</div>
      <div class="stats">
      ${number(attr.room_trend_c_per_h)!=null?stat(t("Room trend","Τάση χώρου"),Number(attr.room_trend_c_per_h).toFixed(2)+" °C/h"):""}
      ${number(attr.mean_heat_w_per_m2)!=null?stat(t("Mean heat","Μέση θερμική ισχύς"),fmt(attr.mean_heat_w_per_m2)+" W/m²"):""}</div>
      ${number(attr.electric_kwh_per_m2)!=null?`<p>${t("Electricity / Heat","Ρεύμα / Θερμότητα")} · ${Number(attr.electric_kwh_per_m2).toFixed(3)} / ${Number(attr.heat_kwh_per_m2).toFixed(3)} kWh/m² · ${fmt(attr.meter_hours)} h</p>`:""}</div>
      <div class="stats">${stat(t("Learning","Εκμάθηση"),fmt(attr.learning_pct)+"%")}${stat(t("Recommendation confidence","Στήριξη πρότασης"),({strong:t("Strong","Ισχυρή"),moderate:t("Moderate","Μέτρια")})[attr.recommendation_confidence]||t("Pending","Αναμονή"))}</div>
      ${profile.solar_excluded?`<p>${t("Solar filter active or missing readings.","Ηλιακό φίλτρο ενεργό ή ελλιπείς μετρήσεις.")}</p>`:""}
      <footer>${t("Evidence · 5 days and 10 h per band. Read only.","Δείγμα · 5 ημέρες και 10 ώρες ανά τμήμα. Μόνο ανάγνωση.")}</footer>`;
    this.shadowRoot.innerHTML=`<style>${css}</style><ha-card><main><header><div><div class="tag">MIDEA &nbsp; / &nbsp; ${this.cfg.demo_label?"DEMO":t("28 DAYS","28 ΗΜΕΡΕΣ")}</div><h2>Heat Pump Advisor</h2></div><span class="badge">${this.cfg.demo_label?t("28 days","28 ημέρες"):t("Zone 1","Ζώνη 1")}</span></header>
      <nav>${btn("curve",t("Curve","Καμπύλη"))}${btn("thermal",t("Learning","Εκμάθηση"))}${btn("profile",t("Profile","Προφίλ"))}</nav>
      ${this.profile?this.form(profile,t):this.tab==="thermal"?this.thermalView(profile,t):body}</main></ha-card>`;
  }
  coverageView(p,t){
    const c=p.coverage;
    if(!c)return "";
    const labels={
      long_open:t("Prolonged opening","Παρατεταμένο άνοιγμα"),
      contacts:t("Open or missing contact","Ανοιχτή ή μη διαθέσιμη επαφή"),
      window_open:t("After closing","Μετά το κλείσιμο"),
      reference:t("Reference unavailable","Χωρίς έγκυρη αναφορά"),
      solar:t("Solar filter","Ηλιακό φίλτρο"),
      possible_draft:t("Possible draft","Πιθανό ρεύμα"),
      possible_ventilation:t("Possible ventilation","Πιθανός αερισμός"),
      defrost:t("Defrost","Απόψυξη"),
      target_changed:t("Target change","Αλλαγή στόχου"),
      operating:t("Mode or fault","Λειτουργία ή σφάλμα"),
      boundary:t("Day or band change","Αλλαγή ημέρας ή ζώνης"),
      inputs:t("Other or missing data","Άλλο ή ελλιπή στοιχεία"),
      settling:t("Settling","Σταθεροποίηση")
    };
    const quality={
      missing:t("Missing","Απούσα"), invalid:t("Invalid","Μη έγκυρη"),
      stale:t("Stale","Παλιό δείγμα"), jump:t("Sudden jump","Απότομη μεταβολή"),
      fresh:t("Fresh","Πρόσφατη"), repeated:t("Same sample","Ίδιο δείγμα")
    }[p.reference_quality];
    const evidence={
      ambiguous:t("Large drop near the controller. Cause uncertain.","Μεγάλη πτώση στο χειριστήριο. Αβέβαιη αιτία."),
      local_drop:t("Drop near the controller only.","Πτώση μόνο στο χειριστήριο."),
      controller_only:t("Temperature drop without confirmation.","Πτώση χωρίς επιβεβαίωση."),
      both_rooms:t("Temperature fell in both rooms.","Πτώση και στα δύο δωμάτια."),
      contact:t("Opening detected by contact.","Η επαφή κατέγραψε άνοιγμα.")
    }[p.evidence];
    const hrs=n=>number(n)===null?"—":Number(n).toFixed(2)+" h";
    return `<h3>${t("Curve coverage · 28 days","Κάλυψη καμπύλης · 28 ημέρες")}</h3>
      <div class="stats"><b>${t("Used","Αξιοποιήθηκαν")} · ${hrs(c.used_h)}</b><b>${t("Excluded","Εξαιρέθηκαν")} · ${hrs(c.excluded_h)}</b></div>
      <small>${t("Observed compressor time. Gaps omitted. Partial days count here.","Χρόνος συμπιεστή χωρίς κενά. Περιλαμβάνει και ημιτελείς ημέρες.")}</small>
      ${Object.entries(c.reasons_h||{}).sort((a,b)=>b[1]-a[1]).map(([k,n])=>`<div class="row metric">${esc(labels[k]||k)} <b>${hrs(n)}</b></div>`).join("")}
      ${quality?`<p>${t("Room reference","Αναφορά χώρου")} · ${esc(quality)}</p>`:""}
      ${evidence?`<p>${esc(evidence)}</p>`:""}
      ${p.prolonged_open?`<p>${t("Check open contact","Έλεγξε την ανοιχτή επαφή")} · ${fmt(p.open_minutes)} min</p>`:""}`;
  }
  thermalView(p,t){
    const data=p.thermal||{};
    const metrics=[
      ["warming_c_h",t("Heating trend","Τάση θέρμανσης"),"°C/h"],
      ["cooling_c_h",t("Idle trend","Τάση σε αναμονή"),"°C/h"],
      ["response_min",t("Time to +0.2°C","Χρόνος για +0,2°C"),"min"],
      ["overshoot_c",t("Rise after stop","Άνοδος μετά τη στάση"),"°C"],
      ["cycle_min",t("Average cycle¹","Μέσος κύκλος¹"),"min"],
      ["apparent_w_k",t("Apparent heat loss","Φαινόμενες απώλειες"),"W/K"],
      ["electric_kwh_hdd",t("Electricity / degree day","Ρεύμα ανά βαθμοημέρα"),"kWh/HDD"]
    ];
    const tip=data.overshoot_c>=p.tolerance_c?t("Residual warming reaches your tolerance. Check room peaks after stops before raising the curve.","Η άνοδος μετά τη στάση φτάνει την ανοχή σου. Έλεγξε τη μέγιστη θερμοκρασία πριν αυξήσεις την καμπύλη."):
      data.response_min>p.settling_minutes?t("The typical response takes longer than the settling period. Review the observation window.","Η συνήθης απόκριση αργεί περισσότερο από τον χρόνο σταθεροποίησης. Έλεγξε το διάστημα αξιολόγησης."):"";
    return `${this.coverageView(p,t)}<h3>${t("Thermal behaviour","Θερμική συμπεριφορά")}</h3>
    <p>${t("Last 28 days · At least 3 completed days per metric.","Τελευταίες 28 ημέρες · Τουλάχιστον 3 πλήρεις ημέρες ανά ένδειξη.")}</p>
    ${tip?`<div class="detail" style="--tone:#ffb572">${tip}</div>`:""}
    ${metrics.map(([k,label,unit])=>{
      const days=number(data.days_used?.[k])||0;
      const val=number(data[k]);
      return `<div class="row metric"><div>${label}<small>${days} ${t("days","ημέρες")}</small></div>
        <b>${val===null?"—":val+" "+unit}</b></div>`;
    }).join("")}
    <h3 style="margin-top:16px">${t("Heat loss comparison","Σύγκριση απωλειών")}</h3>
    ${[["apparent_w_k",t("Observed","Από μετρήσεις")],["design_w_k",t("Design","Από μελέτη")],["model_w_k",t("Envelope + air","Κέλυφος + αέρας")],["transmission_w_k",t("Known surfaces only","Μόνο γνωστές επιφάνειες")]].map(([k,l])=>`<div class="row metric">${l}<b>${fmt(data[k])} W/K</b></div>`).join("")}
    ${data.difference_pct!=null?`<p>${t("Observed vs design","Μετρήσεις έναντι μελέτης")} · ${fmt(data.difference_pct)}%</p>`:""}
    ${data.check_modulation?`<p>${t("Low average load with repeated short runs. Check minimum output and active zones.","Μικρό μέσο φορτίο με συχνούς σύντομους κύκλους. Έλεγξε ελάχιστη ισχύ και ενεργές ζώνες.")}</p>`:""}
    <footer>${t("¹ Median of daily averages. Idle trend includes gains. Estimated losses are not design loads. HDD base 18°C.","¹ Διάμεσος ημερήσιων μέσων. Η αναμονή περιλαμβάνει θερμικά κέρδη. Οι εκτιμήσεις δεν υποκαθιστούν μελέτη απωλειών. Βάση HDD 18°C.")}</footer>`;
  }
  async openProfile(){
    this.profile=true;this.tab="profile";this.step=0;this.flow=null;this.notice="";
    const token=this.request=Symbol();
    this.draw();
    if(!this.h.user?.is_admin) return;
    try{
      const entity_id=this.id("assessment");
      const entry=this.h.callWS?await this.h.callWS({type:"config/entity_registry/get",entity_id}):this.h.entities?.[entity_id];
      if(!entry?.config_entry_id || entry.platform!=="midea_heat_pump_cloud") throw Error();
      const flow=await this.h.callApi("POST",path,{handler:entry.config_entry_id});
      if(this.request!==token)return;
      this.nested=flow.data_schema?.find(f=>f.name==="advanced")?.schema;
      if(this.nested)flow.data_schema=flow.data_schema.flatMap(f=>f.name==="advanced"?this.nested:[f]);
      if(flow.type!=="form"||flow.step_id!=="init"||!groups.flat().every(k=>flow.data_schema.some(f=>f.name===k))) throw Error();
      this.values={};
      for(const field of flow.data_schema){
        const value=field.description?.suggested_value??field.default;
        if(value!=null)this.values[field.name]=value;
      }
      this.original=JSON.stringify([this.values.settling,this.values.reference,this.values.windows??[],this.values.solar]);
      this.flow=flow;
    } catch { if(this.request===token)this.notice=this.greek?"Άνοιξε το Configure.":"Open Configure."; }
    if(this.request===token)this.draw();
  }
  form(p,t){
    const link='<a href="/config/integrations/integration/midea_heat_pump_cloud">Configure</a>';
    if(!this.h.user?.is_admin)return t("Administrator required.","Απαιτείται διαχειριστής.");
    if(!this.flow)return this.notice?esc(this.notice)+link:"…";
    const titles=t(["My Home","Heating installation","Comfort & sensors","Review & start learning"],["Το σπίτι μου","Εγκατάσταση θέρμανσης","Άνεση και αισθητήρες","Έλεγχος και έναρξη"]);
    const vocab=this.greek?catalog.el:catalog.en;
    const visible=k=>!["screed","spacing","floor_finish"].includes(k)||["underfloor","mixed"].includes(this.values.emitter);
    const keys=groups.flat().filter(visible);
    const answered=k=>!["unknown","",0,null,undefined].includes(this.values[k])&&this.values[k]?.length!==0;
    const pct=Math.round(100*basic.filter(answered).length/basic.length);
    const current=(this.step===3?keys:groups[this.step].filter(visible));
    const extra=current.filter(k=>!basic.includes(k));
    const render=k=>{
      const f=this.flow.data_schema.find(x=>x.name===k);
      const n=f.selector?.number;
      const v=this.values[k];
      const required=!!n && n.min>0;
      const label=esc(vocab.names[k])+(required?' <b style="color:#ffbd88" aria-hidden="true">*</b>':"");
      const unit=esc(n?.unit_of_measurement||"");
      const choices=vocab.choices[k];
      if(this.step===3){
        const val=choices?.[v]??(Array.isArray(v)?v.join(", "):v);
        return `<div class="row"><small>${label}</small><b>${answered(k)?esc(val)+" "+unit:"—"}</b></div>`;
      }
      if(n)return `<label>${label} ${unit}<input name="${k}" type="number" step="${n.step}" min="${n.min}" max="${n.max}" value="${v||""}" ${required?'required aria-required="true"':'placeholder="—"'}></label>`;
      const multi=k==="windows";
      const available=choices||Object.fromEntries(Object.keys(this.h.states).filter(id=>multi?id.startsWith("binary_sensor."):id.startsWith("sensor.")&&(k==="solar"?["W/m²","W/m2"].includes(this.h.states[id].attributes?.unit_of_measurement):this.h.states[id].attributes?.device_class==="temperature")).map(id=>[id,this.h.states[id].attributes.friendly_name||id]));
      const selected=new Set(multi?v||[]:[v||""]);
      if(!choices)for(const id of selected)if(id&&!available[id])available[id]=id;
      return `<label>${label}<select name="${k}" ${multi?"multiple":""}>
       ${!choices&&!multi?'<option value="">—</option>':""}
       ${Object.entries(available).map(([id,title])=>`<option value="${esc(id)}" ${selected.has(id)?"selected":""}>${esc(title)}</option>`).join("")}</select></label>`;
    };
    return `<form><div class="row"><b>${this.step+1}/4 · ${titles[this.step]}</b><span class="badge">${pct}%</span></div>
      <i style="--tone:#64e3c9"><span style="width:${pct}%"></span></i>
      <small>${t("Basic profile · Unknown is OK. Advanced options do not affect this score.","Βασικό προφίλ · Επίλεξε «Άγνωστο» αν χρειάζεται. Τα τεχνικά πεδία δεν επηρεάζουν το ποσοστό.")}</small>
      ${current.filter(k=>basic.includes(k)).map(render).join("")}
      <details><summary>${t("Advanced options","Προχωρημένες επιλογές")}</summary><div class="advanced">
      <small>${t("Optional. Keep the defaults if unsure. * Required value with preset.","Προαιρετικά. Αν δεν ξέρεις, κράτησε τις προεπιλογές. * Υποχρεωτική τιμή με προεπιλογή.")}</small>
      ${extra.map(render).join("")}</div></details>
      ${this.step===2?`<small>${t("Preferences do not control the pump. Window contacts must be on when open.","Οι προτιμήσεις δεν ελέγχουν την αντλία. Οι επαφές πρέπει να δείχνουν on όταν ανοίγουν.")}</small>`:""}
      ${this.step===3?`<div class="stats">
      ${this.values.height&&this.values.area?`<b>${t("Heated volume","Θερμαινόμενος όγκος")} · ${fmt(this.values.height*this.values.area)} m³</b>`:""}
      ${this.values.loss&&this.values.area?`<b>${t("Design heat loss","Απώλειες μελέτης")} · ${fmt(1000*this.values.loss/this.values.area)} W/m²</b>`:""}</div><small>${t("Saving enables Advisor and reloads the integration. A different settling time, reference, solar sensor or contacts resets history.","Η αποθήκευση ενεργοποιεί τον Advisor και επαναφορτώνει το integration. Αλλαγή χρόνου σταθεροποίησης, αναφοράς, ηλιακού αισθητήρα ή επαφών μηδενίζει το ιστορικό.")}</small>`:""}
      <div class="row">${this.step?'<button type="button" data-back>← '+t("Back","Πίσω")+'</button>':""}
      <button class="save" type="submit">${this.step===3?t("Save & learn","Αποθήκευση και εκμάθηση"):t("Next →","Επόμενο →")}</button></div>
      <small role="status">${esc(this.notice)}</small></form>`;
  }
  readForm(form){
    for(const input of form.querySelectorAll("input[name],select[name]")){
      if(!input.name)continue;
      if(input.multiple)this.values[input.name]=Array.from(input.selectedOptions,o=>o.value);
      else if(input.type==="number")this.values[input.name]=Number(input.value);
      else if(input.value)this.values[input.name]=input.value;
      else delete this.values[input.name];
    }
  }
  async save(form){
    if(!this.h.user?.is_admin || !this.flow)return;
    this.readForm(form);
    if(this.step<3){this.step++;this.draw();this.scrollIntoView({block:"start"});return;}
    const v=this.values;
    if(this.original!==JSON.stringify([v.settling,v.reference,v.windows,v.solar]) &&
      !confirm(this.greek?"Να ξεκινήσει νέο ιστορικό;":"Reset the observation history?"))return;
    const button=form.querySelector(".save");
    if(button.disabled)return;
    button.disabled=true;
    try{
      const payload={...v,advisor:true};
      if(this.nested){
        payload.advanced={};
        for(const {name} of this.nested){
          if(name in payload)payload.advanced[name]=payload[name];
          delete payload[name];
        }
      }
      const result=await this.h.callApi("POST",path+"/"+this.flow.flow_id,payload);
      if(result.type!=="create_entry")throw Error();
      this.flow=null;
      this.notice=this.greek?"Το προφίλ αποθηκεύτηκε.":"Profile saved.";
      this.draw();
    }catch{
      form.querySelector("[role=status]").textContent=this.greek?"Έλεγξε τις επιλογές ή άνοιξε ξανά το προφίλ.":"Check the inputs or reopen the profile.";
      button.disabled=false;
    }
  }
}
if(!customElements.get("heat-pump-advisor")) customElements.define("heat-pump-advisor", HeatPumpAdvisor);
