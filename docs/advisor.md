# Heat Pump Advisor

Document version: 9<br>
Last modified: 2026-12-31

## English

[Illustrated setup, all 57 options and result guide](profile.md) · [Ελληνικά](profile.el.md)

**Learning → Curve coverage** counts adjacent intervals ending with a running compressor over 28 calendar days. Gaps and standby are omitted. Used hours include partial days before the daily qualification checks. One reason is counted per excluded interval. Coverage begins with 0.5.1 or the latest curve or source reset. Earlier daily summaries still inform recommendations.

An open contact for 60 minutes prompts a check. It stays excluded until closure and recovery. A simultaneous fall of at least 0.6°C in both rooms supports ventilation. A fall of 1°C or more near the controller can indicate ventilation even with a stable reference. The cause remains uncertain. Reference readings must be 5–40°C, at most 15 minutes old, and free of jumps above 3°C within 10 minutes. Repeated samples cannot independently confirm a draft. These are observation heuristics.

### Basic profile and evidence

The four steps initially show home type and heated area, emitters, schedule, controller location and drafts. Unknown is accepted. Basic profile completion counts only those six answers. **Advanced options** stays closed until selected. It contains the prefilled settling time and tolerance, optional sensors and engineering inputs. The native **Configure** screen uses the same expandable section. Replace the JavaScript when upgrading. A change to solar sensor, reference, contacts or settling starts fresh history.

**Learning** shows each band's progress toward 5 days and 10 hours, capped below 100% while waiting. **Recommendation confidence** stays pending without a supported action. It is moderate for qualified decisions and strong only with 10 days, 20 hours and reference agreement within 0.3°C. Draft exposure requires that agreement. It cannot be bypassed with more profile fields. A rise after stop reaching the comfort tolerance blocks raising an underfloor curve. Solar readings at or above 300 W/m² exclude the interval and the following hour. Missing, invalid or stale values over 15 minutes from a selected irradiance sensor exclude that interval. These are screening rules, not calibrated probabilities.

Use non-overlapping areas in m² and whole-element U-values in W/(m² K), including Uw for windows. Known surfaces show a partial sum of U × area. A simplified model adds 0.33 × heated volume × effective air changes per hour only when all four surface pairs and ventilation data are present. Design W/K uses design heat loss in W divided by the design indoor/outdoor difference in K. Observed W/K uses the actual counters below. The estimates have different boundaries. Do not invent missing surfaces, assume U-values from insulation labels or use them to change temperatures. Construction and glazing choices remain context. Apparent load below the declared minimum with at least three observed cycles and mean duration under 30 minutes on 80% of at least three eligible days prompts a check of modulation and zones. This does not diagnose oversizing.

### Profile and Learning

Use **Profile → My Home → Heating installation → Comfort & sensors → Review & start learning** on the card as an administrator. The built-in Configure dialog remains a single form. Replace both the integration and its optional JavaScript when upgrading. In the card, leave unknown optional numbers blank and select Unknown for categories. Only Settling time and Room comfort tolerance are marked * and require values. Keep the prefilled 60 minutes and ±0.5°C if unsure. In Configure use 0 for unknown optional measurements. Back keeps the draft. Only the last button saves and enables Advisor. The percentage counts six basic fields. It does not measure accuracy. Area and height yield heated volume, and design loss divided by heated area gives design W/m². Other construction details and preferences are context for review. They do not set temperatures. Home information stays in the HA entry. Avoid sharing raw config entries.

**Learning** shows seven independent observations in the Assessment thermal attribute. Each needs three distinct completed dates within the rolling 28-day window. Daily averages receive equal weight via their median. A dash means insufficient observations. Collection starts on enablement, without importing Recorder. A gap or disturbance interrupts the current segment. A fresh reference is preferred when configured. Changes to reference, contacts or settling time restart history. Use a single representative room.

