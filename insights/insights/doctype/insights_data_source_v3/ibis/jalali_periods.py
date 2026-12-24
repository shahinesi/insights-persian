"""Jalali calendar boundaries for dates and query grains."""

from datetime import date, timedelta
from functools import lru_cache
from itertools import pairwise

import ibis
from jalaali import Jalaali

JALALI_GRAINS = ("jalali_month", "jalali_quarter", "jalali_year")


# Breaks used by the Borkowski calendar implemented by jalaali-js and jalaali.
_BREAKS = (-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178)


@lru_cache(maxsize=1)
def _calendar_segments():
    segments = []
    for start, end in pairwise(_BREAKS):
        year = start + 621
        gregorian_leaps = year // 4 - ((year // 100 + 1) * 3) // 4 - 150
        jalali_leaps = Jalaali.jal_cal(start)["march"] - 20 + gregorian_leaps
        segments.append((year, jalali_leaps, end - start))
    return segments


def _nowruz(year):
    # Calculate the March day using the same leap-year rules as jalaali.
    # Selecting a segment keeps the SQL independent of the number of years.
    segments = _calendar_segments()
    # floor((8*n + 32) / 33) counts the leap years within a
    # segment. Fold the segment's starting year and leap count into
    # one constant to avoid repeating a CASE for every date operation.
    offsets = [(start, 33 * count - 8 * start + 32) for start, count, _ in segments]
    offset = ibis.cases(
        *((year >= start, value) for start, value in reversed(offsets[1:])),
        else_=offsets[0][1],
    )
    correction_years = [start + length - 4 for start, _, length in segments if length % 33 == 4]
    correction = ibis.ifelse(year.isin(correction_years), 1, 0)
    jalali_leaps = ((8 * year + offset) / 33).floor().cast("int32") + correction
    gregorian_leaps = year // 4 - (((year // 100 + 1) * 3) // 4) - 150
    return ibis.date(year, 3, 20 + jalali_leaps - gregorian_leaps)


def jalali_period_start(column, grain):
    """Return the Gregorian date of the Jalali period containing each value."""
    date = column.cast("date")
    year = date.year()

    this_year = _nowruz(year)
    start = ibis.ifelse(date < this_year, _nowruz(year - 1), this_year)
    days = date.delta(start, unit="day")
    if grain == "jalali_month":
        offset = ibis.ifelse(days < 186, (days // 31) * 31, 186 + ((days - 186) // 30) * 30)
    elif grain == "jalali_quarter":
        offset = ibis.cases((days < 93, 0), (days < 186, 93), (days < 276, 186), else_=276)
    elif grain == "jalali_year":
        offset = ibis.literal(0)
    else:
        raise ValueError(f"Unsupported Jalali grain: {grain}")
    # The converter supports Jalali years -61 through 3177. Dates outside
    # that range have no corresponding period in this calendar.
    return ibis.ifelse(
        year.between(561, 3798),
        start + offset.cast("int32").as_interval("D"),
        ibis.null().cast("date"),
    ).name(column.get_name())


def shift_jalali_date(value, months):
    """Shift a civil date by Jalali months, clamping to the target month."""
    parts = Jalaali.to_jalaali(value.year, value.month, value.day)
    index = parts["jy"] * 12 + parts["jm"] - 1 + months
    year, month = divmod(index, 12)
    day = min(parts["jd"], Jalaali.jalaali_month_length(year, month + 1))
    result = Jalaali.to_gregorian(year, month + 1, day)
    return date(result["gy"], result["gm"], result["gd"])


def jalali_date_range(value, unit, offset=0):
    """Inclusive Gregorian endpoints for a Jalali month, quarter or year."""
    parts = Jalaali.to_jalaali(value.year, value.month, value.day)
    size = {"month": 1, "quarter": 3, "year": 12}[unit]
    month = ((parts["jm"] - 1) // size) * size + 1
    result = Jalaali.to_gregorian(parts["jy"], month, 1)
    start = date(result["gy"], result["gm"], result["gd"])
    start = shift_jalali_date(start, offset * size)
    return start, shift_jalali_date(start, size) - timedelta(days=1)
