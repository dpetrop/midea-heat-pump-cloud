# Midea Heat Pump Cloud · 0.2.4

Document version: 12<br>
Last modified: 2026-12-29

<img src="custom_components/midea_heat_pump_cloud/brand/icon.png" width="88" alt="Midea Heat Pump Cloud">

[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=dpetrop&repository=midea-heat-pump-cloud&category=integration)

[English](#compatibility) · [Ελληνικά](#ελληνικά) · [Marketplace](MARKETPLACE.md) · [Release notes / Σημειώσεις έκδοσης](https://github.com/dpetrop/midea-heat-pump-cloud/releases/latest)

Read-only Home Assistant integration for Midea C3 air-to-water heat pumps connected to SmartHome. This independent community project uses an unofficial cloud API. It does not expose controls or issue commands to change appliance settings. It works independently of Midea AC LAN.

[All 48 entities](docs/entities.md) · [Και οι 48 ενδείξεις](docs/entities.el.md) · [Cards / Κάρτες](docs/cards.md)

## Screenshots · Στιγμιότυπα

![Heat pump dashboard showing supply and return water, the heating curve and heating COP](docs/images/heat-pump-dashboard.png)

**Dashboard** · The [optional panels](docs/cards.md) show compressor activity, water temperatures, the weather compensation curve and heating efficiency. The layout is an example.

**Πίνακας ελέγχου** · Οι [προαιρετικές κάρτες](docs/cards.md) δείχνουν τη λειτουργία του συμπιεστή, την προσαγωγή και επιστροφή νερού, την καμπύλη αντιστάθμισης και τον συντελεστή απόδοσης θέρμανσης.

### Native overview · Ενσωματωμένες κάρτες HA

[Use the YAML](examples/overview.yaml) with built-in Tile and History graph cards. Replace the entity IDs and paste into **Edit dashboard → Add card → Manual**. Recorder history is needed for the graph.

[Το έτοιμο YAML](examples/overview.yaml) χρησιμοποιεί μόνο Tile και History graph του HA. Άλλαξε τα entity IDs και επικόλλησε στο **Edit dashboard → Add card → Manual**. Το διάγραμμα χρειάζεται ιστορικό Recorder.

| Light · Desktop | Dark · Mobile |
|---|---|
| ![Native tiles and 24-hour water temperatures in light mode](docs/images/native-light.png) | ![Mobile view of supply, return and target in dark mode](docs/images/native-dark.png) |

*Local previews with synthetic readings and example themes. Actual appearance depends on your HA version and theme.*<br>
*Τοπικές προεπισκοπήσεις με συνθετικές τιμές και ενδεικτικά θέματα. Η εμφάνιση εξαρτάται από την έκδοση και το θέμα του HA.*

### Integration and device details · Ενσωμάτωση και αισθητήρες

**Midea Heat Pump Cloud** · One device with all 48 entities, including the four optional curve readings. The screenshots show the tested 0.2.0 installation.

**Midea Heat Pump Cloud** · Η δοκιμασμένη εγκατάσταση 0.2.0 με μία συσκευή και 48 οντότητες, μαζί με τις τέσσερις προαιρετικές τιμές της καμπύλης.

![Home Assistant integration overview with one device and 48 entities](docs/images/integration.png)

**Device info & Sensors** · A selection of readings from the C3 controller. See the [full entity list](docs/entities.md).

**Πληροφορίες συσκευής και αισθητήρες** · Ενδεικτικές μετρήσεις του χειριστηρίου C3. Δες τον [πλήρη κατάλογο](docs/entities.el.md).

![C3 device model, compressor sensors, heating status and curve settings](docs/images/device-sensors.png)

## Compatibility

**Tested installation** · Home Assistant Green, Midea MHC-V10W/D2N8-B2 with KJRH-120L2, C3 / 17100007, Wi-Fi firmware 150062000019 and HMI V2.0.0.149. The installed 0.2.0 integration provided the reference readings. This package targets HA 2026.12 or later. No local port, device IP or LAN key is required.

**Other models** · Discovery accepts SmartHome C3 devices. The exact combination above is the only confirmed setup. Other C3 firmware is experimental. AC appliances and products outside C3 are filtered out.

The SmartHome query format was tested with a KJRH-120L2 controller, model family 17100007. Other C3 controllers may provide different tables, units or missing readings. One entry monitors one selected pump. The cloud service and an internet connection are required. Separate logins to SmartHome may invalidate a session.

## Install

Choose one method. Before catalog inclusion, use the badge above to add this custom repository as an administrator with GitHub connected.

- **Marketplace** · Open **Settings → Marketplace** and select **Midea Heat Pump Cloud** once listed, or use the published repository link before catalog inclusion. Follow the installation prompt. Home Assistant puts the integration in the correct folder automatically. Skip the manual copy. First installation supports immediate setup. After an update follow any restart prompt.
- **Manual** · Copy the release folder `custom_components/midea_heat_pump_cloud` into your HA configuration directory under `custom_components`. Check that `custom_components/midea_heat_pump_cloud/manifest.json` exists. Restart Home Assistant Core if needed.

### Setup

1. Open **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**.
2. Enter your SmartHome email and password. Choose the C3 device by model family and the last four digits of its appliance ID.
3. Choose a device name, polling interval and whether to read heating curve points. The optional [dashboard examples](docs/cards.md) are separate from both installation methods.

### Polling interval

Start with **5 minutes**, the default and minimum. This is the interval tested for tracking compressor operation and water temperatures. A short cycle can start and stop between samples. These readings are unsuitable for safety alerts.

| Goal | Interval | Approximate polls per hour |
|---|---|---|
| Follow heating, circulation and defrost | 5 min | 12 |
| Review temperature and energy trends with fewer cloud requests | 10–15 min | 4–6 |
| Occasional totals, with less detail in history | 30–60 min | 1–2 |

Change **Polling interval in minutes** under **Settings → Devices & services → Midea Heat Pump Cloud → Configure** (5–60). A normal cycle queries four tables for the whole pump. Login, discovery and the optional curve are extra. Curve values are cached for one hour and retried after 15 minutes on failure, at the next eligible poll. **Last reading** marks a successful main query and does not guarantee every optional table refreshed. For the optional graphical panels set `stale_minutes` to about twice the interval plus two minutes (12 for 5, 32 for 15). The native card needs no such setting.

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

## Diagnostics

**Experimental R290 support (17100003).** If both the default and explicit responses omit the table ID, each must independently contain a recognized operating mode, Zone 1 power state and heating curve switch together. Conflicting or malformed markers are rejected. Optional readings still need their own table IDs. A failed setup shows a compact summary for each attempt, including the response format, field counts and recognized hints (`mode`, `zone`, `curve`, `t4`) without values. Share that message if the diagnostics menu is unavailable.

Initial setup reuses the discovery session. SmartHome may still sign out another client on the same account. For C3 / 17100003 only, if the default response lacks a table marker or identifies another table, the integration requests table `2010` explicitly once. The summary shows both `default` and `2010` in this case. A cloud error or timeout does not trigger this extra request.

Open **Settings → Devices & services → Midea Heat Pump Cloud**. On the affected entry, select **⋮ → Download diagnostics**. If setup is retrying and the option is missing, share only the short failure reason shown by Home Assistant (for example, `2010: unexpected_table`).

Share only `data.model_family` and `data.last_poll` after reviewing them. The file and its name may contain other Home Assistant metadata. Never post the whole file, raw replies, credentials, IDs or logs. The snapshot uses the latest poll and makes no extra cloud requests. It lists table codes and recognized field names without readings. Unknown keys are counted only. Discovery of C3 / 17100003 does not establish reading compatibility.

## Suggested dashboard

Use [the native overview card](examples/overview.yaml) without frontend dependencies. Find the prefix of the compressor sensor in **Developer Tools → States**. Replace `midea_heat_pump` in the YAML with that prefix, including any custom name. Match individual entity IDs if renamed. Paste it under **Edit dashboard → Add card → Manual**. The card includes a 24-hour temperature graph. A nonzero compressor frequency indicates compressor operation. Selected heat mode alone does not confirm heat delivery.

The optional [graphical card](examples/heat-pump-panel.js) supports five panels. Copy it to `www/heat-pump-panel.js`, register `/local/heat-pump-panel.js?v=1` as a JavaScript module in **Settings → Dashboards → Resources**, then adapt [the example](examples/panels.yaml). Keep `stale_minutes` longer than the configured refresh interval. The panel labels are in English. The examples are separate from the automatic integration install.

The package includes bilingual documentation, configurable examples and offline tests. See [Publishing to Marketplace](MARKETPLACE.md) for the release checklist.

## Ελληνικά

### Διαγνωστικά

**Πειραματική υποστήριξη R290 (17100003).** Αν λείπει ο κωδικός πίνακα και στις δύο απαντήσεις, καθεμία πρέπει να περιέχει μαζί αναγνωρίσιμη λειτουργία, κατάσταση ζώνης 1 και διακόπτη καμπύλης αντιστάθμισης. Αντικρουόμενοι ή μη έγκυροι δείκτες απορρίπτονται. Οι προαιρετικές μετρήσεις απαιτούν ακόμη τον δικό τους κωδικό πίνακα. Αν η εγκατάσταση αποτύχει και δεν υπάρχει μενού διαγνωστικών, αρκεί η σύντομη σύνοψη με τη μορφή απάντησης, το πλήθος πεδίων και τις ενδείξεις `mode`, `zone`, `curve`, `t4` που αναγνωρίστηκαν, χωρίς τις τιμές τους.

Η αρχική εγκατάσταση χρησιμοποιεί την ίδια συνεδρία με την αναζήτηση συσκευών. Το SmartHome μπορεί ακόμη να αποσυνδέσει άλλη εφαρμογή του ίδιου λογαριασμού. Μόνο για C3 / 17100003, αν η πρώτη απάντηση δεν αναφέρει πίνακα ή αναφέρει διαφορετικό πίνακα, η ενσωμάτωση ζητά ρητά τον `2010` μία φορά. Τότε η αναφορά δείχνει και `default` και `2010`. Το επιπλέον αίτημα δεν γίνεται σε σφάλμα cloud ή λήξη χρόνου αναμονής.

Στο **Settings → Devices & services → Midea Heat Pump Cloud**, επίλεξε **⋮ → Download diagnostics** στην καταχώριση της αντλίας. Αν η αρχική φόρτωση επαναλαμβάνεται και η επιλογή λείπει, στείλε μόνο τη σύντομη αιτία που δείχνει το Home Assistant, π.χ. `2010: unexpected_table`.

Έλεγξε και κοινοποίησε μόνο τα `data.model_family` και `data.last_poll`. Το αρχείο και το όνομά του μπορεί να περιέχουν άλλα στοιχεία του Home Assistant. Μην ανεβάζεις ολόκληρο το αρχείο, απαντήσεις του cloud, κωδικούς, αναγνωριστικά ή logs. Η αναφορά δείχνει πίνακες και γνωστά ονόματα πεδίων από την τελευταία ανάγνωση, χωρίς τιμές ή πρόσθετη επικοινωνία. Τα άγνωστα πεδία καταμετρώνται μόνο. Η αναγνώριση του C3 / 17100003 δεν επιβεβαιώνει συμβατότητα με τις μετρήσεις.

**Δοκιμασμένο σύστημα** · Home Assistant Green, Midea MHC-V10W/D2N8-B2, χειριστήριο KJRH-120L2, C3 / 17100007, Wi-Fi 150062000019 και HMI V2.0.0.149. Οι μετρήσεις αναφοράς προέρχονται από την εγκατεστημένη 0.2.0. Το πακέτο στοχεύει σε HA 2026.12 ή νεότερο. Άλλες συσκευές C3 μπορεί να αναγνωριστούν αλλά δεν έχουν επιβεβαιωθεί. Τα κλιματιστικά τύπου AC εξαιρούνται.

### Εγκατάσταση

Διάλεξε μία μέθοδο. Μέχρι την ένταξη στον κατάλογο, πάτησε το κουμπί Marketplace στην αρχή της σελίδας για να προσθέσεις το repository ως διαχειριστής με συνδεδεμένο λογαριασμό GitHub.

- **Marketplace** · Στο **Settings → Marketplace** επίλεξε **Midea Heat Pump Cloud** μόλις καταχωριστεί ή άνοιξε τον σύνδεσμο του δημοσιευμένου repository μέχρι να ενταχθεί στον κατάλογο. Ακολούθησε τα βήματα εγκατάστασης. Το HA τοποθετεί τα αρχεία αυτόματα. Παράλειψε τη χειροκίνητη αντιγραφή. Η αρχική ρύθμιση μπορεί να γίνει αμέσως. Σε αναβάθμιση ακολούθησε τυχόν προτροπή επανεκκίνησης.
- **Χειροκίνητα** · Αντέγραψε τον φάκελο `custom_components/midea_heat_pump_cloud` του release μέσα στο `custom_components` του HA. Επιβεβαίωσε ότι υπάρχει το `custom_components/midea_heat_pump_cloud/manifest.json`. Αν χρειαστεί επανεκκίνησε το Core.

Άνοιξε **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**, συνδέσου με SmartHome και επίλεξε την αντλία βάσει οικογένειας και τελευταίων τεσσάρων ψηφίων. Ρύθμισε όνομα, διάστημα και προαιρετική ανάγνωση καμπύλης. Τα [παραδείγματα καρτών](docs/cards.md) προστίθενται χωριστά και στις δύο περιπτώσεις.

### Κάθε πότε να γίνεται ανάγνωση

Ξεκίνησε με **5 λεπτά**. Είναι η προεπιλεγμένη και ελάχιστη τιμή που δοκιμάστηκε για συμπιεστή και θερμοκρασίες νερού. Ένας σύντομος κύκλος μπορεί να ολοκληρωθεί ανάμεσα σε δύο μετρήσεις. Μη βασίζεσαι σε αυτές για ειδοποιήσεις ασφαλείας.

| Χρήση | Διάστημα | Περίπου κύκλοι ανά ώρα |
|---|---|---|
| Θέρμανση, κυκλοφορία και απόψυξη | 5 λεπτά | 12 |
| Τάσεις θερμοκρασίας και ενέργειας με λιγότερα αιτήματα στο cloud | 10–15 λεπτά | 4–6 |
| Περιστασιακός έλεγχος συνόλων με αραιότερο ιστορικό | 30–60 λεπτά | 1–2 |

Στο **Settings → Devices & services → Midea Heat Pump Cloud → Configure** άλλαξε το **Polling interval in minutes** (5–60). Κάθε κανονικός κύκλος διαβάζει τέσσερις πίνακες για όλη την αντλία. Η σύνδεση, η αναζήτηση συσκευής και η προαιρετική καμπύλη απαιτούν επιπλέον αιτήματα. Το **Last reading** δείχνει επιτυχή βασική ανάγνωση, ακόμη και αν λείπει προαιρετικός πίνακας. Για τις γραφικές κάρτες όρισε το `stale_minutes` περίπου στο διπλάσιο του διαστήματος συν δύο λεπτά (12 για 5, 32 για 15). Η native κάρτα δεν χρειάζεται αυτή τη ρύθμιση.

[Κατάλογος 44 βασικών και 4 προαιρετικών ενδείξεων](docs/entities.el.md) · [Παραδείγματα καρτών](docs/cards.md)

Για προβλήματα σύνδεσης έλεγξε πρώτα την εφαρμογή SmartHome και τυχόν λήξη συνεδρίας. Η αποτυχία προαιρετικού πίνακα δεν ακυρώνει τις υπόλοιπες μετρήσεις. Η ανάγνωση καμπύλης επαναλαμβάνεται μετά από μία ώρα ή μετά από 15 λεπτά σε αποτυχία, στον επόμενο κύκλο. Για ενέργεια χρησιμοποίησε έναν αθροιστικό μετρητή ανά πηγή ώστε να μην προστίθεται δεύτερη φορά το ίδιο φορτίο.

Η ενσωμάτωση διαβάζει μόνο την επιλεγμένη αντλία. Από **Settings → Devices & services → Add integration → Midea Heat Pump Cloud** σύνδεσε τον λογαριασμό SmartHome και επίλεξε την αντλία. Η συνιστώμενη αρχική περίοδος είναι πέντε λεπτά. Η λειτουργία απαιτεί σύνδεση στο διαδίκτυο. Μην προσθέσεις ξανά την ίδια κατανάλωση στο Energy αν καλύπτεται ήδη από εξωτερικό μετρητή.

Το πακέτο περιλαμβάνει εικονίδια, παραδείγματα καρτών και ελέγχους δημοσίευσης. Ο λογαριασμός αποθηκεύεται στην καταχώριση του HA. Προστάτευσε τα αντίγραφα ασφαλείας σου. Το ανεπίσημο API του SmartHome μπορεί να αλλάξει και ορισμένες εκδόσεις χειριστηρίων να μην επιστρέφουν όλα τα πεδία.

Οι 44 βασικές ενδείξεις περιλαμβάνουν θερμοκρασίες, ροή, συμπιεστή, κυκλοφορητή, απόψυξη, σφάλματα, ηλεκτρική κατανάλωση, θερμική παραγωγή και COP. Τα τέσσερα προαιρετικά πεδία αντιστάθμισης ανανεώνονται ανά ώρα μετά από επιτυχή ανάγνωση. Η συχνότητα του συμπιεστή και η ένδειξη θέρμανσης βοηθούν να διακρίνεις τη λειτουργία από την αναμονή. Με μηδενική ροή οι θερμοκρασίες στις συνδέσεις της αντλίας δεν περιγράφουν τη θερμοκρασία όλου του δαπέδου.

Για την [απλή κάρτα](examples/overview.yaml), βρες τα entity IDs στο **Developer Tools → States**, αντικατάστησε το πρόθεμα `midea_heat_pump` και επικόλλησε το YAML στο **Edit dashboard → Add card → Manual**. Για τις [γραφικές κάρτες](examples/panels.yaml), αντέγραψε το αρχείο JavaScript του παραδείγματος στο `www` και δήλωσέ το ως JavaScript module στη διαδρομή που αναφέρεται παραπάνω. Τα παραδείγματα εγκαθίστανται χωριστά και δεν απαιτούν πραγματικά στοιχεία άλλου χρήστη.

Ο [οδηγός Marketplace](MARKETPLACE.md) περιγράφει το αποθετήριο, την άδεια, τους ελέγχους και την υποβολή στον κατάλογο.