* Signed hourly trends during heating and standby require continuous samples and no more than 2°C difference in outdoor temperature between endpoints. Idle periods require at least 3°C indoor-outdoor difference. Solar gains and other sources can affect both rates.
* Cycle minutes cover observed heating starts through stops. Response minutes measure time to the first observed +0.2°C for cycles that reach it. This proxy includes polling delay. Residual rise is the peak above the stop reading during the following two hours of uninterrupted standby. Check residual warmth against tolerance and observed response against settling time before changing anything.
* Paired heating counters need 22 usable hours, positive totals and at most 0.5°C difference in initial/final room temperature. Apparent W/K divides thermal Wh by positive indoor-outdoor degree-hours (minimum 120). Electricity per heating degree day uses 18°C and at least one degree day. These partial energy balances are affected by storage, occupancy, solar gains and meter sampling. They cannot establish design losses or savings.

In **Settings → Devices & services → Midea Heat Pump Cloud → Configure**, enable **Heat Pump Advisor**. Choose an independent indoor temperature sensor and any window contacts (on means open). Both are optional. Use **5 minutes**. There are no additional cloud queries or commands. The feature starts disabled and uses a separate in-memory history per pump.

| Entity name after Advisor · | What to look for |
| --- | --- |
| Assessment | Current context and advice. The attributes are the current drop from the recent peak in °C (drop), contact evidence since the last poll (window) and eligibility for heating comparisons (comparable). |
| Confidence | Evidence score for the assessment. Zero means insufficient evidence. This heuristic percentage is not a probability or a savings estimate. |
| Last start | Context at the last observed transition from 0 Hz to positive Hz. Includes observed_at in UTC and confidence at that time. A start during a disturbance does not prove causation. |
| Reference temperature | Local sensor reading converted to °C internally. Unknown if missing, unsupported or last reported over 15 minutes ago. |
| Ventilation | A selected contact opened or the controller reading suggests ventilation. Check Assessment and window for the distinction. |
| Possible draft | A localized drop relative to an independently updated reference. Without a usable pair of readings the comparison may be unknown. |

**Interpretation.** Over a rolling 20 minutes, a fall from 0.6°C to below 1°C while the reference varies by at most 0.3°C between endpoints suggests a draft. Otherwise a fall of at least 1°C suggests ventilation. An open contact takes precedence and brief openings are latched until the next successful poll. Allow 20 minutes after the last qualifying observation for recovery. These starting thresholds are heuristics. Check the room and sensor placement before drawing conclusions.

Assessment priority is defrost, contact, changed target, suspected disturbance, missing inputs, unclassified operation, then stable conditions. Scores start at 95 for defrost/contact, 90 for target changes, 65 for draft and 45 for ventilation. Stable conditions start at 50 with 15 each for closed contacts and a fresh reference. Missing contact or defrost data or polling above 5 minutes caps the score at 70. Compare only active heating with stable conditions and confirmed absence of defrost. Compare similar weather separately. All consumption and compressor observations remain intact.

Allow 10–20 minutes to warm up. A gap above 1.5 polling periods plus 30 seconds (maximum 11 minutes) breaks continuity. Above 10-minute polling do not rely on start or transient detection. Short events can be missed. Restart or reload resets short-term detection. Recorder may retain prior states. Disabling the feature can leave unavailable registry entries. No automatic curve adjustment or retrospective import.

### Mobile Advisor card and home profile

Copy [heat-pump-advisor.js](../examples/heat-pump-advisor.js) to /config/www/. Under **Settings → Dashboards → Resources**, add /local/heat-pump-advisor.js as a **JavaScript module**. Paste [advisor.yaml](../examples/advisor.yaml) into **Edit dashboard → Add card → Manual**. Change the prefix or override all four entity IDs for the same pump. The card follows the HA language (English or Greek) unless language is specified.

Tap a band to see the reason. The bar shows the smaller fraction of the five-day and ten-hour requirements, capped at 100%. It does not show confidence. The line uses the reported endpoints, not a measured water trace.

**Profile** lets an administrator save integration options. Select the emitter and the heated area served by these meters (0 if unknown). The values are visible to users who can read the assessment sensor. Settling time (30–240 minutes, default 60) excludes the start of each stable period. Changing it starts new history. Comfort tolerance (0.2–1.5°C, default 0.5) re-evaluates retained days. The room disagreement threshold remains 0.5°C. Saving reloads this integration, resetting transient detection. No appliance settings change. Use **Configure** for optional sensors, or if your frontend cannot save directly.

