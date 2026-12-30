# Dashboard cards · Κάρτες

Document version: 2<br>
Last modified: 2026-12-31

## Native overview

[Overview YAML](../examples/overview.yaml) uses built-in tiles and a 24-hour history graph. In **Developer Tools → States**, find the compressor entity, replace the example prefix throughout and check renamed IDs. Use **Edit dashboard → Add card → Manual**. History needs Recorder data.

Η [βασική κάρτα](../examples/overview.yaml) χρησιμοποιεί μόνο Tile και History graph του HA. Στο **Developer Tools → States** βρες το πρόθεμα του συμπιεστή και άλλαξε όλα τα αντίστοιχα IDs. Επικόλλησε στο **Edit dashboard → Add card → Manual**. Το διάγραμμα 24 ωρών βασίζεται στο Recorder.

## Graphical panels · Γραφικές κάρτες

Copy [the module](../examples/heat-pump-panel.js) into `config/www/heat-pump-panel.js`. In **Settings → Dashboards → Resources → Add resource** register `/local/heat-pump-panel.js?v=1` as **JavaScript module**. Enable **Advanced mode** in your profile if needed. Refresh the browser. Paste [all panels](../examples/panels.yaml) or a single card below in **Manual**. No third-party frontend libraries are required. The module and YAML are installed separately from the integration.

Αντέγραψε το [αρχείο](../examples/heat-pump-panel.js) στο `config/www/heat-pump-panel.js`. Στο **Settings → Dashboards → Resources → Add resource** πρόσθεσε `/local/heat-pump-panel.js?v=1` ως **JavaScript module**. Αν χρειαστεί ενεργοποίησε **Advanced mode** στο προφίλ. Ανανέωσε τη σελίδα και πρόσθεσε το [πλήρες YAML](../examples/panels.yaml) ή μία κάρτα στο **Manual**. Τα παραδείγματα εγκαθίστανται χωριστά και οι ετικέτες είναι στα Αγγλικά.

| panel | Displays | Ενδείξεις |
|---|---|---|
| water | Supply, return, ΔT, operating status | Προσαγωγή, επιστροφή, διαφορά, κατάσταση |
| plant | Compressor and hydraulic readings | Συμπιεστής και υδραυλικό κύκλωμα |
| curve | Outdoor and water pairs | Καμπύλη δύο σημείων, απαιτεί ανάγνωση 2080 |
| modes | Modes and diagnostics | Λειτουργίες και διαγνωστικά |
| energy | Heating input, output and COP by period | Ενέργεια θέρμανσης και απόδοση ανά περίοδο |

```yaml
type: custom:heat-pump-panel
panel: water
prefix: midea_heat_pump
stale_minutes: 12
entities:
  leaving_water: sensor.example_supply
  returning_water: sensor.example_return
  internal_pump: binary_sensor.example_pump
```

Set `prefix` without domain or trailing underscore. Each `entities` entry overrides one suffix from the [reference](entities.md) on that card only. Remove unused overrides. Set `stale_minutes` above the poll interval. Optional energy `meters` map periods to external kWh counters for the same dates. Leave them out if unavailable.

Στο `prefix` δώσε το πρόθεμα χωρίς domain ή τελική κάτω παύλα. Στο `entities` κάθε κατάληξη του [καταλόγου](entities.el.md) αντιστοιχεί στο δικό σου πλήρες ID για τη συγκεκριμένη κάρτα. Αφαίρεσε όσες αντιστοιχίσεις δεν χρειάζονται. Το `stale_minutes` πρέπει να ξεπερνά το διάστημα ανάγνωσης. Το προαιρετικό `meters` στο energy δέχεται μετρητές kWh για την ίδια περίοδο. Παράλειψέ το αν δεν υπάρχουν.

## Heat Pump Advisor

[English walkthrough](profile.md) · [Οδηγός στα Ελληνικά](profile.el.md)

1. Enable **Heat Pump Advisor** and **Read heating curve points** in **Settings → Devices & services → Midea Heat Pump Cloud → Configure**.
2. Copy [heat-pump-advisor.js](../examples/heat-pump-advisor.js) to `/config/www/`. In **Settings → Dashboards → Resources → Add resource** register `/local/heat-pump-advisor.js` as a **JavaScript module**. Update the file when upgrading.
3. Paste [advisor.yaml](../examples/advisor.yaml) in **Edit dashboard → Add card → Manual**. Change the prefix to match your device. Use **Developer Tools → States** to look up IDs. Override the four entities in the example if renamed. Use one pump per card. The card follows Home Assistant's language unless you set `language: en` or `language: el`.

Η προαιρετική κάρτα εγκαθίσταται χωριστά. Ενεργοποίησε τις δύο επιλογές του βήματος 1 και αντέγραψε το αρχείο JavaScript του βήματος 2 στο `/config/www/`. Δήλωσε τον πόρο ως **JavaScript module** και επικόλλησε το YAML του βήματος 3 στο **Edit dashboard → Add card → Manual**. Προσάρμοσε το πρόθεμα ή τα τέσσερα IDs για την ίδια αντλία. Η κάρτα ακολουθεί τη γλώσσα του Home Assistant. Με `language: el` επιλέγεις Ελληνικά. Ανανέωσε το αρχείο JavaScript σε κάθε αναβάθμιση.
