# Κατάλογος ενδείξεων

Document version: 5<br>
Last modified: 2026-12-31

Τα ενδεικτικά IDs αντιστοιχούν σε όνομα συσκευής Midea Heat Pump. Επιβεβαίωσε στο **Developer Tools → States**. Για το κλειδί της κάρτας αφαίρεσε το domain και το πρόθεμα συσκευής. Οι τέσσερις τιμές 2080 είναι προαιρετικές και διατηρούνται για μία ώρα. Οι περίοδοι ακολουθούν το ρολόι της συσκευής. Ελλιπείς τιμές εμφανίζονται ως μη διαθέσιμες.

**Εκτιμήσεις R290 (17100003).** Στη θέρμανση με συμπιεστή σε λειτουργία και χωρίς απόψυξη, η θερμική ισχύς σε kW εκτιμάται από 1,163 × παροχή (m³/h) × (προσαγωγή − επιστροφή σε °C). Υποθέτουμε νερό χωρίς γλυκόλη. Το στιγμιαίο COP διαιρεί την εκτιμώμενη ισχύ με την ηλεκτρική ισχύ της μονάδας 0. Το συνολικό COP χρησιμοποιεί τον λόγο των αθροιστικών μετρητών θερμικής και ηλεκτρικής ενέργειας της ίδιας μονάδας, σε όλες τις λειτουργίες. Προτεραιότητα έχουν οι ενδείξεις του 2F12. Ελέγξτε τις μονάδες πριν αξιοποιήσετε τις εκτιμήσεις. Η πίεση εμφανίζεται χωρίς μονάδα. Στα διαγνωστικά του 0010, το `derived_fields` δείχνει υπολογισμένες ενδείξεις και το `rejected_fields` απορριφθείσες τιμές μόνο με τα ονόματα των πεδίων.