Underfloor heating adds a check before directional advice. Wait if the median daily room trend is at least 0.1°C/h toward the target. Require five days with trend data and 80% coverage of qualifying days. Mixed systems prompt a circuit review. Radiators, fan coils and unknown systems use the standard comfort test. These are conservative heuristics.

For each band and target, paired heating-only counter differences are summed over matching intervals. The card reports electricity and thermal energy in kWh/m², plus average thermal output in W/m² for those intervals only. This is neither design heat loss nor whole-day consumption. At least 10 metered hours, 80% coverage and positive totals are required. Gaps and negative changes are excluded. Coarse or delayed counters can bias the figures. Changing the area rescales retained data, so use a consistent heated footprint. The area alone never sets a water temperature.

### Heating curve review over 28 days

Enable **Read heating curve points** as well as **Heat Pump Advisor**. The three additional sensors **Advisor · Cold weather**, **Advisor · Middle range** and **Advisor · Mild weather** split the interval between the two reported outdoor points into equal thirds. There is no extrapolation. For example, with 0°C and 18°C the bands are [0,6), [6,12) and [12,18] °C.

* Only active Zone 1 heating in Heat or Auto with valid room target and temperatures counts. After a disturbed start, stable heating can qualify again following the full settling period. Other interruptions, defrost, invalid optional inputs, reported faults, Eco, Holiday, active Zone 2 or gaps break continuity. By default, the first hour of each continuous eligible period is discarded. The integration may cache the points for up to an hour.
* Within each band and room target, each completed local day contributes one time-weighted mean after at least one usable hour. The rolling window includes today, which is not scored yet. Require five completed days, ten hours and evidence in the past seven days. The median of daily means limits the influence of a single long run.
* With the default tolerance, **Keep curve** requires room error below 0.5°C in absolute value on at least 80% of days. A consistent error of at least +0.5°C suggests reviewing a lower water temperature, a negative error of the same size suggests higher. A configured reference must agree on those days. Directional advice is limited to Curve 9 endpoints with a water span above 1°C. Review one indicated endpoint at a time and reassess after fresh evidence. For middle or preset curves compare the ends first.
* **Check rooms** flags a median daily discrepancy above 0.5°C. **Check water** flags a median above 2°C for the daily average of the larger of supply-to-target and target-to-interpolated-line differences. Check the readings before attributing discomfort to the curve. **Mixed results** means wait. **Check inputs** means verify curve points, target, sensors, operating conditions and polling.
* Inspect days, hours, last_day, room_target_c, median_room_error_c, median_reference_error_c (if selected), median_water_deviation_c and median_outdoor_c. Directional advice adds agreeing_days and review_point alongside outdoor_point_c and water_point_c. These are observational heuristics. A weather band can cover different loads, sun and occupancy. No guaranteed savings, validated optimum, automatic changes or advice outside the observed band.

The integration stores daily aggregates locally per entry, with delayed writes up to 30 minutes and a flush on normal unload. Changing the reported curve starts a new profile. Different targets are evaluated separately. Changing reference or contact selection starts fresh. Disabling pauses analysis and retains the file. Old days are pruned on active updates and removing the entry deletes the file. No Recorder backfill.

## Ελληνικά

[Οδηγός με εικόνες, 57 επιλογές και ερμηνεία αποτελεσμάτων](profile.el.md) · [English](profile.md)

Το **Learning → Curve coverage** μετρά διαστήματα μεταξύ διαδοχικών δειγμάτων που τελειώνουν με ενεργό συμπιεστή σε 28 ημερολογιακές ημέρες. Εξαιρεί κενά και αναμονή. Στις αξιοποιημένες ώρες περιλαμβάνονται και ημιτελείς ημέρες πριν από την ημερήσια αξιολόγηση. Κάθε αποκλεισμός έχει μία αιτία. Η κάλυψη αρχίζει με την 0.5.1 ή την τελευταία αλλαγή καμπύλης ή πηγών. Οι παλιότερες ημερήσιες συνόψεις παραμένουν διαθέσιμες για τις προτάσεις.

