# SPDX-License-Identifier: GPL-3.0-or-later
"""Dose boundaries of one route, from the API or from the base file.

The dataset stores five boundaries: ``thresholdMin``, ``lightMin``, ``commonMin``,
``strongMin`` and ``heavyMin``.

From the API, each boundary is the value the API states for it: ``threshold``,
``light.min``, ``common.min``, ``strong.min`` and ``heavy``. Range maxima are not
stored, with one exception: when the API does not state a boundary, it is filled from
the maximum of the range just below it (``heavyMin`` from ``strong.max``,
``strongMin`` from ``common.max``, ``commonMin`` from ``light.max``). Without the fill
a route that has a strong range and no ``heavy`` value would never show a dose as
heavy, however large. A fill is used only when the direct value is absent, never
across more than one step, and is dropped again if it would break the order.

From the base file, ``thresholdMin`` is the base ``lightMin`` (the convention of the
Journal app, see ADR 0001), ``lightMin`` is absent and the other three are as named.

One thing, and only one, crosses from one source to the other: a unit qualifier. The
base file writes the doses of Cannabis in ``mg THC`` and of Psilocybin mushrooms in
``mg Psilocybin``, because the numbers are milligrams of the active compound, not of
the material a user weighs; the API writes plain ``mg``. Plain ``mg`` is a mass unit
the app may convert, so half a gram of flower would be compared with 10 mg and shown
as far beyond heavy. When the API block is the one chosen and the base unit is one of
``QUALIFIED_UNITS`` and starts with the API unit and a space, the dose takes the base
unit. Any other base unit of that form is reported and not used. No number ever
crosses.

A block is consistent when it has units, every API range has its minimum at or below
its maximum, every boundary is finite and not negative, and the boundaries do not
decrease in the order above (equal neighbours are allowed and reported).
"""

from fractions import Fraction

from zadrya_data.base import BaseDose
from zadrya_data.graphql import ApiDose, ApiRange
from zadrya_data.normalize import text
from zadrya_data.normalize.blocks import Candidate, Note
from zadrya_data.normalize.numbers import exact, is_usable, plain
from zadrya_data.normalize.report import Kind

BOUNDARIES = ("thresholdMin", "lightMin", "commonMin", "strongMin", "heavyMin")
MASS_UNITS = ("µg", "mg", "g")
GREEK_MU = "μ"
MICRO_SIGN = "µ"

# Base units that may replace a plain API unit, each with what its numbers measure.
# Confirmed by the owner with dataset 1.0.0 (2026-11-28); a change is reviewed. A unit enters only
# when its numbers are known to refer to something other than what a user weighs.
QUALIFIED_UNITS = {
    "mg THC": "milligrams of THC, not of cannabis material",
    "mg Psilocybin": "milligrams of psilocybin, not of dried mushrooms",
}

type Dose = dict[str, int | float | str]


def _qualified(units: str, base_units: str | None) -> tuple[str | None, list[Note]]:
    """Return the base unit when it is an accepted qualified form of the given unit.

    A base unit that is the given unit, a space and anything else, but is not in
    ``QUALIFIED_UNITS``, is reported and not used.
    """
    if base_units is None:
        return None, []
    candidate = text.line(text.strip(base_units).replace(GREEK_MU, MICRO_SIGN))
    if candidate is None or not candidate.startswith(units + " "):
        return None, []
    if candidate in QUALIFIED_UNITS:
        return candidate, [
            (
                Kind.UNIT_QUALIFIED,
                f"the API units '{units}' become the base units '{candidate}': "
                f"{QUALIFIED_UNITS[candidate]}",
            )
        ]
    return None, [
        (
            Kind.UNIT_QUALIFIER_NOT_ADOPTED,
            f"the base units '{candidate}' qualify the API units '{units}' but are not "
            "on the list of qualified units; the API units are kept",
        )
    ]


