// version: 1
// last_modified: 2026-12-26
// Read-only Lovelace card. All entity references are relative to the configured pump.
const flags = new Set("zone_1_enabled heating_curve_enabled eco silent_mode holiday defrost internal_pump heating_active".split(" "));
const periods = {day:"Today",week:"Week",month:"Month",year:"Year",total:"Total"};
const css = `
:host{display:block;min-width:0;--mint:#4de2cd;--lilac:#c3a6ff;--warm:#ffaf74;--cool:#7bc9ff;--muted:var(--secondary-text-color,#97a9bc)}
ha-card{display:block;padding:17px;overflow:hidden;font-variant-numeric:tabular-nums;container-type:inline-size}
*{box-sizing:border-box}button{background:none;color:inherit;border:0;text-align:left;cursor:pointer;font:inherit;min-height:44px;padding:0;border-radius:12px}
button:hover,button:focus-visible{background:rgba(127,157,184,.12)}button:focus-visible{outline:2px solid var(--mint)}
small,.note{display:block;color:var(--muted);font-size:12px;line-height:1.45}
b{display:block;font-weight:600;line-height:1.4;font-size:16px}
.row,.band,.tabs{display:flex;align-items:center;justify-content:space-between;gap:6px}
.band{border-bottom:1px solid var(--divider-color);padding:0 0 12px;margin-bottom:12px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.grid button{padding:7px;background:rgba(133,163,193,.065);overflow-wrap:anywhere}
.grid button:hover{background:rgba(133,163,193,.16)}
.grid b{font-size:clamp(14px,4.7cqw,19px)}.big{font-size:clamp(23px,8cqw,32px);letter-spacing:-.6px}
.mint{color:var(--mint)}.warm{color:var(--warm)}.cool{color:var(--cool)}.lilac{color:var(--lilac)}
.status{font-size:21px;display:flex;align-items:center;gap:9px}
.status:before{content:"";width:9px;height:9px;background:currentColor;border-radius:50%;box-shadow:0 0 0 5px color-mix(in srgb,currentColor 13%,transparent);margin-left:5px}
svg{display:block;width:100%;margin:8px 0 12px;overflow:visible}
text{font-family:inherit;font-size:12px;fill:var(--muted)}
.tabs{padding:3px;background:rgba(130,150,180,.09);border-radius:14px;gap:0;margin-bottom:14px}
.tabs button{font-size:12px;flex:1;text-align:center;color:var(--muted);font-weight:600}
.tabs [aria-pressed=true]{color:var(--mint);background:rgba(77,226,205,.14)}
.track{height:9px;border-radius:8px;background:rgba(146,170,196,.13);overflow:hidden;margin:2px 0 12px}
.track i{display:block;height:100%;border-radius:8px;background:currentColor}
.full{display:block;width:100%}.note{margin-top:10px}
.points{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.points>div{padding:9px;border-radius:12px;background:rgba(133,163,193,.065)}
.points button{min-width:32px;text-align:center}
@container(max-width:290px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.tabs button{font-size:11px}.status{font-size:17px}}
`;
class HeatPumpPanel extends HTMLElement {
  constructor(){
    super();
    this.attachShadow({mode:"open"});
    this.period="month";
    this.shadowRoot.addEventListener("click",event=>{
      const button=event.target.closest("button");
      if(!button)return;
      if(button.dataset.period){
        this.period=button.dataset.period;
        this.paint();
        this.shadowRoot.querySelector('[aria-pressed=true]')?.focus({preventScroll:true});
      }else if(button.dataset.key){
        const entityId=this.idFor(button.dataset.key);
        if(this.h?.states[entityId])this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId},bubbles:true,composed:true}));
      }
    });
  }
  setConfig(config){
    if(!/^[a-z0-9_]+$/.test(config.prefix||""))throw Error("Set the pump entity prefix");
    this.config=config;
    this.signature=null;
    this.paint();
  }
  connectedCallback(){this.paint();clearInterval(this.timer);this.timer=setInterval(()=>this.paint(),30000)}
  disconnectedCallback(){clearInterval(this.timer)}
  getCardSize(){return 6}
  set hass(hass){
    this.h=hass;
    if(!this.config)return;
    const signature=[...this.used||[]].map(k=>this.raw(k)).join("|");
    if(signature!==this.signature)this.paint();
  }
  idFor(k){
    if(k==="meter")return this.config.meters?.[this.period];
    return this.config.entities?.[k]||((flags.has(k)?"binary_sensor.":"sensor.")+this.config.prefix+"_"+k);
  }
  raw(k){this.used.add(k);return this.h.states[this.idFor(k)]?.state}
  num(k){const s=this.raw(k);return s!=null&&s!==""&&Number.isFinite(+s)?+s:null}
  fmt(n,unit="",digits=1){return n==null?"—":Number(n.toFixed(digits))+unit}
  val(k,unit="",digits=1){
    const s=this.raw(k);
    if(flags.has(k))return s==="on"?"On":s==="off"?"Off":"—";
    if(k==="selected_mode")return ({heat:"Heat",cool:"Cool",auto:"Auto",off:"Off"})[s]||"—";
    return this.fmt(this.num(k),unit,digits);
  }
  tile(k,label,unit="",color="",digits=1){
    return `<button data-key="${k}"><small>${label}</small><b class="${color}">${this.val(k,unit,digits)}</b></button>`;
  }
  grid(list){return '<div class="grid">'+list.map(x=>this.tile(...x)).join("")+"</div>"}
  paint(){
    if(!this.config||!this.h)return;
    this.used=new Set();
    const date=new Date(this.raw("last_reading")||"");
    this.stale=!Number.isFinite(+date)||Date.now()-date>60000*(this.config.stale_minutes||12);
    const time=this.stale?"Reading overdue":date.toLocaleTimeString("en-GB",{hour:"2-digit",minute:"2-digit",timeZone:this.h.config?.time_zone});
    const body=({water:()=>this.water(time),curve:()=>this.curve(),energy:()=>this.energy(),plant:()=>this.plant(),modes:()=>this.modes()})[this.config.panel||"water"]();
    const html=`<style>${css}</style><ha-card>${this.stale&&this.config.panel!=="water"?'<small class="warm">Last known values · check connection</small>':""}${body}</ha-card>`;
    if(html!==this.last){this.shadowRoot.innerHTML=html;this.last=html}
    this.signature=[...this.used].map(k=>this.raw(k)).join("|");
  }
  water(time){
    const hz=this.num("compressor_frequency"),running=hz>0;
    const defrost=this.raw("defrost"),heat=this.raw("heating_active"),pump=this.raw("internal_pump");
    const error=this.num("error_code")>0||this.num("extended_error_code")>0;
    const state=this.stale?"No fresh data":error?"Fault":defrost==="on"?"Defrost":hz===null?"Unknown":running?(heat==="on"?"Heating":"Compressor on"):pump==="on"?"Circulating":this.raw("zone_1_enabled")==="off"?"Zone off":"Standby";
    const a=this.num("leaving_water"),b=this.num("returning_water");
    const delta=a===null||b===null?null:a-b;
    return `<div class="band"><button data-key="compressor_frequency"><b class="status ${error||this.stale?'warm':running?'mint':'cool'}">${state}</b><small>Compressor · ${this.val("compressor_frequency"," Hz")}</small></button>
    <button data-key="last_reading" style="text-align:right"><small>SmartHome</small><b>${time}</b></button></div>
    <div class="row"><button data-key="leaving_water"><small>Supply</small><b class="big warm">${this.fmt(a,"°C")}</b></button>
    <div style="text-align:center"><small>ΔT</small><b>${this.fmt(delta,"°")}</b></div>
    <button data-key="returning_water" style="text-align:right"><small>Return</small><b class="big cool">${this.fmt(b,"°C")}</b></button></div>
    <svg viewBox="0 0 320 66" role="img" aria-label="Underfloor water circuit">
    <defs><linearGradient id="pipe"><stop stop-color="#ffaf74"/><stop offset="1" stop-color="#7bc9ff"/></linearGradient></defs>
    <path d="M25 5V48Q25 59 36 59H52Q63 59 63 48V18Q63 7 74 7H90Q101 7 101 18V48Q101 59 112 59H129Q140 59 140 48V18Q140 7 151 7H169Q180 7 180 18V48Q180 59 191 59H208Q219 59 219 48V18Q219 7 230 7H246Q257 7 257 18V48Q257 59 268 59H284Q295 59 295 48V5" fill="none" stroke="url(#pipe)" stroke-linecap="round" stroke-width="6"/></svg>
    ${this.grid([["zone_1_water_target","Water target","°C"],["water_flow","Flow"," m³/h","cool",2],["internal_pump","Circulator"]])}
    <small class="note">Heat pump connections · ${this.num("water_flow")===0?"No flow measured":"Underfloor circuit"}</small>`;
  }
  curve(){
    const t=this.num("outdoor_temperature"),target=this.num("zone_1_water_target");
    const [x1,y1,x2,y2]=["outdoor_point_1","water_point_1","outdoor_point_2","water_point_2"].map(k=>this.num("heating_curve_"+k));
    let graph='<small>Waiting for both curve points</small>';
    if([x1,x2,y1,y2].every(Number.isFinite)&&x1!==x2){
      const xmin=Math.min(x1,x2,t??x1),xmax=Math.max(x1,x2,t??x2);
      const ymin=Math.min(y1,y2,target??y2)-2,ymax=Math.max(y1,y2,target??y1)+2;
      const X=x=>40+245*(x-xmin)/(xmax-xmin),Y=y=>151-128*(y-ymin)/(ymax-ymin);
      const points=[[x1,y1],[x2,y2]];
      const inside=t!=null&&t>=Math.min(x1,x2)&&t<=Math.max(x1,x2);
      const ref=inside?y1+(t-x1)*(y2-y1)/(x2-x1):null;
      graph=`<svg viewBox="0 0 320 193" role="img" aria-label="Outdoor temperature and target water temperature">
      <text x="5" y="12">Water °C</text>
      ${[0,.25,.5,.75,1].map(f=>`<path stroke="currentColor" opacity=".12" d="M37 ${23+128*f}h254"/><text x="29" text-anchor="end" y="${27+128*f}">${this.fmt(ymax-(ymax-ymin)*f)}</text>`).join("")}
      <path d="M${X(x1)} ${Y(y1)} L${X(x2)} ${Y(y2)}" stroke="var(--mint)" stroke-width="3"/>
      ${points.map(([x,y])=>`<circle cx="${X(x)}" cy="${Y(y)}" r="4" fill="var(--mint)"/><text x="${X(x)}" y="168" text-anchor="middle">${x}°</text>`).join("")}
      ${t!=null&&target!=null?`<path stroke="var(--warm)" stroke-dasharray="4 4" d="M${X(t)} 23V151"/><circle cx="${X(t)}" cy="${Y(target)}" r="5" fill="var(--warm)" stroke="#141e2a" stroke-width="1.5"/>`:""}
      <text x="164" y="189" text-anchor="middle">Outdoor °C</text></svg>
      <div class="row"><small class="mint">Line · ${this.fmt(ref,"°C")}</small><small class="warm">Target · ${this.fmt(target,"°C")} at ${this.fmt(t,"°C")}</small></div>`;
    }
    return `<div class="row"><button data-key="heating_curve_number"><b>Curve ${this.val("heating_curve_number")}</b></button>
    <button class="mint" data-key="heating_curve_enabled">${this.val("heating_curve_enabled")}</button></div>${graph}
    <div class="points">${[1,2].map(n=>`<div><small>Point ${n}</small><div class="row"><button aria-label="Outdoor point ${n}" data-key="heating_curve_outdoor_point_${n}"><b>${this.val("heating_curve_outdoor_point_"+n,"°")}</b></button>→<button aria-label="Water point ${n}" data-key="heating_curve_water_point_${n}"><b>${this.val("heating_curve_water_point_"+n,"°")}</b></button></div></div>`).join("")}</div>`;
  }
  energy(){
    const pre="heating_"+this.period+"_",e=this.num(pre+"electricity"),q=this.num(pre+"thermal_output"),m=this.num("meter");
    const scale=Math.max(e||0,q||0,1);
    const bar=(key,label,n,c,max)=>`<button class="full" data-key="${key}"><div class="row"><small>${label}</small><b class="${c}">${this.fmt(n," kWh",2)}</b></div><div class="track ${c}"><i style="width:${n==null?0:Math.min(100,100*n/max)}%"></i></div></button>`;
    return `<div class="tabs">${Object.entries(periods).map(([k,l])=>`<button data-period="${k}" aria-pressed="${k===this.period}">${l}</button>`).join("")}</div>
    <div class="band"><button data-key="${pre}cop"><small>Heating COP · ${periods[this.period]}</small><b class="big mint">${this.val(pre+"cop","",2)}</b></button>
    <button style="text-align:right" data-key="instant_cop"><small>Instant COP</small><b>${this.val("instant_cop","",2)}</b></button></div>
    ${bar(pre+"electricity","Heating electricity",e,"lilac",scale)}
    ${bar(pre+"thermal_output","Heat delivered",q,"warm",scale)}
    ${this.config.meters?.[this.period]?`<button class="full" data-key="meter"><div class="row"><small>Apartment · Shelly</small><b>${this.fmt(m," kWh",2)}</b></div>
    <div class="track mint"><i style="width:${m>0&&e!=null&&e<=m?100*e/m:0}%"></i></div><small>${m>0&&e!=null&&e<=m?"Heating / apartment ≈ "+this.fmt(100*e/m,"%"):"Ratio unavailable"} · separate meters</small></button>`:'<small>Heating only · no matching home period</small>'}
    <small class="note">All-time totals · all modes</small>${this.grid([["total_electricity","Input"," kWh"],["total_thermal_output","Output"," kWh"],["overall_cop","COP","","mint",2]])}`;
  }
  plant(){return this.grid([["compressor_frequency","Compressor"," Hz"],["fan_speed","Fan"," rpm"],["compressor_current","Current"," A"],["outdoor_voltage","Voltage"," V"],["heating_active","Heating"],["defrost","Defrost"]])}
  modes(){return this.grid([["room_temperature_ta","Room","°C","mint"],["room_target","Room set","°C"],["outdoor_temperature","Outside","°C","cool"],["selected_mode","Mode"],["zone_1_enabled","Zone 1"],["eco","Eco"],["silent_mode","Silent"],["holiday","Holiday"],["cooling_electricity","Cooling total"," kWh"],["error_code","Error"],["extended_error_code","Extended"]])}
}
if(!customElements.get("heat-pump-panel"))customElements.define("heat-pump-panel",HeatPumpPanel);