Μετά από 60 λεπτά ανοιχτής επαφής εμφανίζεται υπόδειξη ελέγχου. Η εξαίρεση συνεχίζεται μέχρι το κλείσιμο και τη σταθεροποίηση. Πτώση τουλάχιστον 0,6°C και στα δύο δωμάτια ενισχύει την ένδειξη αερισμού. Πτώση τουλάχιστον 1°C στο χειριστήριο με σταθερό δεύτερο δωμάτιο έχει αβέβαιη αιτία. Η αναφορά χώρου πρέπει να είναι 5–40°C, έως 15 λεπτών, χωρίς άλμα πάνω από 3°C σε 10 λεπτά. Το ίδιο δείγμα δεν επιβεβαιώνει ρεύμα. Τα όρια είναι εμπειρικά.

### Βασικό προφίλ και στήριξη προτάσεων

Στα τέσσερα βήματα εμφανίζονται αρχικά τύπος κατοικίας, επιφάνεια, θέρμανση, πρόγραμμα, θέση χειριστηρίου και ρεύματα αέρα. Δεκτή η επιλογή Unknown. Η πληρότητα μετρά μόνο τις έξι απαντήσεις. Το **Advanced options** ανοίγει προαιρετικά στην κάρτα και στο **Configure**. Περιέχει τις προεπιλογές χρόνου και ανοχής, αισθητήρες και τεχνικές παραμέτρους. Ανανέωσε το JavaScript κατά την αναβάθμιση. Αλλαγή ηλιακού αισθητήρα, αναφοράς, επαφών ή χρόνου σταθεροποίησης ξεκινά νέο ιστορικό.

Η πρόοδος εκμάθησης ανά τμήμα δείχνει κάλυψη πέντε ημερών και δέκα ωρών. Η στήριξη πρότασης είναι σε αναμονή όταν λείπουν στοιχεία ή υπάρχουν ενδείξεις διαταραχής. Γίνεται μέτρια για αποδεκτές συστάσεις και ισχυρή μόνο μετά από 10 ημέρες, 20 ώρες και συμφωνία αναφοράς εντός 0,3°C. Η δήλωση ρευμάτων απαιτεί αυτή τη συμφωνία. Σε ενδοδαπέδια, άνοδος μετά τη στάση ίση ή μεγαλύτερη της ανοχής αναστέλλει πρόταση αύξησης. Ακτινοβολία από 300 W/m² εξαιρεί το διάστημα και την επόμενη ώρα. Επιλεγμένος αισθητήρας χωρίς έγκυρη μέτρηση εντός 15 λεπτών εξαιρεί το αντίστοιχο διάστημα. Τα κριτήρια είναι ενδεικτικά.

Δήλωσε καθαρές επιφάνειες χωρίς διπλομέτρηση και συντελεστές U σε W/(m² K), για κουφώματα Uw. Η μερική εκτίμηση αθροίζει U × εμβαδόν. Το απλοποιημένο μοντέλο απαιτεί και τα τέσσερα ζεύγη επιφανειών και προσθέτει 0,33 × όγκος × αποτελεσματικές αλλαγές αέρα ανά ώρα. Η εκτίμηση μελέτης διαιρεί τις απώλειες σε W με τη διαφορά θερμοκρασίας σχεδιασμού σε K. Τα W/K από μετρήσεις υπολογίζονται παρακάτω. Μην συμπληρώνεις υποθετικές τιμές U. Τα υλικά, η θερμοπρόσοψη και οι υαλοπίνακες τεκμηριώνουν το προφίλ. Χαμηλό μέσο φορτίο σε σχέση με την ελάχιστη ισχύ και τουλάχιστον τρεις κύκλοι με μέση διάρκεια κάτω των 30 λεπτών στο 80% τουλάχιστον τριών κατάλληλων ημερών οδηγούν σε υπόδειξη ελέγχου ισχύος και ζωνών. Δεν αποδεικνύουν υπερδιαστασιολόγηση.

### Οδηγός προφίλ και εκμάθηση