| Ενδεικτικό entity ID | Μονάδα ή τύπος | Πηγή | Ερμηνεία |
|---|---|---|---|
| `sensor.midea_heat_pump_outdoor_temperature` | °C | 2010 · `t4` | Εξωτερική θερμοκρασία μονάδας στον οριζόντιο άξονα της καμπύλης. |
| `binary_sensor.midea_heat_pump_dhw_enabled` | binary | 17100003 · 2010 · `dhw_power_state` | Ενεργοποίηση ΖΝΧ, ενδεχομένως σε αναμονή. |
| `sensor.midea_heat_pump_dhw_target` | °C | 17100003 · 2010 · `dhw_temp_set` | Στόχος ζεστού νερού χρήσης, όχι μέτρηση δοχείου. |
| `binary_sensor.midea_heat_pump_zone_2_enabled` | binary | 17100003 · 2010 · `zone2_power_state` | Ενεργοποίηση ζώνης 2, ενδεχομένως σε αναμονή. |
| `binary_sensor.midea_heat_pump_zone_2_heating_curve_enabled` | binary | 17100003 · 2010 · `zone2_heat_curve_state` | Ενεργοποίηση αντιστάθμισης στη ζώνη 2. |
| `sensor.midea_heat_pump_zone_2_heating_curve_number` | code | 17100003 · 2010 · `zone2_curve_type` | Επιλεγμένη καμπύλη (δεκτοί κωδικοί 1–9). |
| `sensor.midea_heat_pump_zone_2_temperature_type` | enum | 17100003 · 2010 · `zone2_temp_type` | Αναφορά ελέγχου θερμοκρασίας (χώρος ή νερό). |
| `sensor.midea_heat_pump_zone_1_setpoint` | °C | 17100003 · 2010 · `zone1_temp_set` | Ρύθμιση στόχου ζώνης 1, όχι μέτρηση. |
| `sensor.midea_heat_pump_zone_2_setpoint` | °C | 17100003 · 2010 · `zone2_temp_set` | Πιθανή προεπιλεγμένη τιμή χωρίς δεύτερη ζώνη. |
| `sensor.midea_heat_pump_unit_0_input_power` | kW | 17100003 · 0010 · `instantPower0` | Πειραματική στιγμιαία ισχύς εισόδου. |
| `sensor.midea_heat_pump_unit_0_electricity` | kWh | 17100003 · 0010 · `totalelectricity0` | Πειραματική αθροιστική κατανάλωση, ελέγξτε τη μονάδα. |
| `sensor.midea_heat_pump_unit_0_thermal_output` | kWh | 17100003 · 0010 · `totalthermal0` | Πειραματική αθροιστική θερμική ενέργεια, ελέγξτε τη μονάδα. |
| `sensor.midea_heat_pump_buffer_tank_tbt1` | °C | 17100003 · 0010 · `tempTbt1` | Αισθητήριο δοχείου αδρανείας 1. |
| `sensor.midea_heat_pump_buffer_tank_tbt2` | °C | 17100003 · 0010 · `tempTbt2` | Αισθητήριο δοχείου αδρανείας 2. |
| `sensor.midea_heat_pump_refrigerant_t2` | °C | 17100003 · 0010 · `tempT2` | Ψυκτικό T2. |
| `sensor.midea_heat_pump_refrigerant_t2b` | °C | 17100003 · 0010 · `tempT2B` | Ψυκτικό T2B. |
| `sensor.midea_heat_pump_coil_t3` | °C | 17100003 · 0010 · `tempT3` | Στοιχείο T3. |
| `sensor.midea_heat_pump_discharge_tp` | °C | 17100003 · 0010 · `tempTp` | Κατάθλιψη Tp. |
| `sensor.midea_heat_pump_suction_th` | °C | 17100003 · 0010 · `tempTh` | Αναρρόφηση Th. |
| `sensor.midea_heat_pump_water_pressure_raw` | raw | 17100003 · 0010 · `waterPressure` | Ακατέργαστη τιμή, άγνωστη μονάδα. |
| `sensor.midea_heat_pump_estimated_heating_output` | kW | 17100003 · 0010 · `derived` | Εκτίμηση θερμικής ισχύος στο νερό κατά τη θέρμανση. |
| `sensor.midea_heat_pump_room_target` | °C | 2010 · `room_temp_set` | Στόχος χώρου μόνο όταν ο έλεγχος γίνεται βάσει θερμοκρασίας δωματίου. |
| `sensor.midea_heat_pump_selected_mode` | mode | 2010 · `run_mode_set` | Επιλεγμένη λειτουργία (heat, cool, auto, off). Για λειτουργία συμπιεστή δες τη συχνότητα. |
| `binary_sensor.midea_heat_pump_zone_1_enabled` | binary | 2010 · `zone1_power_state` | Η ζώνη 1 έχει ενεργοποιηθεί και μπορεί να είναι σε αναμονή. |
| `binary_sensor.midea_heat_pump_heating_curve_enabled` | binary | 2010 · `zone1_heat_curve_state` | Ενεργοποίηση αντιστάθμισης στη ζώνη 1. |
| `sensor.midea_heat_pump_heating_curve_number` | code | 2010 · `zone1_curve_type` | Κωδικός επιλογής καμπύλης. Επιβεβαίωση στο μενού χειριστηρίου. |
| `binary_sensor.midea_heat_pump_eco` | binary | 2010 · `eco_on_state` | Ενεργή επιλογή εξοικονόμησης. |
| `binary_sensor.midea_heat_pump_silent_mode` | binary | 2010 · `silence_on_state` | Ενεργή επιλογή αθόρυβης λειτουργίας. |
| `binary_sensor.midea_heat_pump_holiday` | binary | 2010 · `holiday_on_state` | Ενεργή επιλογή διακοπών. |
| `sensor.midea_heat_pump_error_code` | code | 2010 · `error_code` | Βασικός κωδικός σφάλματος μονάδας. |
| `sensor.midea_heat_pump_extended_error_code` | code | 2010 · `error_new_code` | Πρόσθετος κωδικός βλάβης. Ερμηνεία από το εγχειρίδιο του μοντέλου. |
| `sensor.midea_heat_pump_last_reading` | timestamp | HA · `measured` | Ώρα UTC επιτυχούς ανάγνωσης HA. Πρόσθετοι πίνακες μπορεί να λείπουν ή να είναι παλιότεροι. |
| `sensor.midea_heat_pump_room_temperature_ta` | °C | 20B0 · `tempTa` | Μέτρηση αισθητηρίου χώρου Ta, εφόσον υπάρχει. |
| `sensor.midea_heat_pump_leaving_water` | °C | 20B0 · `tempTwout` | Νερό προσαγωγής μονάδας πριν από τυχόν ανάμειξη στην ενδοδαπέδια. |
| `sensor.midea_heat_pump_returning_water` | °C | 20B0 · `tempTwin` | Θερμοκρασία νερού επιστροφής στην είσοδο της μονάδας. |
| `sensor.midea_heat_pump_zone_1_water_target` | °C | 20B0 / 0010 · `iduT1s1` | Επιθυμητή θερμοκρασία νερού προσαγωγής ζώνης 1. |
| `sensor.midea_heat_pump_compressor_frequency` | Hz | 20B0 · `compRunFreq` | Θετική συχνότητα δείχνει λειτουργία συμπιεστή, ενδεχομένως και σε απόψυξη. |
| `sensor.midea_heat_pump_fan_speed` | rpm | 20B0 · `fanSpeed` | Ταχύτητα περιστροφής εξωτερικού ανεμιστήρα. |
| `binary_sensor.midea_heat_pump_defrost` | binary | 20B0 · `fgDefrost` | Απόψυξη εξωτερικού εναλλάκτη σε εξέλιξη. |
| `binary_sensor.midea_heat_pump_internal_pump` | binary | 20B0 · `fgPumpIOutput` | Ενεργή έξοδος κυκλοφορητή, ακόμη και με σταματημένο συμπιεστή. |
| `binary_sensor.midea_heat_pump_heating_active` | binary | 20B0 · `fgHeatRun` | Ένδειξη ενεργής θέρμανσης από το χειριστήριο. |
| `sensor.midea_heat_pump_water_flow` | m³/h | 20B0 · `waterFlow` | Ογκομετρική παροχή νερού. Έλεγξε την κλίμακα στο χειριστήριο. |
| `sensor.midea_heat_pump_outdoor_voltage` | V | 20B0 · `oduVoltage` | Τάση τροφοδοσίας εξωτερικής μονάδας. |
| `sensor.midea_heat_pump_compressor_current` | A | 20B0 · `oduCompCurrent` | Ένταση ρεύματος συμπιεστή. |
| `sensor.midea_heat_pump_total_electricity` | kWh | 2F12 · `SysTotalPowerConsum` | Συνολική ηλεκτρική κατανάλωση όλων των λειτουργιών. |
| `sensor.midea_heat_pump_total_thermal_output` | kWh | 2F12 · `SysTotalHPCapacity` | Συνολική θερμική ενέργεια όλων των λειτουργιών. |
| `sensor.midea_heat_pump_overall_cop` | ratio | 2F12 / 0010 · `SysTotalCOPEER` | Συνολικός δείκτης απόδοσης COP/EER συστήματος. |
| `sensor.midea_heat_pump_instant_cop` | ratio | 2F12 / 0010 · `SysInstantCopEER` | Στιγμιαία απόδοση στο τελευταίο δείγμα. Το μηδέν εμφανίζεται ως μη διαθέσιμο. |
| `sensor.midea_heat_pump_cooling_electricity` | kWh | 2F11 · `SysCoolElecConsum` | Αθροιστική ηλεκτρική κατανάλωση ψύξης. |
| `sensor.midea_heat_pump_heating_day_electricity` | kWh | 2F11 · `SysHeatDayElecConsum` | Ηλεκτρική κατανάλωση θέρμανσης της ημέρας. |
| `sensor.midea_heat_pump_heating_day_thermal_output` | kWh | 2F11 · `SysHeatDayCapacity` | Παραγόμενη θερμότητα θέρμανσης της ημέρας. |
| `sensor.midea_heat_pump_heating_day_cop` | ratio | 2F11 · `SysHeatDayCOPEER` | Συντελεστής απόδοσης θέρμανσης κατά SmartHome της ημέρας. |
| `sensor.midea_heat_pump_heating_week_electricity` | kWh | 2F11 · `SysHeatWeekElecConsum` | Ηλεκτρική κατανάλωση θέρμανσης της εβδομάδας. |
| `sensor.midea_heat_pump_heating_week_thermal_output` | kWh | 2F11 · `SysHeatWeekCapacity` | Παραγόμενη θερμότητα θέρμανσης της εβδομάδας. |
| `sensor.midea_heat_pump_heating_week_cop` | ratio | 2F11 · `SysHeatWeekCOPEER` | Συντελεστής απόδοσης θέρμανσης κατά SmartHome της εβδομάδας. |
| `sensor.midea_heat_pump_heating_month_electricity` | kWh | 2F11 · `SysHeatMonthElecConsum` | Ηλεκτρική κατανάλωση θέρμανσης του μήνα. |
| `sensor.midea_heat_pump_heating_month_thermal_output` | kWh | 2F11 · `SysHeatMonthCapacity` | Παραγόμενη θερμότητα θέρμανσης του μήνα. |
| `sensor.midea_heat_pump_heating_month_cop` | ratio | 2F11 · `SysHeatMonthCOPEER` | Συντελεστής απόδοσης θέρμανσης κατά SmartHome του μήνα. |
| `sensor.midea_heat_pump_heating_year_electricity` | kWh | 2F11 · `SysHeatYearElecConsum` | Ηλεκτρική κατανάλωση θέρμανσης του έτους. |
| `sensor.midea_heat_pump_heating_year_thermal_output` | kWh | 2F11 · `SysHeatYearCapacity` | Παραγόμενη θερμότητα θέρμανσης του έτους. |
| `sensor.midea_heat_pump_heating_year_cop` | ratio | 2F11 · `SysHeatYearCOPEER` | Συντελεστής απόδοσης θέρμανσης κατά SmartHome του έτους. |
| `sensor.midea_heat_pump_heating_total_electricity` | kWh | 2F11 · `SysHeatElecConsum` | Ηλεκτρική κατανάλωση θέρμανσης από την έναρξη του μετρητή. |
| `sensor.midea_heat_pump_heating_total_thermal_output` | kWh | 2F11 · `SysHeatCapacity` | Παραγόμενη θερμότητα θέρμανσης από την έναρξη του μετρητή. |
| `sensor.midea_heat_pump_heating_total_cop` | ratio | 2F11 · `SysHeatCOPEER` | Συντελεστής απόδοσης θέρμανσης κατά SmartHome από την έναρξη του μετρητή. |
| `sensor.midea_heat_pump_heating_curve_outdoor_point_1` | °C | 2080 · `t4H1` | Εξωτερική θερμοκρασία σημείου 1 της καμπύλης. |
| `sensor.midea_heat_pump_heating_curve_water_point_1` | °C | 2080 · `t1SetH1` | Στόχος νερού για την εξωτερική θερμοκρασία του σημείου 1. |
| `sensor.midea_heat_pump_heating_curve_outdoor_point_2` | °C | 2080 · `t4H2` | Εξωτερική θερμοκρασία σημείου 2 της καμπύλης. |
| `sensor.midea_heat_pump_heating_curve_water_point_2` | °C | 2080 · `t1SetH2` | Στόχος νερού για την εξωτερική θερμοκρασία του σημείου 2. |

