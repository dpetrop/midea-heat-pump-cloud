# Midea Heat Pump Cloud · 0.2.1

Document version: 5<br>
Last modified: 2026-12-27

<img src="custom_components/midea_heat_pump_cloud/brand/icon.png" width="88" alt="Midea Heat Pump Cloud">

[English](#compatibility) · [Ελληνικά](#ελληνικά) · [Marketplace](MARKETPLACE.md)

Read-only Home Assistant integration for Midea C3 air-to-water heat pumps connected to SmartHome. This independent community project uses an unofficial cloud API. It does not expose controls or issue commands to change appliance settings. It works independently of Midea AC LAN.

[All 48 entities](docs/entities.md) · [Και οι 48 ενδείξεις](docs/entities.el.md) · [Cards / Κάρτες](docs/cards.md)

## Screenshots · Στιγμιότυπα

![Heat pump dashboard showing supply and return water, the heating curve and heating COP](docs/images/heat-pump-dashboard.png)

**Dashboard** · The [optional panels](docs/cards.md) show compressor activity, water temperatures, the weather compensation curve and heating efficiency. The layout is an example.

**Πίνακας ελέγχου** · Οι [προαιρετικές κάρτες](docs/cards.md) δείχνουν τη λειτουργία του συμπιεστή, την προσαγωγή και επιστροφή νερού, την καμπύλη αντιστάθμισης και τον συντελεστή απόδοσης θέρμανσης.

<details>
<summary>Integration and device details · Ενσωμάτωση και αισθητήρες</summary>

**Midea Heat Pump Cloud** · One device with all 48 entities, including the four optional curve readings. The screenshots show the tested 0.2.0 installation.

**Midea Heat Pump Cloud** · Η δοκιμασμένη εγκατάσταση 0.2.0 με μία συσκευή και 48 οντότητες, μαζί με τις τέσσερις προαιρετικές τιμές της καμπύλης.

![Home Assistant integration overview with one device and 48 entities](docs/images/integration.png)

**Device info & Sensors** · A selection of readings from the C3 controller. See the [full entity list](docs/entities.md).

**Πληροφορίες συσκευής και αισθητήρες** · Ενδεικτικές μετρήσεις του χειριστηρίου C3. Δες τον [πλήρη κατάλογο](docs/entities.el.md).

![C3 device model, compressor sensors, heating status and curve settings](docs/images/device-sensors.png)

</details>

## Compatibility

**Tested installation** · Home Assistant Green, Midea MHC-V10W/D2N8-B2 with KJRH-120L2, C3 / 17100007, Wi-Fi firmware 150062000019 and HMI V2.0.0.149. The installed 0.2.0 integration provided the reference readings. This package targets HA 2026.12 or later. No local port, device IP or LAN key is required.

**Other models** · Discovery accepts SmartHome C3 devices. The exact combination above is the only confirmed setup. Other C3 firmware is experimental. AC appliances and products outside C3 are filtered out.

The SmartHome query format was tested with a KJRH-120L2 controller, model family 17100007. Other C3 controllers may provide different tables, units or missing readings. One entry monitors one selected pump. The cloud service and an internet connection are required. Separate logins to SmartHome may invalidate a session.

## Install

1. Copy `custom_components/midea_heat_pump_cloud` into the Home Assistant configuration folder under `custom_components`. Avoid overwriting a different installation. Restart Home Assistant Core if the new integration does not appear.
2. Open **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**.
3. Enter the SmartHome email and password. Choose the C3 device by model family and the last four digits of its appliance ID. Set its name and polling interval (5–60 minutes).
4. Enable curve readings only if wanted. Use **Configure** to change the interval or curve option.

HA stores credentials in the local config entry. Protect HA access and backups. Never attach credentials, appliance IDs, serials, network details or raw cloud logs to issues.

## Readings

The integration has 44 basic entities including a sample timestamp, and four optional heating curve temperatures. Check the user interface of the controller before using model-dependent units such as water flow. Temperature targets and measured temperatures are distinct. Missing data, out-of-range temperatures and zero COP are unavailable. A mode of heat does not imply the compressor is running.

| Table | Data |
| --- | --- |
| 2010 | Basic status, zone 1, operating mode, outdoor temperature, faults |
| 20B0 | Supply, return, room Ta, water target, flow, compressor, fan, pump and defrost |
| 2F11 | Heating electricity, thermal output and COP for day, week, month, year and lifetime. Cooling electricity total |
| 2F12 | Overall electricity, thermal output, COP and instantaneous COP |
| 2080 | Optional heating curve pairs T4H1 → T1SetH1 and T4H2 → T1SetH2 |

The four curve readings come from the controller configuration table. They may be absent or unrelated to a preset curve. Verify values against the controller. A successful curve read is cached for one hour. Missing curve data is retried after 15 minutes. A missing optional table does not replace values with zero.

Use a single lifetime electricity counter for an energy source. Adding the same consumption again via daily counters, subtotals or an external meter double-counts energy. The integration does not modify the Energy dashboard.

## Development

Run `python -m pip install midea-lan==2026.12.0 PyYAML` in an isolated environment, then `python -B -m unittest discover -s tests`. Tests use synthetic inputs only. The adapter uses private library methods. Check upstream compatibility before changing the pinned version, particularly when co-installed with Midea AC LAN.

## Suggested dashboard

Use [the native overview card](examples/overview.yaml) without frontend dependencies. Find the prefix of the compressor sensor in **Developer Tools → States**. Replace `midea_heat_pump` in the YAML with that prefix, including any custom name. Match individual entity IDs if renamed. Paste it under **Edit dashboard → Add card → Manual**. The card includes a 24-hour temperature graph. A nonzero compressor frequency indicates compressor operation. Selected heat mode alone does not confirm heat delivery.

The optional [graphical card](examples/heat-pump-panel.js) supports five panels. Copy it to `www/heat-pump-panel.js`, register `/local/heat-pump-panel.js?v=1` as a JavaScript module in **Settings → Dashboards → Resources**, then adapt [the example](examples/panels.yaml). Keep `stale_minutes` longer than the configured refresh interval. The panel labels are in English. The examples are separate from the automatic integration install.

Version 0.2.1 packages the bilingual reference, parameterized examples and offline checks. See [Publishing to Marketplace](MARKETPLACE.md) for the release checklist.

## Ελληνικά

**Δοκιμασμένο σύστημα** · Home Assistant Green, Midea MHC-V10W/D2N8-B2, χειριστήριο KJRH-120L2, C3 / 17100007, Wi-Fi 150062000019 και HMI V2.0.0.149. Οι μετρήσεις αναφοράς προέρχονται από την εγκατεστημένη 0.2.0. Το πακέτο στοχεύει σε HA 2026.12 ή νεότερο. Άλλες συσκευές C3 μπορεί να αναγνωριστούν αλλά δεν έχουν επιβεβαιωθεί. Τα κλιματιστικά τύπου AC εξαιρούνται.

**Εγκατάσταση** · Αντέγραψε τον φάκελο `custom_components/midea_heat_pump_cloud` στη θέση `config/custom_components/midea_heat_pump_cloud` της εγκατάστασής σου. Αν χρειαστεί, επανεκκίνησε το Core. Άνοιξε **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**. Συνδέσου με τον λογαριασμό SmartHome και επίλεξε τη συσκευή βάσει οικογένειας και τελευταίων τεσσάρων ψηφίων. Ρύθμισε όνομα, διάστημα 5–60 λεπτών και ανάγνωση καμπύλης. Άλλαξε τις επιλογές από **Configure**.

[Κατάλογος 44 βασικών και 4 προαιρετικών ενδείξεων](docs/entities.el.md) · [Παραδείγματα καρτών](docs/cards.md)

Για προβλήματα σύνδεσης έλεγξε πρώτα την εφαρμογή SmartHome και τυχόν λήξη συνεδρίας. Η αποτυχία προαιρετικού πίνακα δεν ακυρώνει τις υπόλοιπες μετρήσεις. Η ανάγνωση καμπύλης επαναλαμβάνεται μετά από μία ώρα ή μετά από 15 λεπτά σε αποτυχία, στον επόμενο κύκλο. Για ενέργεια χρησιμοποίησε έναν αθροιστικό μετρητή ανά πηγή ώστε να μην προστίθεται δεύτερη φορά το ίδιο φορτίο.

Η ενσωμάτωση διαβάζει μόνο την επιλεγμένη αντλία. Από **Settings → Devices & services → Add integration → Midea Heat Pump Cloud** σύνδεσε τον λογαριασμό SmartHome και επίλεξε την αντλία. Η συνιστώμενη αρχική περίοδος είναι πέντε λεπτά. Η λειτουργία απαιτεί σύνδεση στο διαδίκτυο. Μην προσθέσεις ξανά την ίδια κατανάλωση στο Energy αν καλύπτεται ήδη από εξωτερικό μετρητή.

Η έκδοση 0.2.1 περιλαμβάνει εικονίδια, παραδείγματα καρτών και ελέγχους δημοσίευσης. Ο λογαριασμός αποθηκεύεται στην καταχώριση του HA. Προστάτευσε τα αντίγραφα ασφαλείας σου. Το ανεπίσημο API του SmartHome μπορεί να αλλάξει και ορισμένες εκδόσεις χειριστηρίων να μην επιστρέφουν όλα τα πεδία.

Οι 44 βασικές ενδείξεις περιλαμβάνουν θερμοκρασίες, ροή, συμπιεστή, κυκλοφορητή, απόψυξη, σφάλματα, ηλεκτρική κατανάλωση, θερμική παραγωγή και COP. Τα τέσσερα προαιρετικά πεδία αντιστάθμισης ανανεώνονται ανά ώρα μετά από επιτυχή ανάγνωση. Η συχνότητα του συμπιεστή και η ένδειξη θέρμανσης βοηθούν να διακρίνεις τη λειτουργία από την αναμονή. Με μηδενική ροή οι θερμοκρασίες στις συνδέσεις της αντλίας δεν περιγράφουν τη θερμοκρασία όλου του δαπέδου.

Για την [απλή κάρτα](examples/overview.yaml), βρες τα entity IDs στο **Developer Tools → States**, αντικατάστησε το πρόθεμα `midea_heat_pump` και επικόλλησε το YAML στο **Edit dashboard → Add card → Manual**. Για τις [γραφικές κάρτες](examples/panels.yaml), αντέγραψε το αρχείο JavaScript του παραδείγματος στο `www` και δήλωσέ το ως JavaScript module στη διαδρομή που αναφέρεται παραπάνω. Τα παραδείγματα εγκαθίστανται χωριστά και δεν απαιτούν πραγματικά στοιχεία άλλου χρήστη.

Ο [οδηγός Marketplace](MARKETPLACE.md) περιγράφει το αποθετήριο, την άδεια, τους ελέγχους και την υποβολή στον κατάλογο.