Ως διαχειριστής άνοιξε στην κάρτα **Profile → My Home → Heating installation → Comfort & sensors → Review & start learning**. Το ενσωματωμένο **Configure** παραμένει ενιαία φόρμα. Στην αναβάθμιση ενημέρωσε και το προαιρετικό JavaScript. Στην κάρτα άφησε κενά τα άγνωστα προαιρετικά νούμερα ή επίλεξε Unknown. Μόνο τα Settling time και Room comfort tolerance έχουν αστερίσκο και απαιτούν τιμή. Αν δεν είσαι σίγουρος κράτησε τις προεπιλογές 60 λεπτά και ±0,5°C. Στο Configure βάλε 0 για άγνωστα προαιρετικά μεγέθη. Το Back διατηρεί τις τιμές. Μόνο η τελική αποθήκευση ενεργοποιεί τον Advisor. Η πληρότητα μετρά έξι βασικά πεδία και δεν αποτελεί πιθανότητα επιτυχίας. Ο όγκος προκύπτει από επιφάνεια και ύψος. Οι ειδικές απώλειες σχεδιασμού προκύπτουν από τη μελέτη και τα m². Τα υπόλοιπα κατασκευαστικά στοιχεία και οι προτιμήσεις παρέχουν πληροφορίες ανασκόπησης χωρίς να ρυθμίζουν τη συσκευή. Το προφίλ μένει στην καταχώριση του HA.

Στο **Learning** εμφανίζονται επτά ανεξάρτητες ενδείξεις από το γνώρισμα thermal του Assessment. Χρειάζονται τρεις διαφορετικές ολοκληρωμένες ημερομηνίες ανά ένδειξη μέσα σε κυλιόμενο 28ήμερο. Προβάλλεται η διάμεσος των ημερήσιων μέσων. Η παύλα σημαίνει ανεπαρκή παρατήρηση. Η συλλογή ξεκινά με την ενεργοποίηση, χωρίς εισαγωγή Recorder. Διαταραχές και κενά διακόπτουν το τρέχον δείγμα. Αν επιλεγεί αισθητήρας αναφοράς απαιτείται πρόσφατη τιμή. Αλλαγή αναφοράς, επαφών ή χρόνου σταθεροποίησης ξεκινά νέο ιστορικό.

* Οι ωριαίες τάσεις θέρμανσης και αναμονής διατηρούν το πρόσημο και απαιτούν συνεχή δείγματα με μεταβολή εξωτερικής θερμοκρασίας έως 2°C μεταξύ άκρων. Σε αναμονή απαιτείται διαφορά μέσα και έξω τουλάχιστον 3°C.
* Η διάρκεια μετριέται από την παρατηρημένη εκκίνηση έως τη στάση. Η απόκριση είναι ο χρόνος έως την πρώτη άνοδο 0,2°C μόνο για κύκλους που την επιτυγχάνουν. Περιλαμβάνει καθυστέρηση δειγματοληψίας. Η άνοδος μετά τη στάση συγκρίνει την ένδειξη στάσης με τη μέγιστη τιμή σε δύο ώρες συνεχούς αναμονής. Η κάρτα τη συγκρίνει με την ανοχή και τον χρόνο απόκρισης με τη σταθεροποίηση.
* Οι δύο μετρητές θέρμανσης απαιτούν 22 έγκυρες ώρες, θετικά σύνολα και αρχική και τελική θερμοκρασία χώρου με διαφορά έως 0,5°C. Ο δείκτης W/K διαιρεί θερμικές Wh με θετικές βαθμοώρες μέσα και έξω (τουλάχιστον 120). Η ηλεκτρική κατανάλωση ανά βαθμοημέρα απαιτεί τουλάχιστον μία βαθμοημέρα με βάση 18°C. Η θερμική αποθήκευση, η χρήση του χώρου, ο ήλιος και η δειγματοληψία επηρεάζουν την εκτίμηση. Δεν αποδεικνύονται απώλειες σχεδιασμού ή εξοικονόμηση.

Στο **Settings → Devices & services → Midea Heat Pump Cloud → Configure** ενεργοποίησε το **Heat Pump Advisor**. Επίλεξε προαιρετικά ανεξάρτητο αισθητήρα θερμοκρασίας χώρου και επαφές παραθύρων που δείχνουν on όταν ανοίγουν. Προτείνουμε **5 λεπτά**. Η λειτουργία είναι αρχικά ανενεργή. Η ανάλυση εκτελείται τοπικά για κάθε αντλία χωρίς πρόσθετες κλήσεις στο SmartHome ή εντολές.