def _units(raw: str | None, qualifier_from: str | None = None) -> tuple[str | None, list[Note]]:
    """Return the cleaned units, or ``None`` when there are none or they are not valid text."""
    if raw is None:
        return None, []
    notes: list[Note] = []
    stripped = text.strip(raw)
    if GREEK_MU in stripped:
        notes.append((Kind.UNIT_REPAIRED, f"units '{stripped}' written with the Greek letter mu"))
        stripped = stripped.replace(GREEK_MU, MICRO_SIGN)
    units = text.line(stripped)
    if units is not None:
        qualified, qualifier_notes = _qualified(units, qualifier_from)
        notes.extend(qualifier_notes)
        units = qualified or units
    if units is not None and units not in MASS_UNITS:
        notes.append((Kind.UNIT_NOT_MASS, f"units '{units}' are not a mass unit"))
    return units, notes


def _decreases(values: dict[str, float]) -> str | None:
    """Return a description of the first place where the boundaries decrease, if any."""
    present = [(name, values[name]) for name in BOUNDARIES if name in values]
    for (lower, low), (upper, high) in zip(present, present[1:]):
        if low > high:
            return f"{lower} {low:g} is above {upper} {high:g}"
    return None


def _equal_neighbours(values: dict[str, float]) -> list[str]:
    present = [(name, values[name]) for name in BOUNDARIES if name in values]
    return [
        f"{lower} and {upper} are both {low:g}"
        for (lower, low), (upper, high) in zip(present, present[1:])
        if low == high
    ]


def _candidate(
    raw_units: str | None,
    direct: dict[str, float | None],
    fills: dict[str, tuple[str, float | None]],
    extra_notes: list[Note],
    qualifier_from: str | None = None,
) -> Candidate[Dose]:
    values = {name: value for name, value in direct.items() if value is not None}
    units, notes = _units(raw_units, qualifier_from)
    if not values and not any(value is not None for _, value in fills.values()):
        if units is None:
            return Candidate()
        return Candidate({"units": units}, notes=tuple(notes), weak=True)

    unusable = [name for name, value in values.items() if not is_usable(value)]
    if unusable:
        return Candidate(problem=f"{unusable[0]} is negative or not finite")
    problem = _decreases(values)
    if problem is not None:
        return Candidate(problem=problem)
    if units is None:
        return Candidate(problem="boundaries without usable units")

    for name, (source, value) in fills.items():
        if name in values or value is None:
            continue
        trial = values | {name: value}
        reason = None if is_usable(value) else "it is negative or not finite"
        reason = reason or _decreases(trial)
        if reason is not None:
            notes.append(
                (
                    Kind.DOSE_FILL_DISCARDED,
                    f"{name} is not filled from {source} {value:g}: {reason}",
                )
            )
            continue
        values = trial
        notes.append((Kind.DOSE_BOUNDARY_FILLED, f"{name} {value:g} filled from {source}"))

    equal = _equal_neighbours(values)
    if equal:
        notes.append((Kind.DOSE_EQUAL_BOUNDARIES, "; ".join(equal)))
    dose: Dose = {"units": units}
    for name in BOUNDARIES:
        if name in values:
            dose[name] = plain(Fraction(exact(values[name])))
    return Candidate(dose, notes=tuple([*notes, *extra_notes]))


def _bound(item: ApiRange | None, which: str) -> float | None:
    if item is None:
        return None
    return item.min if which == "min" else item.max


def _inverted_range(dose: ApiDose) -> str | None:
    """Return a description of the first API range whose minimum is above its maximum."""
    for name, item in (("light", dose.light), ("common", dose.common), ("strong", dose.strong)):
        if item is not None and item.min is not None and item.max is not None:
            if item.min > item.max:
                return f"{name}.min {item.min:g} is above {name}.max {item.max:g}"
    return None


def from_api(dose: ApiDose | None, base: BaseDose | None) -> Candidate[Dose]:
    """Return the dose block the API offers. The base block is read for its units and reports.

    A range whose minimum is above its maximum makes the whole block inconsistent before
    anything is mapped or filled: its numbers cannot be trusted for either purpose.
    """
    if dose is None:
        return Candidate()
    inverted = _inverted_range(dose)
    if inverted is not None:
        return Candidate(problem=inverted)
    direct = {
        "thresholdMin": dose.threshold,
        "lightMin": _bound(dose.light, "min"),
        "commonMin": _bound(dose.common, "min"),
        "strongMin": _bound(dose.strong, "min"),
        "heavyMin": dose.heavy,
    }
    fills = {
        "commonMin": ("light.max", _bound(dose.light, "max")),
        "strongMin": ("common.max", _bound(dose.common, "max")),
        "heavyMin": ("strong.max", _bound(dose.strong, "max")),
    }
    extra: list[Note] = []
    light = direct["lightMin"]
    if dose.threshold is None and light is not None and base is not None:
        if base.light_min is not None:
            extra.append(
                (
                    Kind.DOSE_LABEL_DIFFERS,
                    f"the API has no threshold and a light minimum of {light:g}, stored as "
                    f"lightMin; the base file calls {base.light_min:g} the threshold",
                )
            )
    return _candidate(dose.units, direct, fills, extra, base.units if base else None)