## Heat Pump Advisor

Προαιρετική τοπική ανάλυση · [Προφίλ και αποτελέσματα](profile.el.md)

| Entity ID | Ερμηνεία |
|---|---|
| `sensor.midea_heat_pump_advisor_assessment` | Τρέχουσες συνθήκες. Έλεγξε coverage, evidence, reference_quality και thermal. |
| `sensor.midea_heat_pump_advisor_confidence` | Στήριξη τρέχουσας εκτίμησης, διαφορετική από τον βαθμό πρότασης καμπύλης. |
| `sensor.midea_heat_pump_advisor_last_start` | Συνθήκες στην τελευταία παρατηρημένη εκκίνηση συμπιεστή. Έλεγξε observed_at. |
| `sensor.midea_heat_pump_advisor_reference_temperature` | Έγκυρη ανεξάρτητη μέτρηση χώρου σε °C. |
| `sensor.midea_heat_pump_advisor_cold_weather` | Αξιολόγηση ψυχρού τρίτου του εξωτερικού εύρους. |
| `sensor.midea_heat_pump_advisor_middle_range` | Αξιολόγηση μεσαίου τρίτου. |
| `sensor.midea_heat_pump_advisor_mild_weather` | Αξιολόγηση ήπιου τρίτου. |
| `binary_sensor.midea_heat_pump_advisor_ventilation` | Άνοιγμα επαφής ή πιθανός αερισμός. Έλεγξε το evidence. |
| `binary_sensor.midea_heat_pump_advisor_possible_draft` | Τοπική πτώση σε σύγκριση με ανεξάρτητα ενημερωμένο δωμάτιο. |