| Ένδειξη μετά το Advisor · | Ερμηνεία |
| --- | --- |
| Εκτίμηση | Συνθήκες και υπόδειξη. Τα γνωρίσματα drop, window και comparable δείχνουν πτώση από το πρόσφατο μέγιστο σε °C, ένδειξη ανοίγματος και καταλληλότητα για σύγκριση θέρμανσης. |
| Βαθμός εμπιστοσύνης | Ενδεικτική βαθμολογία των διαθέσιμων στοιχείων. Το 0 σημαίνει ανεπαρκή στοιχεία. Δεν εκφράζει στατιστική πιθανότητα ή εξοικονόμηση. |
| Τελευταία εκκίνηση | Συνθήκες κατά τη μετάβαση από 0 Hz σε θετική συχνότητα, με ώρα παρατήρησης UTC και βαθμολογία. Η χρονική σύμπτωση δεν αποδεικνύει αιτία. |
| Θερμοκρασία αναφοράς | Μετατροπή σε °C για σύγκριση. Άγνωστη όταν λείπει έγκυρη μέτρηση ή έχουν περάσει πάνω από 15 λεπτά από την τελευταία αναφορά. |
| Αερισμός | Άνοιγμα επαφής ή πιθανός αερισμός. Η Εκτίμηση και το window ξεχωρίζουν τις περιπτώσεις. |
| Πιθανό ρεύμα αέρα | Τοπική πτώση με σχεδόν σταθερή θερμοκρασία αναφοράς. Απαιτούνται δύο ανεξάρτητες αναφορές. |

**Ερμηνεία.** Σε κυλιόμενο 20λεπτο, πτώση από 0,6°C έως κάτω από 1°C με διαφορά αναφοράς έως 0,3°C μεταξύ των δύο χρονικών σημείων υποδηλώνει πιθανό ρεύμα. Διαφορετικά, πτώση τουλάχιστον 1°C υποδηλώνει πιθανό αερισμό. Η επαφή υπερισχύει και το σύντομο άνοιγμα διατηρείται έως την επόμενη επιτυχή ανάγνωση. Η περίοδος ανάκαμψης διαρκεί 20 λεπτά από την τελευταία σχετική ένδειξη. Τα όρια είναι ενδεικτικά. Έλεγξε και τη θέση του αισθητήρα.

Προτεραιότητα έχουν η απόψυξη και η επαφή (95), έπειτα η αλλαγή στόχου (90), το πιθανό ρεύμα (65) ή ο πιθανός αερισμός (45). Ανεπαρκή δεδομένα και άγνωστη λειτουργία δίνουν 0. Οι σταθερές συνθήκες ξεκινούν από 50 με 15 επιπλέον μονάδες για κλειστές επαφές και άλλες 15 για πρόσφατη αναφορά. Χωρίς στοιχεία επαφών ή απόψυξης ή με διάστημα πάνω από 5 λεπτά το μέγιστο είναι 70. Για συγκρίσεις χρησιμοποίησε ενεργή θέρμανση με σταθερές συνθήκες, επιβεβαιωμένη απουσία απόψυξης και παρόμοιο καιρό. Όλες οι μετρήσεις κατανάλωσης και συμπιεστή παραμένουν ανέπαφες.

Χρειάζονται αρχικά 10–20 λεπτά. Κενό μεγαλύτερο από 1,5 διάστημα ανάγνωσης συν 30 δευτερόλεπτα, με ανώτατο όριο 11 λεπτά, διακόπτει τη συνέχεια. Με διάστημα πάνω από 10 λεπτά η ανίχνευση εκκινήσεων και σύντομων μεταβολών είναι αναξιόπιστη. Η επαναφόρτωση μηδενίζει τη βραχυχρόνια ανίχνευση. Το Recorder μπορεί να διατηρεί ιστορικό και μετά την απενεργοποίηση οι ενδείξεις μπορεί να παραμένουν unavailable. Δεν γίνεται αυτόματη ρύθμιση καμπύλης ή εισαγωγή παλιού ιστορικού.

### Κάρτα Advisor και προφίλ σπιτιού

