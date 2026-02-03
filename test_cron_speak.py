#!/usr/bin/env python3
"""Tests for cron-speak"""

import pytest
from cron_speak import natural_to_cron, explain_cron, parse_time


class TestParseTime:
    def test_12_hour_am(self):
        assert parse_time("9am") == (9, 0)
        assert parse_time("9:30am") == (9, 30)
        assert parse_time("12am") == (0, 0)

    def test_12_hour_pm(self):
        assert parse_time("3pm") == (15, 0)
        assert parse_time("3:30pm") == (15, 30)
        assert parse_time("12pm") == (12, 0)

    def test_24_hour(self):
        assert parse_time("15:00") == (15, 0)
        assert parse_time("9:30") == (9, 30)
        assert parse_time("0:00") == (0, 0)

    def test_special_times(self):
        assert parse_time("noon") == (12, 0)
        assert parse_time("midnight") == (0, 0)


class TestNaturalToCron:
    def test_every_day_at_time(self):
        assert natural_to_cron("every day at 3pm") == "0 15 * * *"
        assert natural_to_cron("daily at 9am") == "0 9 * * *"
        assert natural_to_cron("every day at noon") == "0 12 * * *"

    def test_intervals(self):
        assert natural_to_cron("every minute") == "* * * * *"
        assert natural_to_cron("every hour") == "0 * * * *"
        assert natural_to_cron("every 5 minutes") == "*/5 * * * *"
        assert natural_to_cron("every 2 hours") == "0 */2 * * *"

    def test_day_of_week(self):
        assert natural_to_cron("every monday at 9am") == "0 9 * * 1"
        assert natural_to_cron("every friday at noon") == "0 12 * * 5"
        assert natural_to_cron("every sunday at 10am") == "0 10 * * 0"

    def test_weekdays_weekends(self):
        assert natural_to_cron("weekdays at 9am") == "0 9 * * 1-5"
        assert natural_to_cron("weekends at 10am") == "0 10 * * 0,6"

    def test_monthly(self):
        assert natural_to_cron("first of the month") == "0 0 1 * *"
        assert natural_to_cron("first day of month at 8am") == "0 8 1 * *"
        assert natural_to_cron("every month") == "0 0 1 * *"
        assert natural_to_cron("monthly") == "0 0 1 * *"

    def test_specific_day_of_month(self):
        assert natural_to_cron("15th of the month") == "0 0 15 * *"
        assert natural_to_cron("1st of the month at 9am") == "0 9 1 * *"

    def test_weekly(self):
        assert natural_to_cron("every week") == "0 0 * * 1"
        assert natural_to_cron("weekly") == "0 0 * * 1"

    def test_yearly(self):
        assert natural_to_cron("every year") == "0 0 1 1 *"
        assert natural_to_cron("yearly") == "0 0 1 1 *"
        assert natural_to_cron("annually") == "0 0 1 1 *"


class TestExplainCron:
    def test_simple_expressions(self):
        assert "every minute" in explain_cron("* * * * *")
        assert "hour 15" in explain_cron("0 15 * * *")
        assert "Monday" in explain_cron("0 9 * * 1")

    def test_intervals(self):
        assert "every 5 minutes" in explain_cron("*/5 * * * *")
        assert "every 2 hours" in explain_cron("0 */2 * * *")

    def test_weekdays_weekends(self):
        assert "weekdays" in explain_cron("0 9 * * 1-5")
        assert "weekends" in explain_cron("0 10 * * 0,6")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
