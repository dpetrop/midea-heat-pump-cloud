# Entity reference

Document version: 5<br>
Last modified: 2026-12-31

Example IDs assume the device name Midea Heat Pump. Check **Developer Tools → States** after setup. Remove the domain and device prefix to get a panel override key. The four 2080 readings are optional and cached for one hour. Periods follow the device clock. Missing values are unavailable.

**R290 estimates (17100003).** During active heating with the compressor running and defrost off, estimated heating output in kW is 1.163 × flow (m³/h) × (leaving − returning water temperature in °C). This assumes water without glycol. Instant COP divides this estimate by Unit 0 input power. Overall COP divides cumulative Unit 0 thermal output by cumulative electricity across modes. Reported 2F12 readings take priority. Verify the units before relying on estimates. Water pressure is unscaled. Diagnostics under 0010 list computed and rejected field names in `derived_fields` and `rejected_fields` without values.

| Example entity ID | Unit or type | Source | Meaning |
|---|---|---|---|
| `sensor.midea_heat_pump_outdoor_temperature` | °C | 2010 · `t4` | Outdoor air at the unit, used on the curve’s horizontal axis. |
| `binary_sensor.midea_heat_pump_dhw_enabled` | binary | 17100003 · 2010 · `dhw_power_state` | DHW enabled, possibly idle. |
| `sensor.midea_heat_pump_dhw_target` | °C | 17100003 · 2010 · `dhw_temp_set` | Requested domestic hot water temperature, not a tank reading. |
| `binary_sensor.midea_heat_pump_zone_2_enabled` | binary | 17100003 · 2010 · `zone2_power_state` | Zone 2 enabled, possibly idle. |
| `binary_sensor.midea_heat_pump_zone_2_heating_curve_enabled` | binary | 17100003 · 2010 · `zone2_heat_curve_state` | Weather compensation enabled for zone 2. |
| `sensor.midea_heat_pump_zone_2_heating_curve_number` | code | 17100003 · 2010 · `zone2_curve_type` | Selected curve (accepted codes 1–9). |
| `sensor.midea_heat_pump_zone_2_temperature_type` | enum | 17100003 · 2010 · `zone2_temp_type` | Temperature control reference (room or water). |
| `sensor.midea_heat_pump_zone_1_setpoint` | °C | 17100003 · 2010 · `zone1_temp_set` | Zone 1 configured target, not a measured temperature. |
| `sensor.midea_heat_pump_zone_2_setpoint` | °C | 17100003 · 2010 · `zone2_temp_set` | May show a default even without Zone 2. |
| `sensor.midea_heat_pump_unit_0_input_power` | kW | 17100003 · 0010 · `instantPower0` | Experimental instantaneous input power. |
| `sensor.midea_heat_pump_unit_0_electricity` | kWh | 17100003 · 0010 · `totalelectricity0` | Experimental cumulative electricity, verify units. |
| `sensor.midea_heat_pump_unit_0_thermal_output` | kWh | 17100003 · 0010 · `totalthermal0` | Experimental cumulative thermal energy, verify units. |
| `sensor.midea_heat_pump_buffer_tank_tbt1` | °C | 17100003 · 0010 · `tempTbt1` | Buffer probe 1. |
| `sensor.midea_heat_pump_buffer_tank_tbt2` | °C | 17100003 · 0010 · `tempTbt2` | Buffer probe 2. |
| `sensor.midea_heat_pump_refrigerant_t2` | °C | 17100003 · 0010 · `tempT2` | Refrigerant T2. |
| `sensor.midea_heat_pump_refrigerant_t2b` | °C | 17100003 · 0010 · `tempT2B` | Refrigerant T2B. |
| `sensor.midea_heat_pump_coil_t3` | °C | 17100003 · 0010 · `tempT3` | Coil T3. |
| `sensor.midea_heat_pump_discharge_tp` | °C | 17100003 · 0010 · `tempTp` | Discharge Tp. |
| `sensor.midea_heat_pump_suction_th` | °C | 17100003 · 0010 · `tempTh` | Suction Th. |
| `sensor.midea_heat_pump_water_pressure_raw` | raw | 17100003 · 0010 · `waterPressure` | Unscaled reading, unit unconfirmed. |
| `sensor.midea_heat_pump_estimated_heating_output` | kW | 17100003 · 0010 · `derived` | Estimated water-side heat rate during heating. |
| `sensor.midea_heat_pump_room_target` | °C | 2010 · `room_temp_set` | Requested room temperature in room control mode only. |
| `sensor.midea_heat_pump_selected_mode` | mode | 2010 · `run_mode_set` | Requested mode (heat, cool, auto, off). Check compressor frequency for actual operation. |
| `binary_sensor.midea_heat_pump_zone_1_enabled` | binary | 2010 · `zone1_power_state` | Zone 1 is enabled and may be idle. |
| `binary_sensor.midea_heat_pump_heating_curve_enabled` | binary | 2010 · `zone1_heat_curve_state` | Weather compensation enabled for zone 1. |
| `sensor.midea_heat_pump_heating_curve_number` | code | 2010 · `zone1_curve_type` | Controller curve selection code. Verify against the controller menu. |
| `binary_sensor.midea_heat_pump_eco` | binary | 2010 · `eco_on_state` | Economy setting enabled. |
| `binary_sensor.midea_heat_pump_silent_mode` | binary | 2010 · `silence_on_state` | Quiet operation setting enabled. |
| `binary_sensor.midea_heat_pump_holiday` | binary | 2010 · `holiday_on_state` | Holiday setting enabled. |
| `sensor.midea_heat_pump_error_code` | code | 2010 · `error_code` | Primary fault number reported by the appliance. |
| `sensor.midea_heat_pump_extended_error_code` | code | 2010 · `error_new_code` | Additional fault number. Consult the model manual. |
| `sensor.midea_heat_pump_last_reading` | timestamp | HA · `measured` | UTC time of successful HA polling. Optional tables may be older or absent. |
| `sensor.midea_heat_pump_room_temperature_ta` | °C | 20B0 · `tempTa` | Room probe Ta reading where fitted. |
| `sensor.midea_heat_pump_leaving_water` | °C | 20B0 · `tempTwout` | Water leaving the unit before any mixing circuit. |
| `sensor.midea_heat_pump_returning_water` | °C | 20B0 · `tempTwin` | Water entering the unit from the return circuit. |
| `sensor.midea_heat_pump_zone_1_water_target` | °C | 20B0 / 0010 · `iduT1s1` | Requested zone 1 supply water temperature. |
| `sensor.midea_heat_pump_compressor_frequency` | Hz | 20B0 · `compRunFreq` | Positive frequency indicates compressor operation, including possible defrost. |
| `sensor.midea_heat_pump_fan_speed` | rpm | 20B0 · `fanSpeed` | Outdoor fan rotation rate. |
| `binary_sensor.midea_heat_pump_defrost` | binary | 20B0 · `fgDefrost` | Outdoor coil defrost cycle in progress. |
| `binary_sensor.midea_heat_pump_internal_pump` | binary | 20B0 · `fgPumpIOutput` | Internal circulation pump output active, even if compressor is stopped. |
| `binary_sensor.midea_heat_pump_heating_active` | binary | 20B0 · `fgHeatRun` | Controller reports active heat operation. |
| `sensor.midea_heat_pump_water_flow` | m³/h | 20B0 · `waterFlow` | Reported water volume flow. Check model scaling against the controller. |
| `sensor.midea_heat_pump_outdoor_voltage` | V | 20B0 · `oduVoltage` | Supply voltage at the outdoor unit. |
| `sensor.midea_heat_pump_compressor_current` | A | 20B0 · `oduCompCurrent` | Reported compressor current. |
| `sensor.midea_heat_pump_total_electricity` | kWh | 2F12 · `SysTotalPowerConsum` | Accumulated electrical input across modes. |
| `sensor.midea_heat_pump_total_thermal_output` | kWh | 2F12 · `SysTotalHPCapacity` | Accumulated thermal energy across modes. |
| `sensor.midea_heat_pump_overall_cop` | ratio | 2F12 / 0010 · `SysTotalCOPEER` | System COP/EER reported across modes. |
| `sensor.midea_heat_pump_instant_cop` | ratio | 2F12 / 0010 · `SysInstantCopEER` | Current COP/EER at the last sample. Zero is unavailable. |
| `sensor.midea_heat_pump_cooling_electricity` | kWh | 2F11 · `SysCoolElecConsum` | Accumulated electrical input for cooling. |
| `sensor.midea_heat_pump_heating_day_electricity` | kWh | 2F11 · `SysHeatDayElecConsum` | Electrical energy used for heating today. |
| `sensor.midea_heat_pump_heating_day_thermal_output` | kWh | 2F11 · `SysHeatDayCapacity` | Heat delivered for space heating today. |
| `sensor.midea_heat_pump_heating_day_cop` | ratio | 2F11 · `SysHeatDayCOPEER` | Heating COP reported by SmartHome today. |
| `sensor.midea_heat_pump_heating_week_electricity` | kWh | 2F11 · `SysHeatWeekElecConsum` | Electrical energy used for heating this week. |
| `sensor.midea_heat_pump_heating_week_thermal_output` | kWh | 2F11 · `SysHeatWeekCapacity` | Heat delivered for space heating this week. |
| `sensor.midea_heat_pump_heating_week_cop` | ratio | 2F11 · `SysHeatWeekCOPEER` | Heating COP reported by SmartHome this week. |
| `sensor.midea_heat_pump_heating_month_electricity` | kWh | 2F11 · `SysHeatMonthElecConsum` | Electrical energy used for heating this month. |
| `sensor.midea_heat_pump_heating_month_thermal_output` | kWh | 2F11 · `SysHeatMonthCapacity` | Heat delivered for space heating this month. |
| `sensor.midea_heat_pump_heating_month_cop` | ratio | 2F11 · `SysHeatMonthCOPEER` | Heating COP reported by SmartHome this month. |
| `sensor.midea_heat_pump_heating_year_electricity` | kWh | 2F11 · `SysHeatYearElecConsum` | Electrical energy used for heating this year. |
| `sensor.midea_heat_pump_heating_year_thermal_output` | kWh | 2F11 · `SysHeatYearCapacity` | Heat delivered for space heating this year. |
| `sensor.midea_heat_pump_heating_year_cop` | ratio | 2F11 · `SysHeatYearCOPEER` | Heating COP reported by SmartHome this year. |
| `sensor.midea_heat_pump_heating_total_electricity` | kWh | 2F11 · `SysHeatElecConsum` | Electrical energy used for heating since the device counter started. |
| `sensor.midea_heat_pump_heating_total_thermal_output` | kWh | 2F11 · `SysHeatCapacity` | Heat delivered for space heating since the device counter started. |
| `sensor.midea_heat_pump_heating_total_cop` | ratio | 2F11 · `SysHeatCOPEER` | Heating COP reported by SmartHome since the device counter started. |
| `sensor.midea_heat_pump_heating_curve_outdoor_point_1` | °C | 2080 · `t4H1` | Outdoor coordinate of curve point 1. |
| `sensor.midea_heat_pump_heating_curve_water_point_1` | °C | 2080 · `t1SetH1` | Water target paired with outdoor point 1. |
| `sensor.midea_heat_pump_heating_curve_outdoor_point_2` | °C | 2080 · `t4H2` | Outdoor coordinate of curve point 2. |
| `sensor.midea_heat_pump_heating_curve_water_point_2` | °C | 2080 · `t1SetH2` | Water target paired with outdoor point 2. |

## Heat Pump Advisor

Optional local analysis · [Profile and results](profile.md)

| Entity ID | Interpretation |
|---|---|
| `sensor.midea_heat_pump_advisor_assessment` | Current operating context. Inspect coverage, evidence, reference_quality and thermal. |
| `sensor.midea_heat_pump_advisor_confidence` | Evidence score for the current assessment, separate from the curve grade. |
| `sensor.midea_heat_pump_advisor_last_start` | Conditions at the last observed compressor start. Check observed_at. |
| `sensor.midea_heat_pump_advisor_reference_temperature` | Accepted independent room reading in °C. |
| `sensor.midea_heat_pump_advisor_cold_weather` | Decision for the cold third of the outdoor range. |
| `sensor.midea_heat_pump_advisor_middle_range` | Decision for the middle third. |
| `sensor.midea_heat_pump_advisor_mild_weather` | Decision for the mild third. |
| `binary_sensor.midea_heat_pump_advisor_ventilation` | Contact opening or inferred air change. Check evidence. |
| `binary_sensor.midea_heat_pump_advisor_possible_draft` | Local drop compared with a separately updated room. |