Αντέγραψε το [heat-pump-advisor.js](../examples/heat-pump-advisor.js) στον φάκελο /config/www/. Στο **Settings → Dashboards → Resources** πρόσθεσε το /local/heat-pump-advisor.js ως **JavaScript module**. Στο **Edit dashboard → Add card → Manual** επικόλλησε το [advisor.yaml](../examples/advisor.yaml). Άλλαξε το prefix ή δήλωσε τις τέσσερις ενδείξεις της ίδιας αντλίας. Η κάρτα ακολουθεί τη γλώσσα του HA (Ελληνικά ή Αγγλικά) εκτός αν ορίσεις language.

Πάτησε σε κάθε τμήμα για αιτιολόγηση. Η μπάρα δείχνει τη μικρότερη από τις δύο αναλογίες συμπλήρωσης των πέντε ημερών και των δέκα ωρών, μέχρι 100%. Δεν εκφράζει βαθμό εμπιστοσύνης. Η γραμμή ενώνει τα δύο σημεία της ρύθμισης.

Από το **Profile** ο διαχειριστής αποθηκεύει επιλογές του integration. Το σύστημα θέρμανσης και η θερμαινόμενη επιφάνεια που καλύπτουν οι μετρητές (0 αν άγνωστη) είναι ορατά σε όσους έχουν πρόσβαση στον αισθητήρα αξιολόγησης. Ο χρόνος σταθεροποίησης (30–240 λεπτά, αρχικά 60) εξαιρεί την αρχή κάθε σταθερής περιόδου. Αλλαγή του ξεκινά νέο ιστορικό. Η ανοχή άνεσης (0,2–1,5°C, αρχικά 0,5) επανεκτιμά τις αποθηκευμένες ημέρες. Το όριο απόκλισης μεταξύ χώρων παραμένει 0,5°C. Η αποθήκευση επαναφορτώνει το integration και μηδενίζει τη βραχυχρόνια ανίχνευση. Η αντλία παραμένει ανέπαφη. Για προαιρετικούς αισθητήρες ή αν η αποθήκευση δεν είναι διαθέσιμη στην κάρτα χρησιμοποίησε το **Configure**.

Στην ενδοδαπέδια, πριν από πρόταση αλλαγής ελέγχεται η διάμεση ημερήσια τάση χώρου. Αν κινείται προς τον στόχο κατά τουλάχιστον 0,1°C/h προτείνεται αναμονή. Απαιτούνται πέντε ημέρες με τάση και κάλυψη τουλάχιστον 80% των κατάλληλων ημερών. Στο μικτό σύστημα προτείνεται έλεγχος κυκλωμάτων. Σώματα, fan coils και άγνωστο σύστημα ακολουθούν τον βασικό έλεγχο άνεσης. Τα κριτήρια είναι ενδεικτικά.

Ανά τμήμα και στόχο αθροίζονται οι διαφορές των δύο μετρητών θέρμανσης στα ίδια έγκυρα διαστήματα. Η κάρτα δίνει ηλεκτρική και θερμική ενέργεια σε kWh/m² και μέση θερμική ισχύ σε W/m² μόνο για τις συγκεκριμένες ώρες. Δεν πρόκειται για μελέτη απωλειών ή συνολική κατανάλωση ημέρας. Χρειάζονται δέκα ώρες, κάλυψη 80% και θετικά σύνολα. Εξαιρούνται κενά και αρνητικές διαφορές. Η καθυστέρηση ή η στρογγυλοποίηση μετρητών επηρεάζει την ακρίβεια. Η αλλαγή επιφάνειας επανυπολογίζει το ιστορικό με τα νέα m². Χρησιμοποίησε σταθερή θερμαινόμενη επιφάνεια. Το εμβαδόν μόνο του δεν καθορίζει την προσαγωγή.

### Αξιολόγηση αντιστάθμισης 28 ημερών

Ενεργοποίησε **Read heating curve points** και **Heat Pump Advisor**. Οι ενδείξεις **Advisor · Cold weather**, **Advisor · Middle range** και **Advisor · Mild weather** χωρίζουν σε τρία ίσα τμήματα το εύρος εξωτερικής θερμοκρασίας της καμπύλης. Για παράδειγμα, με άκρα 0 και 18°C αξιολογούνται ξεχωριστά τα διαστήματα [0,6), [6,12) και [12,18] °C. Έξω από αυτά δεν γίνεται εκτίμηση.

