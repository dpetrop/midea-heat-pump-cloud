# Midea Heat Pump Cloud · 0.5.1

Document version: 27<br>
Last modified: 2026-12-31

<img src="custom_components/midea_heat_pump_cloud/brand/icon.png" width="88" alt="Midea Heat Pump Cloud">

[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=dpetrop&repository=midea-heat-pump-cloud&category=integration)

[English](#heat-pump-advisor) · [Ελληνικά](#ελληνικά) · [Marketplace](MARKETPLACE.md) · [Release notes / Σημειώσεις έκδοσης](https://github.com/dpetrop/midea-heat-pump-cloud/releases/latest)

Read-only Home Assistant integration for Midea C3 air-to-water heat pumps connected to SmartHome. This independent community project uses an unofficial cloud API. It does not expose controls or issue commands to change appliance settings. It works independently of Midea AC LAN.

[Heat Pump Advisor · Profile wizard & thermal learning / Οδηγός και θερμική εκμάθηση](docs/advisor.md) · [Entity reference](docs/entities.md) · [Κατάλογος ενδείξεων](docs/entities.el.md) · [Cards / Κάρτες](docs/cards.md)

## Heat Pump Advisor

**Too warm on mild days but comfortable when it freezes?** Select **Mild** to see whether the room repeatedly ran above target, how many days support that finding and which end of the heating curve deserves a closer look.

**Το σπίτι ζεσταίνεται υπερβολικά τις ήπιες ημέρες, ενώ στο κρύο είναι άνετο;** Επίλεξε το ήπιο τμήμα της καμπύλης. Δες πόσο συχνά ο χώρος ξεπέρασε τον στόχο, πόσες ημέρες στηρίζουν την εκτίμηση και ποιο άκρο της καμπύλης αξίζει να ελέγξεις.

| Curve · Where to look | Learning · Which hours counted |
|---|---|
| <img src="docs/images/advisor-curve-en.png" width="395" alt="Mild band with eight qualifying days and a recommendation to review Point 2"> | <img src="docs/images/advisor-learning-en.png" width="395" alt="Used and excluded compressor hours, response time, residual heat and heat loss estimates"> |

*Illustrative readings from separate examples. The Advisor never changes pump settings.*
*Ενδεικτικές μετρήσεις από διαφορετικά παραδείγματα. Ο Advisor δεν αλλάζει τις ρυθμίσεις της αντλίας.*

**Measurements come first.** The Advisor compares actual room and water temperatures against their targets across three outdoor bands. After an interruption it waits for stable heating before counting time again. Construction details help interpret the results. They cannot generate a recommendation without measured evidence.

**Προτεραιότητα έχουν οι πραγματικές μετρήσεις του σπιτιού.** Ο Advisor συγκρίνει τις θερμοκρασίες χώρου και νερού με τους στόχους τους σε τρεις ζώνες εξωτερικής θερμοκρασίας. Μετά από διαταραχή περιμένει να σταθεροποιηθεί η θέρμανση. Τα κατασκευαστικά στοιχεία βοηθούν στην ερμηνεία των αποτελεσμάτων. Από μόνα τους δεν αρκούν για πρόταση.

**Start with six simple answers.** Unknown is fine. Keep the preset settling time and comfort tolerance if unsure. The optional card guides you through the profile in four steps.

**Ξεκίνησε με έξι απλές ερωτήσεις.** Για όσα δεν γνωρίζεις επίλεξε Unknown ή άφησε κενό τον προαιρετικό αριθμό στην κάρτα. Μπορείς να κρατήσεις τις αρχικές τιμές σταθεροποίησης και ανοχής.

[English · Illustrated guide, all settings and results](docs/profile.md) · [Ελληνικά · Οδηγός με εικόνες, όλες οι παράμετροι και τα αποτελέσματα](docs/profile.el.md) · [Card setup / Εγκατάσταση κάρτας](docs/cards.md#heat-pump-advisor)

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

Two SmartHome C3 installations have provided real readings. Availability depends on firmware and connected sensors.

| Heat pump | Wired controller | SmartHome family | Evidence |
|---|---|---|---|
| Midea MHC-V10W/D2N8-B2 | KJRH-120L2 | C3 / 17100007 | Home Assistant Green, Wi-Fi 150062000019, HMI V2.0.0.149. 48 readings confirmed on 0.2.0. Historical measurements from this installation were used to evaluate the Advisor. |
| Midea M-Thermal Arctic R290 MHC-V16W/D2RN7 | KJRH-120L | C3 / 17100003 | [Community tests in issue #1](https://github.com/dpetrop/midea-heat-pump-cloud/issues/1) confirmed live extended readings on 0.2.8 and additional temperatures, pressure and performance calculations on 0.2.9. Experimental support. |

**Advisor prerequisites.** The second installation lacked a connected room thermostat. Full curve advice has not been verified there. Confirm a numeric room target, room temperature, heating status, compressor frequency and both curve points before expecting a recommendation. A working cloud connection alone cannot supply absent measurements.

This branch targets HA 2026.12 or later. Each entry monitors one pump through SmartHome over the internet. No local port, device IP or LAN key is required. Other C3 firmware is experimental. AC appliances and non-C3 devices are filtered out. Separate logins may invalidate a SmartHome session.

## Install

Choose one method. The Marketplace lists the stable release. Development builds are for manual testing.

- **Marketplace** · Open **Settings → Marketplace** and select **Midea Heat Pump Cloud**. Follow the installation prompt. Home Assistant puts the integration in the correct folder automatically. Skip the manual copy. First installation supports immediate setup. After an update follow any restart prompt.
- **Manual** · Copy the release folder `custom_components/midea_heat_pump_cloud` into your HA configuration directory under `custom_components`. Check that `custom_components/midea_heat_pump_cloud/manifest.json` exists. Restart Home Assistant Core if needed.

### Setup

1. Open **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**.
2. Enter your SmartHome email and password. Choose the C3 device by model family and the last four digits of its appliance ID.
3. Choose a device name, polling interval and whether to read heating curve points. The optional [dashboard examples](docs/cards.md) are separate from both installation methods.

### Polling interval

Keep **5 minutes** for everyday use (default). For short monitoring sessions try **2 minutes** first. A 1-minute interval increases cloud traffic further. SmartHome may rate-limit requests. Increase to 5–15 minutes if readings fail. The setting persists until you change it. Network delays and query time affect the actual cadence. A short cycle can start and stop between samples. These readings are unsuitable for safety alerts.

| Goal | Interval | Approximate polls per hour |
|---|---|---|
| Follow heating, circulation and defrost | 5 min | 12 |
| Review temperature and energy trends with fewer cloud requests | 10–15 min | 4–6 |
| Occasional totals, with less detail in history | 30–60 min | 1–2 |

Change **Polling interval in minutes** under **Settings → Devices & services → Midea Heat Pump Cloud → Configure** (1–60). Each poll can make several requests. On 17100003 below five minutes, if 20B0, 2F11 and 2F12 all return empty and 0010 succeeds, subsequent polls read the default and 0010 again, deferring those three empty pages until the first poll at or after five minutes (`deferred_empty`). A failed extended read restores the full sequence on the next poll. Login, discovery and the optional curve are extra. Curve values are cached for one hour and retried after 15 minutes on failure, at the next eligible poll. **Last reading** marks a successful main query and does not guarantee every optional table refreshed. For the optional graphical panels set `stale_minutes` to about twice the interval plus two minutes (12 for 5, 32 for 15). The native card needs no such setting.

HA stores credentials in the local config entry. Protect HA access and backups. Never attach credentials, appliance IDs, serials, network details or raw cloud logs to issues.

## Readings

The integration has 44 basic entities including a sample timestamp, and four optional heating curve temperatures. Check the user interface of the controller before using model-dependent units such as water flow. Temperature targets and measured temperatures are distinct. Missing data, out-of-range temperatures and zero COP are unavailable. A mode of heat does not imply the compressor is running.

| Table | Data |
| --- | --- |
| 0010 | Experimental extended read (decimal 16), C3 / 17100003 only |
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

**R290 estimates (17100003).** During active heating with the compressor running and defrost off, estimated heating output in kW is 1.163 × flow (m³/h) × (leaving − returning water temperature in °C). This assumes water without glycol. Instant COP divides this estimate by Unit 0 input power. Overall COP divides cumulative Unit 0 thermal output by cumulative electricity across modes. Reported 2F12 readings take priority. Verify the units before relying on estimates. Water pressure is unscaled. Diagnostics under 0010 list computed and rejected field names in `derived_fields` and `rejected_fields` without values.

**C3 / 17100003 · Zone targets and DHW.** One single-zone installation confirmed six DHW and Zone 2 settings despite having neither installed. The two new zone setpoints are settings, not measured water temperatures. In `data.last_poll.pages.2010.optional_checks`, `valid` means the format passed validation, `unsupported` means an unexpected value and `ambiguous` means a duplicate or separate object. A reported setting does not confirm installed hardware or active heating. The DHW target is distinct from measured tank or heating water temperature. Reload the entry if a field becomes valid later.

**Experimental 0010 read.** A complete unmarked default response and an empty 20B0 on 17100003 allow one extra read per poll (decimal 16). See `data.last_poll.pages.0010`. The three Unit 0 sensors use provisional units based on [another installation](https://github.com/sususweet/midea_auto_cloud/issues/290). Verify against SmartHome before using them for accounting. Avoid adding overlapping counters. Instantaneous power is distinct from daily consumption. Optional sensors require valid values at setup.

**Experimental R290 support (17100003).** A default response without a table ID can supply the main readings if a single object contains all 12 expected fields and either a valid outdoor temperature or recognized mode, Zone 1 power and heating curve states. Diagnostics show `2010: inferred_default`. Dedicated pages retain priority. Only on 17100003, an empty optional page can use validated readings found alongside the main fields in the same default object during this poll. Timeouts, API errors and conflicting pages do not trigger this fallback. The curve requires opt-in and all four points. This behavior has been tested with simulated replies. Confirmation on R290 hardware is pending.

Initial setup reuses the discovery session. SmartHome may still sign out another client on the same account. Only for C3 / 17100003, an incomplete unmarked response or a different table prompts one explicit `2010` query. Two unmarked responses must each contain recognized mode, zone and curve states together for this fallback. Malformed or conflicting markers are rejected. If setup fails, share the value-free summary on the integration card.

Open **Settings → Devices & services → Midea Heat Pump Cloud**. On the affected entry, select **⋮ → Download diagnostics**. If setup is retrying and the option is missing, share only the short failure reason shown by Home Assistant (for example, `2010: unexpected_table`).

Share only `data.model_family` and `data.last_poll` after reviewing them. The file and its name may contain other Home Assistant metadata. Never post the whole file, raw replies, credentials, IDs or logs. The snapshot uses the latest poll and makes no extra cloud requests. It lists table codes and recognized field names without readings. In each page, `groups` lists recognized fields by their usual table and data type, regardless of which query returned them. `unrecognized_count` (the card's `other`) includes fields outside the requested page. `unknown_count` counts fields outside the entire mapping. Only predefined technical names can appear in `technical_candidates`, with types only. These are leads for investigation, not additional entities. `from_default` lists fields used when a dedicated page was empty. Discovery of C3 / 17100003 does not establish reading compatibility.

## Suggested dashboard

Use [the native overview card](examples/overview.yaml) without frontend dependencies. Find the prefix of the compressor sensor in **Developer Tools → States**. Replace `midea_heat_pump` in the YAML with that prefix, including any custom name. Match individual entity IDs if renamed. Paste it under **Edit dashboard → Add card → Manual**. The card includes a 24-hour temperature graph. A nonzero compressor frequency indicates compressor operation. Selected heat mode alone does not confirm heat delivery.

The optional [graphical card](examples/heat-pump-panel.js) supports five panels. Copy it to `www/heat-pump-panel.js`, register `/local/heat-pump-panel.js?v=1` as a JavaScript module in **Settings → Dashboards → Resources**, then adapt [the example](examples/panels.yaml). Keep `stale_minutes` longer than the configured refresh interval. The panel labels are in English. The examples are separate from the automatic integration install.

The package includes bilingual documentation, configurable examples and offline tests. See [Publishing to Marketplace](MARKETPLACE.md) for the release checklist.

## Ελληνικά

### Heat Pump Advisor στην πράξη

| Ήπιες ημέρες · Έλεγχος καμπύλης | Προφίλ · Έλεγχος πριν την αποθήκευση |
|---|---|
| <img src="docs/images/advisor-curve-el.png" width="395" alt="Ήπια ζώνη με οκτώ ημέρες και πρόταση ελέγχου του δεύτερου σημείου"> | <img src="docs/images/advisor-review-el.png" width="395" alt="Σύνοψη των έξι βασικών απαντήσεων του προφίλ"> |

Στο παράδειγμα ο στόχος είναι 22,5°C και η διάμεση απόκλιση του χώρου είναι +0,7°C σε οκτώ ήπιες ημέρες. Ο Advisor προτείνει να ελέγξεις το δεύτερο σημείο. Το +0,7°C αφορά τη θερμοκρασία χώρου και δεν προσδιορίζει πόσο να αλλάξεις το νερό. Στο ψυχρό τμήμα οι δύο ημέρες παρατήρησης δεν αρκούν ακόμη για συμπέρασμα.

[Οδηγός τεσσάρων βημάτων, πίνακες παραμέτρων και ερμηνεία αποτελεσμάτων](docs/profile.el.md)

### Συμβατότητα

| Αντλία | Χειριστήριο | Οικογένεια | Τι επαληθεύτηκε |
|---|---|---|---|
| Midea MHC-V10W/D2N8-B2 | KJRH-120L2 | C3 / 17100007 | Home Assistant Green, Wi-Fi 150062000019, HMI V2.0.0.149. Επιβεβαιώθηκαν 48 ενδείξεις στην 0.2.0. Ο Advisor αξιολογήθηκε με πραγματικές μετρήσεις από την εγκατάσταση. |
| Midea M-Thermal Arctic R290 MHC-V16W/D2RN7 | KJRH-120L | C3 / 17100003 | [Δοκιμές χρήστη στο issue #1](https://github.com/dpetrop/midea-heat-pump-cloud/issues/1). Επιβεβαιώθηκαν πρόσθετες ενδείξεις στην 0.2.8 και θερμοκρασίες, πίεση και υπολογισμοί απόδοσης στην 0.2.9. Πειραματική υποστήριξη. |

Η δεύτερη εγκατάσταση δεν είχε συνδεδεμένο θερμοστάτη χώρου. Η πλήρης αξιολόγηση της καμπύλης δεν έχει επαληθευτεί εκεί. Απαιτούνται έγκυρος στόχος και θερμοκρασία χώρου, κατάσταση θέρμανσης, συχνότητα συμπιεστή και σημεία καμπύλης. Τα διαθέσιμα πεδία εξαρτώνται από εξοπλισμό και firmware.

Η έκδοση στοχεύει σε HA 2026.12 ή νεότερο. Κάθε καταχώριση παρακολουθεί μία αντλία μέσω SmartHome και απαιτεί σύνδεση στο διαδίκτυο. Άλλες συσκευές C3 έχουν πειραματική υποστήριξη. Τα κλιματιστικά τύπου AC εξαιρούνται.

### Διαγνωστικά

**Εκτιμήσεις R290 (17100003).** Στη θέρμανση με συμπιεστή σε λειτουργία και χωρίς απόψυξη, η θερμική ισχύς σε kW εκτιμάται από 1,163 × παροχή (m³/h) × (προσαγωγή − επιστροφή σε °C). Υποθέτουμε νερό χωρίς γλυκόλη. Το στιγμιαίο COP διαιρεί την εκτιμώμενη ισχύ με την ηλεκτρική ισχύ της μονάδας 0. Το συνολικό COP χρησιμοποιεί τον λόγο των αθροιστικών μετρητών θερμικής και ηλεκτρικής ενέργειας της ίδιας μονάδας, σε όλες τις λειτουργίες. Προτεραιότητα έχουν οι ενδείξεις του 2F12. Ελέγξτε τις μονάδες πριν αξιοποιήσετε τις εκτιμήσεις. Η πίεση εμφανίζεται χωρίς μονάδα. Στα διαγνωστικά του 0010, το `derived_fields` δείχνει υπολογισμένες ενδείξεις και το `rejected_fields` απορριφθείσες τιμές μόνο με τα ονόματα των πεδίων.

**C3 / 17100003 · Στόχοι ζωνών και ΖΝΧ.** Σε εγκατάσταση μίας ζώνης επιβεβαιώθηκαν έξι πεδία ΖΝΧ και ζώνης 2, παρότι δεν υπάρχει αυτός ο εξοπλισμός. Οι νέοι στόχοι ζωνών είναι ρυθμίσεις, όχι μετρήσεις νερού. Στο `data.last_poll.pages.2010.optional_checks`, το `valid` σημαίνει έγκυρη μορφή, το `unsupported` μη αναγνωρίσιμη τιμή και το `ambiguous` διπλό πεδίο ή διαφορετικό αντικείμενο. Οι ρυθμίσεις δεν αποδεικνύουν ύπαρξη εξοπλισμού ή ενεργή θέρμανση. Ο στόχος ΖΝΧ διαφέρει από τη μετρούμενη θερμοκρασία δοχείου ή προσαγωγής. Αν κάποιο πεδίο γίνει έγκυρο αργότερα, επίλεξε **Reload**.

**Πειραματική ανάγνωση 0010.** Όταν το 17100003 επιστρέφει πλήρη αρχική απάντηση χωρίς κωδικό και κενό 20B0, γίνεται έως ένα πρόσθετο αίτημα ανά κύκλο (δεκαδικό 16). Ελέγξτε το `data.last_poll.pages.0010`. Οι τρεις ενδείξεις Unit 0 είναι πειραματικές. Επιβεβαιώστε τις μονάδες στο SmartHome πριν τις χρησιμοποιήσετε για υπολογισμούς. Μην αθροίζετε μετρητές ίδιας κατανάλωσης. Η ένδειξη στιγμιαίας ισχύος δεν είναι ημερήσια κατανάλωση. [Αναφορά άλλης εγκατάστασης](https://github.com/sususweet/midea_auto_cloud/issues/290).

**Πειραματική υποστήριξη R290 (17100003).** Αν λείπει ο κωδικός πίνακα στην πρώτη απάντηση, γίνονται δεκτές οι βασικές ενδείξεις όταν ένα αντικείμενο περιέχει και τα 12 αναμενόμενα πεδία και είτε έγκυρη εξωτερική θερμοκρασία είτε αναγνωρίσιμες τιμές για τη λειτουργία, τη ζώνη 1 και την καμπύλη αντιστάθμισης. Στα διαγνωστικά εμφανίζεται `2010: inferred_default`. Προτεραιότητα έχουν οι ειδικοί πίνακες. Μόνο στο 17100003, αν ένας προαιρετικός πίνακας είναι κενός, χρησιμοποιούνται έγκυρες ενδείξεις που συνυπάρχουν με τα βασικά πεδία στο ίδιο αντικείμενο της αρχικής απάντησης του τρέχοντος κύκλου. Αυτό δεν ισχύει σε λήξη χρόνου, σφάλμα API ή αντικρουόμενες απαντήσεις. Για την καμπύλη απαιτούνται ενεργοποιημένη επιλογή και οι τέσσερις τιμές. Η συμπεριφορά δοκιμάστηκε με προσομοίωση και εκκρεμεί επιβεβαίωση σε πραγματική R290.

Η αρχική εγκατάσταση χρησιμοποιεί την ίδια συνεδρία με την αναζήτηση συσκευών. Το SmartHome μπορεί ακόμη να αποσυνδέσει άλλη εφαρμογή του ίδιου λογαριασμού. Μόνο για C3 / 17100003, αν η πρώτη απάντηση είναι ελλιπής χωρίς κωδικό ή αναφέρει άλλο πίνακα, ζητείται μία φορά ο `2010`. Αν λείπει ο κωδικός και στις δύο απαντήσεις, καθεμία πρέπει να περιέχει μαζί αναγνωρίσιμες τιμές λειτουργίας, ζώνης και καμπύλης. Αντικρουόμενοι ή μη έγκυροι κωδικοί απορρίπτονται. Σε αποτυχία αρκεί η σύνοψη χωρίς τιμές από την κάρτα της ενσωμάτωσης.

Στο **Settings → Devices & services → Midea Heat Pump Cloud**, επίλεξε **⋮ → Download diagnostics** στην καταχώριση της αντλίας. Αν η αρχική φόρτωση επαναλαμβάνεται και η επιλογή λείπει, στείλε μόνο τη σύντομη αιτία που δείχνει το Home Assistant, π.χ. `2010: unexpected_table`.

Έλεγξε και κοινοποίησε μόνο τα `data.model_family` και `data.last_poll`. Το αρχείο και το όνομά του μπορεί να περιέχουν άλλα στοιχεία του Home Assistant. Μην ανεβάζεις ολόκληρο το αρχείο, απαντήσεις του cloud, κωδικούς, αναγνωριστικά ή logs. Η αναφορά δείχνει πίνακες και γνωστά ονόματα πεδίων από την τελευταία ανάγνωση, χωρίς τιμές ή πρόσθετη επικοινωνία. Στο `groups` κάθε απάντησης φαίνονται τα αναγνωρισμένα πεδία ανά πίνακα και τύπο δεδομένων. Το `unrecognized_count` (`other` στην κάρτα) περιλαμβάνει και πεδία άλλων πινάκων. Το `unknown_count` μετρά όσα δεν αναγνωρίζει κανένας πίνακας. Το `technical_candidates` δείχνει μόνο προκαθορισμένα τεχνικά ονόματα και τύπους για διερεύνηση, χωρίς να δημιουργεί νέες οντότητες. Το `from_default` δείχνει ποιες ενδείξεις προήλθαν από την αρχική απάντηση όταν ο αντίστοιχος πίνακας ήταν κενός. Η αναγνώριση του C3 / 17100003 δεν επιβεβαιώνει συμβατότητα με τις μετρήσεις.


### Εγκατάσταση

Διάλεξε μία μέθοδο. Στο Marketplace διατίθεται η σταθερή έκδοση. Οι εκδόσεις ανάπτυξης προορίζονται για χειροκίνητες δοκιμές.

- **Marketplace** · Στο **Settings → Marketplace** επίλεξε **Midea Heat Pump Cloud**. Ακολούθησε τα βήματα εγκατάστασης. Το HA τοποθετεί τα αρχεία αυτόματα. Παράλειψε τη χειροκίνητη αντιγραφή. Η αρχική ρύθμιση μπορεί να γίνει αμέσως. Σε αναβάθμιση ακολούθησε τυχόν προτροπή επανεκκίνησης.
- **Χειροκίνητα** · Αντέγραψε τον φάκελο `custom_components/midea_heat_pump_cloud` του release μέσα στο `custom_components` του HA. Επιβεβαίωσε ότι υπάρχει το `custom_components/midea_heat_pump_cloud/manifest.json`. Αν χρειαστεί επανεκκίνησε το Core.

Άνοιξε **Settings → Devices & services → Add integration → Midea Heat Pump Cloud**, συνδέσου με SmartHome και επίλεξε την αντλία βάσει οικογένειας και τελευταίων τεσσάρων ψηφίων. Ρύθμισε όνομα, διάστημα και προαιρετική ανάγνωση καμπύλης. Τα [παραδείγματα καρτών](docs/cards.md) προστίθενται χωριστά και στις δύο περιπτώσεις.

### Κάθε πότε να γίνεται ανάγνωση

Κράτησε την προεπιλογή των **5 λεπτών** για καθημερινή χρήση. Για σύντομη παρακολούθηση δοκίμασε πρώτα **2 λεπτά**. Στο 1 λεπτό αυξάνονται ακόμη περισσότερο τα αιτήματα και το SmartHome μπορεί να τα περιορίσει. Σε σφάλματα επίλεξε 5–15 λεπτά. Η επιλογή παραμένει μέχρι να την αλλάξεις. Ο χρόνος απόκρισης του cloud επηρεάζει την πραγματική συχνότητα. Ένας σύντομος κύκλος μπορεί να ολοκληρωθεί ανάμεσα σε δύο μετρήσεις. Μη βασίζεσαι σε αυτές για ειδοποιήσεις ασφαλείας.

| Χρήση | Διάστημα | Περίπου κύκλοι ανά ώρα |
|---|---|---|
| Θέρμανση, κυκλοφορία και απόψυξη | 5 λεπτά | 12 |
| Τάσεις θερμοκρασίας και ενέργειας με λιγότερα αιτήματα στο cloud | 10–15 λεπτά | 4–6 |
| Περιστασιακός έλεγχος συνόλων με αραιότερο ιστορικό | 30–60 λεπτά | 1–2 |

Στο **Settings → Devices & services → Midea Heat Pump Cloud → Configure** άλλαξε το **Polling interval in minutes** (1–60). Κάθε κύκλος μπορεί να περιλαμβάνει αρκετά αιτήματα. Στο 17100003 με διάστημα κάτω από 5 λεπτά, εφόσον οι 20B0, 2F11 και 2F12 είναι όλοι κενοί και ο 0010 επιτυχής, διαβάζονται ξανά η αρχική απάντηση και ο 0010 σε κάθε κύκλο. Οι τρεις κενοί πίνακες ελέγχονται πάλι στον πρώτο κύκλο μετά τη συμπλήρωση πέντε λεπτών (`deferred_empty`). Αν αποτύχει ο 0010, ο επόμενος κύκλος είναι πλήρης. Η σύνδεση, η αναζήτηση συσκευής και η προαιρετική καμπύλη απαιτούν επιπλέον αιτήματα. Το **Last reading** δείχνει επιτυχή βασική ανάγνωση, ακόμη και αν λείπει προαιρετικός πίνακας. Για τις γραφικές κάρτες όρισε το `stale_minutes` περίπου στο διπλάσιο του διαστήματος συν δύο λεπτά (12 για 5, 32 για 15). Η native κάρτα δεν χρειάζεται αυτή τη ρύθμιση.

[Κατάλογος 44 βασικών και 4 προαιρετικών ενδείξεων](docs/entities.el.md) · [Παραδείγματα καρτών](docs/cards.md)

Για προβλήματα σύνδεσης έλεγξε πρώτα την εφαρμογή SmartHome και τυχόν λήξη συνεδρίας. Η αποτυχία προαιρετικού πίνακα δεν ακυρώνει τις υπόλοιπες μετρήσεις. Η ανάγνωση καμπύλης επαναλαμβάνεται μετά από μία ώρα ή μετά από 15 λεπτά σε αποτυχία, στον επόμενο κύκλο. Για ενέργεια χρησιμοποίησε έναν αθροιστικό μετρητή ανά πηγή ώστε να μην προστίθεται δεύτερη φορά το ίδιο φορτίο.

Η ενσωμάτωση διαβάζει μόνο την επιλεγμένη αντλία. Από **Settings → Devices & services → Add integration → Midea Heat Pump Cloud** σύνδεσε τον λογαριασμό SmartHome και επίλεξε την αντλία. Η συνιστώμενη αρχική περίοδος είναι πέντε λεπτά. Η λειτουργία απαιτεί σύνδεση στο διαδίκτυο. Μην προσθέσεις ξανά την ίδια κατανάλωση στο Energy αν καλύπτεται ήδη από εξωτερικό μετρητή.

Το πακέτο περιλαμβάνει εικονίδια, παραδείγματα καρτών και ελέγχους δημοσίευσης. Ο λογαριασμός αποθηκεύεται στην καταχώριση του HA. Προστάτευσε τα αντίγραφα ασφαλείας σου. Το ανεπίσημο API του SmartHome μπορεί να αλλάξει και ορισμένες εκδόσεις χειριστηρίων να μην επιστρέφουν όλα τα πεδία.

Οι 44 βασικές ενδείξεις περιλαμβάνουν θερμοκρασίες, ροή, συμπιεστή, κυκλοφορητή, απόψυξη, σφάλματα, ηλεκτρική κατανάλωση, θερμική παραγωγή και COP. Τα τέσσερα προαιρετικά πεδία αντιστάθμισης ανανεώνονται ανά ώρα μετά από επιτυχή ανάγνωση. Η συχνότητα του συμπιεστή και η ένδειξη θέρμανσης βοηθούν να διακρίνεις τη λειτουργία από την αναμονή. Με μηδενική ροή οι θερμοκρασίες στις συνδέσεις της αντλίας δεν περιγράφουν τη θερμοκρασία όλου του δαπέδου.

Για την [απλή κάρτα](examples/overview.yaml), βρες τα entity IDs στο **Developer Tools → States**, αντικατάστησε το πρόθεμα `midea_heat_pump` και επικόλλησε το YAML στο **Edit dashboard → Add card → Manual**. Για τις [γραφικές κάρτες](examples/panels.yaml), αντέγραψε το αρχείο JavaScript του παραδείγματος στο `www` και δήλωσέ το ως JavaScript module στη διαδρομή που αναφέρεται παραπάνω. Τα παραδείγματα εγκαθίστανται χωριστά και δεν απαιτούν πραγματικά στοιχεία άλλου χρήστη.

Ο [οδηγός Marketplace](MARKETPLACE.md) περιγράφει το αποθετήριο, την άδεια, τους ελέγχους και την υποβολή στον κατάλογο.
