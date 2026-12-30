# Heat Pump Advisor · From readings to decisions

Document version: 1<br>
Last modified: 2026-12-31

[Ελληνικά](profile.el.md) · [Card setup](cards.md#heat-pump-advisor) · [Calculation details](advisor.md#english) · [Entities](entities.md#heat-pump-advisor)

**Measurements from your home come first.** A well-insulated house can still have a cold room. Insulation, glazing and construction details help explain what you see. They never substitute for a missing room reading or produce a curve recommendation on their own.

## Get started

1. In **Settings → Devices & services → Midea Heat Pump Cloud → Configure**, enable **Heat Pump Advisor** and **Read heating curve points**. Start with **5 minutes**. The Advisor analyses existing polls locally. It starts collecting after activation and cannot import earlier Recorder history.
2. Add the optional card and open **Profile** as an administrator. The same settings are available in **Configure** without the card. Only the card uses four steps.
3. Answer what you know. Leave technical details under **Advanced options** until you have reliable figures. Review the summary and select **Save & learn**. Saving reloads this integration and never changes the pump.
4. Open **Curve** and select the outdoor temperature band that matches the discomfort. Use **Learning** to check how many hours were suitable.

The illustrations use example readings. The percentage in Profile counts six basic answers. The progress bars in Curve track evidence for each band. Neither is an accuracy percentage.

## Four steps

| 1 · My Home | 2 · Heating installation |
|---|---|
| <img src="images/advisor-home-en.png" width="360" alt="My Home"> | <img src="images/advisor-heating-en.png" width="360" alt="Heating installation"> |

| 3 · Comfort & sensors | 4 · Review & start learning |
|---|---|
| <img src="images/advisor-comfort-en.png" width="360" alt="Comfort & sensors"> | <img src="images/advisor-review-en.png" width="360" alt="Review & start learning"> |

## All settings

**Required** means a real value is needed. Settling time and tolerance are already filled in. **Optional** means the default is accepted even when Home Assistant requires the field to be present. Choose **Unknown** for categories, leave optional numbers blank on the card or use **0** in Configure. Zero means unknown, including for exposed surfaces. Omit unused sensors. Do not guess.

The 54 profile fields are grouped by step below. The first table contains three integration settings. Numerical ranges show the maximum and increment. Floor finish, screed and pipe spacing appear on the card only with underfloor or mixed heating.

### Configure

| Setting | Required? | Value or choices | How it is used |
|---|---|---|---|
| Heat Pump Advisor | For analysis | On / Off · default Off | Enables local analysis and nine extra entities. Off initially. |
| Polling interval in minutes | Required · preset | 1–60 min · step 1 · default 5 | Keep 5 for regular use. Above 10 the curve cannot be evaluated. |
| Read heating curve points | For curve review | On / Off · default On | Reads the two outdoor/water pairs. Requires support from the controller. |

### Basic profile

| Setting | Required? | Value or choices | How it is used |
|---|---|---|---|
| Home type | Optional | Unknown, Apartment, House, Maisonette | Context for exposure and shared walls. |
| Heated area (0 if unknown) | Optional | 0–5000 m² · step 1 | Include heated space served by these meters. Scales kWh/m² and W/m² and contributes to volume. |
| Heating system | Optional | Unknown, Underfloor, Radiators, Fan coils, Mixed | Underfloor adds inertia checks. Mixed circuits require a separate review. Other types use the standard comfort test. |
| Heating schedule | Optional | Unknown, Continuous, Scheduled | Describe the usual routine. Comparisons use actual targets. |
| Controller location | Optional | Unknown, Hallway, Living room, Bedroom, Other | Where the room reading is taken. Helps explain local disturbances. |
| Exposed to drafts | Optional | Unknown, Yes, No | Yes requires agreement with an independent room reference within 0.3°C for curve advice. |

### My Home · Advanced options

| Setting | Required? | Value or choices | How it is used |
|---|---|---|---|
| Ceiling height | Optional | 0–6 m · step 0.1 | Mean heated height. Multiplied by area for volume. |
| Build / renovation year | Optional | 0–2100  · step 1 | Year of construction or relevant renovation. Context only. |
| Insulation | Optional | Unknown, None, Partial, Full | Overall assessment. No U-value is inferred. |
| Windows | Optional | Unknown, Single, Double, Triple | Number of panes. Enter Uw separately when known. |
| Exposed sides | Optional | 0–8  · step 1 | Number of exposed sides. Does not determine wall area. |
| Exterior insulation | Optional | Unknown, Yes, Partial, No | Extent of exterior insulation. Context only. |
| Insulation material | Optional | Unknown, EPS, Graphite EPS, XPS, Mineral wool, Other | Insulation type from the specification. Context only. |
| Window frame | Optional | Unknown, Aluminium, PVC, Wood, Mixed | Frame material. Context for window losses. |
| Main glazing orientation | Optional | Unknown, North, South, East, West, Mixed | Direction of the main windows. Context for solar gains. |
| Shading | Optional | Unknown, None, Fixed, Movable, Mixed | Describe shading. The solar filter uses a sensor. |
| Space above | Optional | Unknown, Heated, Unheated, Outside | Identify the adjacent space before choosing roof area. |
| Space below | Optional | Unknown, Heated, Unheated, Outside | Identify the adjacent space before choosing floor area. |
| Roof insulation | Optional | Unknown, Yes, No | Context for roof losses. |
| Floor insulation | Optional | Unknown, Yes, No | Context for floor losses. |
| Frame thermal break | Optional | Unknown, Yes, No | Thermal break in the frame. Check the frame specification. |
| Low-E glazing | Optional | Unknown, Yes, No | Low-emissivity coating on the glazing. Context only. |
| Argon filling | Optional | Unknown, Yes, No | Gas filling between panes. Context only. |
| Insulation thickness | Optional | 0–60 cm · step 0.5 | Insulation layer only. Does not replace the wall U-value. |
| Effective air changes | Optional | 0–10 1/h · step 0.01 | Effective air changes per hour for the ventilation loss estimate. |
| Design indoor minus outdoor | Optional | 0–80 K · step 0.5 | Design indoor temperature minus design outdoor temperature. Used with design loss for W/K. |
| Net external walls area | Optional | 0–5000 m² · step 0.1 | Net exposed walls excluding windows and doors. |
| Net external walls U-value | Optional | 0–12 W/m²K · step 0.01 | Whole wall U-value including insulation. |
| Windows area | Optional | 0–5000 m² · step 0.1 | Total area including frames, counted once. |
| Windows U-value | Optional | 0–12 W/m²K · step 0.01 | Use whole-window Uw, including the frame. |
| Exposed floor area | Optional | 0–5000 m² · step 0.1 | Exposed floor area for transmission losses. |
| Exposed floor U-value | Optional | 0–12 W/m²K · step 0.01 | U-value of the complete floor assembly. |
| Exposed roof area | Optional | 0–5000 m² · step 0.1 | Exposed roof or ceiling area. |
| Exposed roof U-value | Optional | 0–12 W/m²K · step 0.01 | U-value of the complete roof assembly. |

### Heating installation · Advanced options

| Setting | Required? | Value or choices | How it is used |
|---|---|---|---|
| Rated power | Optional | 0–200 kW · step 0.1 | Nominal heating output. Checks the declared minimum for consistency. |
| Minimum output | Optional | 0–200 kW · step 0.1 | Minimum thermal output. Compared with observed load and repeated short cycles. |
| Zones | Optional | 0–50  · step 1 | Number of zones. The curve analysis covers Zone 1. |
| Buffer volume | Optional | 0–5000 L · step 1 | Water volume of the buffer tank. Context for cycle length. |
| Design heat loss | Optional | 0–200 kW · step 0.1 | Design heating load from a study. Used for W/m² and W/K. |
| Zone valves | Optional | Unknown, Yes, No | Presence of zone valves. Context for changes in flow. |
| Secondary pump | Optional | Unknown, Yes, No | Hydraulic layout. Context only. |
| Domestic hot water | Optional | Unknown, Yes, No | Domestic hot water installation. This answer does not split energy counters. |
| Backup heater | Optional | Unknown, Yes, No | Auxiliary heater present. Context for energy interpretation. |
| Floor finish | Optional | Unknown, Tile, Wood, Carpet, Mixed | Surface material. Underfloor or mixed profiles only on the card. |
| Screed thickness | Optional | 0–300 mm · step 1 | Thickness above the pipes if known. Context for inertia. |
| Pipe spacing | Optional | 0–500 mm · step 1 | Distance between adjacent pipes. Context only. |

### Comfort & sensors · Advanced options

| Setting | Required? | Value or choices | How it is used |
|---|---|---|---|
| Other heating | Optional | Unknown, Yes, No | Fireplace or other sources can affect measured trends. |
| Day preference | Optional | 0–35 °C · step 0.5 | Your preferred day temperature. Does not change the actual setpoint. |
| Night preference | Optional | 0–35 °C · step 0.5 | Your preferred night temperature. Context only. |
| Settling time | Required · preset | 30–240 min · step 15 · default 60 | Continuous eligible time before counting curve hours. Changing it resets learning. |
| Room comfort tolerance | Required · preset | 0.2–1.5 °C · step 0.1 · default 0.5 | Acceptable deviation around the measured target. Re-evaluates retained days. |
| Reference temperature (optional) | Optional¹ | sensor · °C / °F / K | Choose an independent occupied room away from drafts. Stale readings interrupt comparisons. |
| Window contacts (optional) | Optional | binary_sensor · one or more | Select contacts where on means open. Open or unavailable contacts pause comparisons. |
| Solar irradiance (W/m²) | Optional | sensor · W/m² | Choose local irradiance. At 300 W/m² or more, exclude the reading and the following hour. |

¹ With **Exposed to drafts → Yes**, a curve recommendation requires an independent reference agreeing within 0.3°C on the median room errors. If unavailable, expect **Compare rooms** once enough data exists. Changing reference, contacts, irradiance sensor or settling time resets learning. Changing tolerance re-evaluates retained days. A change to the reported curve restarts its assessment.

## Reading the results

### Curve

The example has a 22.5°C room target. On all eight qualifying mild days the room ran warm. The median error was +0.7°C. For this custom curve, the indicated endpoint is Point 2, at 18°C outdoors and 25°C water. **+0.7°C describes the room error. It is not a suggested water adjustment.** Cold days still lack evidence. Read each band separately.

<img src="images/advisor-curve-en.png" width="410" alt="Curve 9, eight mild days">

| Card result | Meaning and next check |
|---|---|
| **Collecting data** <br>`collecting` | Wait for comparable days in this band. Check excluded hours if progress stalls. |
| **Keep this section** <br>`keep` | At least 80% of qualifying days were within tolerance. Leave this part alone. |
| **Consider lower water temperature** <br>`review_lower` | The room repeatedly ran warm. Check the indicated endpoint and sensor placement before considering a change. |
| **Consider higher water temperature** <br>`review_higher` | The room repeatedly ran cool. Verify comfort, flow and heat delivery first. |
| **Room approaching target · Wait** <br>`settling` | The floor may still deliver heat. Check room trend and residual rise after stopping. |
| **Mixed results** <br>`mixed` | Daily results disagree. Check variable schedules, sun and other heat sources. |
| **Compare both endpoints** <br>`compare_ends` | The middle band or preset curve cannot identify one endpoint to adjust. Compare cold and mild days. |
| **Compare rooms** <br>`check_rooms` | Check disagreement between controller and reference. A draft-prone location needs corroboration. |
| **Check supply and target** <br>`check_water` | Compare actual supply, active water target and curve line. Investigate sustained deviations before changing the curve. |
| **Review individual circuits** <br>`check_zones` | Mixed emitters can need different temperatures. Inspect each circuit separately. |
| **Check curve inputs** <br>`check_inputs` | Verify curve points, room target, faults, optional sensor availability and polling interval. |

### Learning

<img src="images/advisor-learning-en.png" width="410" alt="Coverage and thermal response">

Read this separate example from the top down. **Used** counts eligible compressor hours before the completed-day checks. **Excluded** groups the rest by one reason per interval, such as settling, prolonged opening or possible ventilation. Standby and gaps are omitted. Hours are rounded independently. A dash means insufficient evidence or missing inputs.

| Reading | How to read the example |
|---|---|
| Heating trend / Idle trend | +0.25°C/h with heating and −0.12°C/h at rest. Compare similar weather. Sun and occupancy affect both. |
| Time to +0.2°C | 55 minutes to the first observed rise. If this routinely exceeds the settling time, review the observation period. |
| Rise after stop | A further 0.3°C after stopping suggests stored heat. Compare it with the tolerance before considering a higher water target. |
| Average cycle | 185 minutes is a typical daily average of eligible complete runs. Short runs between polls may be missed. |
| Apparent heat loss | 145 W/K describes an observed energy balance. Compare it with a design value only for the same heated space. |
| Electricity / degree day | 1.75 kWh per heating degree day, base 18°C. Compare similar periods in the same home. |
| Heat loss comparison | **Known surfaces only** sums U × area for supplied pairs. **Envelope + air** needs all four pairs, heated area, height and air changes. **Design** needs design load and temperature difference. |

A draft warning is a reason to compare rooms. A contact held open for an hour calls for checking both the window and its sensor. A repeated reference is the same sample, while stale, missing, invalid or implausibly fast readings interrupt comparisons. The Advisor cannot distinguish every open window from a local draft.

The learning metrics need at least three eligible completed days each. Curve advice needs five completed days of at least one usable hour each, ten hours in total in the same band at the same target, and recent evidence within seven days. The strongest grade also requires ten days, twenty hours and reference agreement. These grades describe supporting observations. They cannot guarantee savings.

### Assessment · What is happening now?

| State | Interpretation |
|---|---|
| `insufficient_data` | Wait for consecutive valid readings. Check the target, room sensor and polling interval. |
| `window_open` | A contact opened recently. Allow recovery after it closes. |
| `possible_draft` | A local fall differs from the independent reading. Check for airflow near the controller. |
| `possible_ventilation` | A sudden drop could reflect airing. Compare the second room and contact history. |
| `target_changed` | The measured target changed. Wait for steady operation before judging comfort. |
| `defrost` | Defrost is active. This interval is excluded from the comparison. |
| `unclassified_run` | The compressor is running without confirmed space heating. Verify operating mode. |
| `stable_conditions` | No recent disturbance detected. Compressor operation and the other eligibility checks still matter. |

**Last start** records the context when the compressor changed from zero to a positive frequency. A coincident event cannot prove why it started. **Confidence** describes this assessment separately from curve recommendations.
