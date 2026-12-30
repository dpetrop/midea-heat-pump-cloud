"""Profile data can qualify observations but never creates a curve recommendation."""
from statistics import median


def compare(options, thermal, learner):
    """Distinguish transmission, design and observed energy balances."""
    out = {}
    surfaces = ("wall", "roof", "floor", "window")
    parts = {k: options[k+"_area"] * options[k+"_u"] for k in surfaces
             if options.get(k+"_area", 0) > 0 and options.get(k+"_u", 0) > 0}
    if parts:
        out["transmission_w_k"] = round(sum(parts.values()), 1)
        out["surfaces"] = sorted(parts)
    delta = options.get("design_delta", 0)
    if delta and options.get("loss"):
        out["design_w_k"] = round(options["loss"] * 1000 / delta, 1)
    if len(parts) == 4 and all(options.get(k) for k in ("area", "height", "ach")):
        out["model_w_k"] = round(sum(parts.values()) + 0.33 * options["area"]
                                 * options["height"] * options["ach"], 1)
    observed = thermal.get("apparent_w_k")
    if observed and out.get("design_w_k"):
        out["difference_pct"] = round(100 * (observed / out["design_w_k"] - 1))
    # A variable load and a nominal minimum alone cannot diagnose oversizing.
    days = []
    for day, record in learner.days.items():
        energy = record.get("energy")
        cycles = record.get("cycle_min")
        if day >= learner.day or not energy or not cycles:
            continue
        hours, _, _, _, heat, first, last = energy
        if hours >= 22 and abs(first-last) <= 0.5 and heat > 0 and cycles[1] >= 3:
            days.append((heat/hours, cycles[0]/cycles[1]))
    minimum = options.get("minimum", 0)
    if minimum and len(days) >= 3 and not (options.get("rated") and minimum > options["rated"]):
        out["observed_load_kw"] = round(median(x[0] for x in days), 2)
        out["check_modulation"] = sum(load < minimum and duration < 30
                                      for load, duration in days) >= 0.8 * len(days)
    if thermal.get("response_min"):
        out["review_settling"] = thermal["response_min"] > options.get("settling", 60)
    return out


def qualify(options, result, attributes, thermal):
    """Confidence is an evidence grade, never a calibrated probability."""
    for band, attr in attributes.items():
        state = result[band]
        days = attr["days"]
        attr["learning_pct"] = min(100, days*20, int(attr["hours"]*10))
        if state == "collecting":
            attr["learning_pct"] = min(99, attr["learning_pct"])
        attr["recommendation_confidence"] = "pending"
        if state not in ("review_lower", "review_higher", "keep"):
            continue
        reference = attr.get("median_reference_error_c")
        agreement = reference is not None and abs(reference-attr["median_room_error_c"]) <= 0.3
        if options.get("drafts") == "yes" and not agreement:
            result[band] = "check_rooms"
            attr.pop("review_point", None)
            continue
        if state == "review_higher" and options.get("emitter") == "underfloor" and (
                thermal.get("overshoot_c", 0) >= options.get("tolerance", 0.5)):
            result[band] = "settling"
            attr.pop("review_point", None)
            continue
        strong = days >= 10 and attr["hours"] >= 20 and agreement
        attr["recommendation_confidence"] = "strong" if strong else "moderate"