def from_base(dose: BaseDose | None) -> Candidate[Dose]:
    """Return the dose block the base file offers."""
    if dose is None:
        return Candidate()
    direct = {
        "thresholdMin": dose.light_min,
        "commonMin": dose.common_min,
        "strongMin": dose.strong_min,
        "heavyMin": dose.heavy_min,
    }
    return _candidate(dose.units, direct, {}, [])


UPPER_BOUNDARIES = ("commonMin", "strongMin", "heavyMin")


def require_upper_boundaries(api: Candidate[Dose], base: Candidate[Dose]) -> Candidate[Dose]:
    """Reject an API block that lacks an upper boundary the consistent base block has.

    Losing ``commonMin``, ``strongMin`` or ``heavyMin`` is the unsafe direction: larger
    doses would be shown in a lower class. A complete base block is preferred to a
    truncated API block, even when the base is older. Differences in ``thresholdMin``
    and ``lightMin`` are not checked here; they are reported as label differences.
    """
    if api.value is None or api.weak or base.value is None or base.weak:
        return api
    missing = [name for name in UPPER_BOUNDARIES if name in base.value and name not in api.value]
    if not missing:
        return api
    return Candidate(problem=f"missing upper boundaries the base has ({', '.join(missing)})")


def lost_upper_boundaries(base: Candidate[Dose], chosen: Dose | None) -> list[str]:
    """Return the upper boundaries of a consistent base block that the chosen dose lacks."""
    if base.value is None or base.weak:
        return []
    return [name for name in UPPER_BOUNDARIES if name in base.value and name not in (chosen or {})]


_LOWER_CLASS = {"strongMin": ("common", "strong"), "heavyMin": ("strong", "heavy")}


def changes(chosen: Dose, base: Dose) -> list[Note]:
    """Describe how the chosen API dose differs from the base dose of the same route.

    Each boundary that both state with different values is one finding, with its
    direction. When the units differ, every boundary both state is listed without a
    direction, because the numbers cannot be compared. A higher ``strongMin`` or
    ``heavyMin`` is the risky direction, and the finding says which doses now fall in
    the class below. Each boundary the base states and the chosen API block does not is
    a finding of its own, so no base value disappears without one.
    """
    notes: list[Note] = []
    units, base_units = str(chosen["units"]), str(base["units"])
    if units != base_units:
        notes.append((Kind.UNIT_CHANGED, f"units '{base_units}' to '{units}'"))
    for name in BOUNDARIES:
        if name in base and name not in chosen:
            notes.append(
                (
                    Kind.DOSE_BOUNDARY_NOT_IN_API,
                    f"{name} {base[name]:g} {base_units}, not in the API block",
                )
            )
            continue
        if name not in chosen or name not in base:
            continue
        old, new = base[name], chosen[name]
        assert isinstance(old, (int, float)) and isinstance(new, (int, float))
        if units != base_units:
            notes.append(
                (
                    Kind.DOSE_CHANGED,
                    f"{name} {old:g} {base_units} to {new:g} {units}, in other units: "
                    "not compared",
                )
            )
            continue
        if new == old:
            continue
        if new < old:
            detail = f"{name} {old:g} to {new:g} {units}, lower"
        elif name in _LOWER_CLASS:
            below, was = _LOWER_CLASS[name]
            detail = (
                f"{name} {old:g} to {new:g} {units}, HIGHER (risky): doses from {old:g} up "
                f"to {new:g} {units} now show as {below} instead of {was}"
            )
        else:
            detail = f"{name} {old:g} to {new:g} {units}, higher"
        notes.append((Kind.DOSE_CHANGED, detail))
    return notes