* Μετρά μόνο η ενεργή θέρμανση Zone 1 σε Heat ή Auto με έγκυρο στόχο χώρου. Μετά από διαταραχή η σταθερή θέρμανση μπορεί να προσμετρηθεί ξανά αφού συμπληρωθεί ο χρόνος σταθεροποίησης. Διακοπές, απόψυξη, ελλιπή στοιχεία επιλεγμένων αισθητήρων, αναφερόμενα σφάλματα, Eco, Holiday, ενεργή Zone 2 ή κενά διακόπτουν τη συνέχεια. Με τις αρχικές επιλογές εξαιρείται η πρώτη ώρα κάθε συνεχόμενης κατάλληλης περιόδου. Τα σημεία καμπύλης μπορεί να ανανεωθούν με καθυστέρηση μίας ώρας.
* Για κάθε τμήμα και στόχο χώρου υπολογίζεται ημερήσιος μέσος με βάρος τη διάρκεια. Κάθε ολοκληρωμένη τοπική ημέρα με τουλάχιστον μία ώρα μετρά ισότιμα. Από το κυλιόμενο 28ήμερο εξαιρείται η σημερινή ημέρα μέχρι να ολοκληρωθεί. Απαιτούνται πέντε ημέρες, δέκα ώρες και στοιχεία εντός επταημέρου.
* Με την αρχική ανοχή, αν στο 80% των ημερών η απόλυτη απόκλιση είναι κάτω από 0,5°C, προτείνεται διατήρηση. Αν στο 80% είναι τουλάχιστον +0,5°C, εξετάζεται χαμηλότερη προσαγωγή και για −0,5°C ή χαμηλότερα το αντίστροφο. Ο επιλεγμένος αισθητήρας αναφοράς πρέπει να συμφωνεί τις ίδιες ημέρες. Κατεύθυνση αλλαγής δίνεται μόνο για τα άκρα της Curve 9 με διαφορά θερμοκρασίας νερού πάνω από 1°C. Εξέτασε ένα σημείο κάθε φορά και περίμενε νέα στοιχεία. Στο μεσαίο τμήμα ή σε προκαθορισμένη καμπύλη σύγκρινε πρώτα τα άκρα.
* **Check rooms** σημαίνει διάμεση ημερήσια διαφορά χώρων πάνω από 0,5°C. **Check water** σημαίνει διάμεση ημερήσια απόκλιση πάνω από 2°C. Σε κάθε δείγμα λαμβάνεται η μεγαλύτερη απόλυτη διαφορά μεταξύ προσαγωγής και στόχου ή μεταξύ στόχου και ευθείας αντιστάθμισης. Έλεγξε πρώτα τις ενδείξεις. **Mixed results** σημαίνει αναμονή. Για **Check inputs** έλεγξε σημεία, στόχο, αισθητήρες, κατάσταση λειτουργίας και διάστημα ανάγνωσης.
* Στα attributes εμφανίζονται ημέρες, ώρες, τελευταία ημέρα, στόχος χώρου και διάμεσοι των ημερήσιων μέσων για εξωτερική θερμοκρασία και αποκλίσεις χώρου, αναφοράς και νερού. Η πρόταση δείχνει ημέρες συμφωνίας (agreeing_days), σημείο (review_point), εξωτερική θερμοκρασία και σημερινή τιμή νερού του σημείου. Η ηλιοφάνεια, η χρήση του σπιτιού και τα φορτία επηρεάζουν το αποτέλεσμα. Τα όρια είναι ενδεικτικά και δεν τεκμηριώνουν εξοικονόμηση ή βέλτιστη ρύθμιση.

Τοπική αποθήκευση ημερήσιων συνόλων ανά αντλία με καθυστέρηση έως 30 λεπτά και εγγραφή στην κανονική αποφόρτωση. Αλλαγή καμπύλης ή επιλεγμένων αισθητήρων αρχίζει νέα περίοδο. Οι στόχοι χώρου αξιολογούνται χωριστά. Η απενεργοποίηση διατηρεί το αρχείο. Η εκκαθάριση παλιών ημερών γίνεται στις ενεργές ανανεώσεις. Η αφαίρεση της καταχώρισης διαγράφει το αρχείο. Δεν εισάγονται παλιές μετρήσεις από το Recorder.
