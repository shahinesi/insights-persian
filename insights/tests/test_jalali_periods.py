import unittest
from datetime import date
from unittest.mock import patch

import ibis

from insights.insights.doctype.insights_data_source_v3.ibis.jalali_periods import (
    jalali_date_range,
    jalali_period_start,
    shift_jalali_date,
)


class TestJalaliPeriods(unittest.TestCase):
    # @feature query.jalali-grain
    def test_months_group_on_the_first_and_include_the_last_day(self):
        table = ibis.memtable(
            {"day": [date(2026, 8, 23), date(2026, 9, 22), date(2026, 9, 23)], "amount": [2, 3, 7]}
        )
        period = jalali_period_start(table.day, "jalali_month").name("period")
        rows = table.group_by(period).aggregate(total=table.amount.sum()).order_by("period").execute()
        self.assertEqual(
            [(str(row.period.date()), row.total) for row in rows.itertuples()],
            [("2026-08-23", 5), ("2026-09-23", 7)],
        )

    # @feature query.jalali-grain
    def test_quarters_and_years_respect_nowruz_and_leap_days(self):
        table = ibis.memtable({"day": [date(2025, 3, 20), date(2025, 3, 21), date(2026, 3, 20), date(2026, 3, 21)]})
        rows = table.select(
            jalali_period_start(table.day, "jalali_quarter").name("quarter"),
            jalali_period_start(table.day, "jalali_year").name("year"),
        ).execute()
        self.assertEqual(
            [(str(row.quarter.date()), str(row.year.date())) for row in rows.itertuples()],
            [
                ("2024-12-21", "2024-03-20"),
                ("2025-03-21", "2025-03-21"),
                ("2025-12-22", "2025-03-21"),
                ("2026-03-21", "2026-03-21"),
            ],
        )

    # @feature query.jalali-grain
    def test_period_bounds_and_shifts_respect_jalali_month_lengths(self):
        self.assertEqual(jalali_date_range(date(2026, 9, 22), "month"), (date(2026, 8, 23), date(2026, 9, 22)))
        self.assertEqual(jalali_date_range(date(2026, 9, 23), "quarter"), (date(2026, 9, 23), date(2026, 12, 21)))
        self.assertEqual(shift_jalali_date(date(2026, 9, 22), 1), date(2026, 10, 22))

    # @feature query.jalali-grain
    def test_persian_queries_group_and_filter_by_the_same_month(self):
        from insights.insights.doctype.insights_data_source_v3.ibis.functions import _apply_granularity
        from insights.insights.query_builders.sql_functions import get_window

        table = ibis.memtable({"day": [date(2026, 8, 23), date(2026, 9, 22), date(2026, 9, 23)]})
        with (
            patch("insights.insights.doctype.insights_data_source_v3.ibis.functions.is_persian_calendar", return_value=True),
            patch("insights.insights.query_builders.sql_functions.is_persian_calendar", return_value=True),
        ):
            period = _apply_granularity(table.day, "month").name("period")
            rows = table.group_by(period).aggregate(n=table.count()).order_by("period").execute()
            self.assertEqual([(str(r.period.date()), r.n) for r in rows.itertuples()], [("2026-08-23", 2), ("2026-09-23", 1)])
            self.assertEqual(get_window("current month", date(2026, 9, 22)), (date(2026, 8, 23), date(2026, 9, 22)))
            self.assertEqual(get_window("last 1 quarter", date(2026, 9, 23)), (date(2026, 6, 22), date(2026, 9, 22)))

    # @feature query.jalali-grain
    def test_date_functions_use_the_same_jalali_boundaries(self):
        from insights.insights.doctype.insights_data_source_v3.ibis.functions import (
            month_start,
            quarter_start,
            year_start,
        )

        table = ibis.memtable({"day": [date(2026, 9, 22)]})
        with patch("insights.insights.doctype.insights_data_source_v3.ibis.functions.is_persian_calendar", return_value=True):
            row = table.select(
                month_start(table.day).name("month"),
                quarter_start(table.day).name("quarter"),
                year_start(table.day).name("year"),
            ).execute().iloc[0]
        self.assertEqual(
            tuple(str(row[key].date()) for key in ("month", "quarter", "year")),
            ("2026-08-23", "2026-06-22", "2026-03-21"),
        )
