#!/usr/bin/env python3
"""
cron-speak: Natural language to cron expression converter

Examples:
    cron-speak "every day at 3pm"           -> 0 15 * * *
    cron-speak "every monday at 9am"        -> 0 9 * * 1
    cron-speak "every 5 minutes"            -> */5 * * * *
    cron-speak "first day of every month"   -> 0 0 1 * *
"""

import re
import sys
import argparse
from typing import Optional, Tuple

# Cron field positions: minute hour day_of_month month day_of_week

DAYS_OF_WEEK = {
    'sunday': 0, 'sun': 0,
    'monday': 1, 'mon': 1,
    'tuesday': 2, 'tue': 2, 'tues': 2,
    'wednesday': 3, 'wed': 3,
    'thursday': 4, 'thu': 4, 'thur': 4, 'thurs': 4,
    'friday': 5, 'fri': 5,
    'saturday': 6, 'sat': 6,
}

MONTHS = {
    'january': 1, 'jan': 1,
    'february': 2, 'feb': 2,
    'march': 3, 'mar': 3,
    'april': 4, 'apr': 4,
    'may': 5,
    'june': 6, 'jun': 6,
    'july': 7, 'jul': 7,
    'august': 8, 'aug': 8,
    'september': 9, 'sep': 9, 'sept': 9,
    'october': 10, 'oct': 10,
    'november': 11, 'nov': 11,
    'december': 12, 'dec': 12,
}


def parse_time(text: str) -> Tuple[int, int]:
    """Parse time expressions like '3pm', '15:00', '9:30am', 'noon', 'midnight'"""
    text = text.lower().strip()

    # Handle special times
    if text in ('noon', '12pm', '12:00pm'):
        return 12, 0
    if text in ('midnight', '12am', '12:00am'):
        return 0, 0

    # Try 24-hour format (15:00, 15:30)
    match = re.match(r'^(\d{1,2}):(\d{2})$', text)
    if match:
        return int(match.group(1)), int(match.group(2))

    # Try 12-hour format with minutes (9:30am, 3:15pm)
    match = re.match(r'^(\d{1,2}):(\d{2})\s*(am|pm)$', text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        period = match.group(3)
        if period == 'pm' and hour != 12:
            hour += 12
        elif period == 'am' and hour == 12:
            hour = 0
        return hour, minute

    # Try simple hour format (3pm, 9am, 15)
    match = re.match(r'^(\d{1,2})\s*(am|pm)?$', text)
    if match:
        hour = int(match.group(1))
        period = match.group(2)
        if period == 'pm' and hour != 12:
            hour += 12
        elif period == 'am' and hour == 12:
            hour = 0
        return hour, 0

    raise ValueError(f"Cannot parse time: {text}")


def natural_to_cron(phrase: str) -> str:
    """Convert natural language to cron expression"""
    phrase = phrase.lower().strip()

    # Default cron parts
    minute = '*'
    hour = '*'
    day_of_month = '*'
    month = '*'
    day_of_week = '*'

    # Pattern: "every N minutes/hours"
    match = re.search(r'every\s+(\d+)\s*minutes?', phrase)
    if match:
        n = int(match.group(1))
        return f"*/{n} * * * *"

    match = re.search(r'every\s+(\d+)\s*hours?', phrase)
    if match:
        n = int(match.group(1))
        return f"0 */{n} * * *"

    # Pattern: "every minute" / "every hour"
    if re.search(r'every\s+minute', phrase):
        return "* * * * *"

    if re.search(r'every\s+hour', phrase):
        return "0 * * * *"

    # Extract time if present
    time_match = re.search(r'at\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?|noon|midnight)', phrase)
    if time_match:
        h, m = parse_time(time_match.group(1))
        hour = str(h)
        minute = str(m)

    # Pattern: specific day of week
    for day_name, day_num in DAYS_OF_WEEK.items():
        if re.search(rf'\b{day_name}s?\b', phrase):
            day_of_week = str(day_num)
            if minute == '*':
                minute = '0'
            if hour == '*':
                hour = '0'
            break

    # Pattern: "every day" / "daily"
    if re.search(r'every\s+day|daily', phrase) and day_of_week == '*':
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    # Pattern: "weekdays" / "weekends"
    if re.search(r'weekdays?', phrase):
        day_of_week = '1-5'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '9'  # Default to 9am for weekdays

    if re.search(r'weekends?', phrase):
        day_of_week = '0,6'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '10'  # Default to 10am for weekends

    # Pattern: "first/last day of month"
    if re.search(r'first\s+day\s+of\s+(the\s+)?month|first\s+of\s+(the\s+)?month', phrase):
        day_of_month = '1'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    if re.search(r'last\s+day\s+of\s+(the\s+)?month', phrase):
        # Cron doesn't support "last day" directly, use a common workaround
        day_of_month = '28-31'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    # Pattern: specific day of month (15th, 1st, etc.)
    match = re.search(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:day\s+)?of\s+(?:the\s+)?month', phrase)
    if match:
        day_of_month = match.group(1)
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    # Pattern: specific month
    for month_name, month_num in MONTHS.items():
        if re.search(rf'\b{month_name}\b', phrase):
            month = str(month_num)
            break

    # Pattern: "every month"
    if re.search(r'every\s+month|monthly', phrase):
        if day_of_month == '*':
            day_of_month = '1'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    # Pattern: "every week" / "weekly"
    if re.search(r'every\s+week|weekly', phrase) and day_of_week == '*':
        day_of_week = '1'  # Monday
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    # Pattern: "every year" / "yearly" / "annually"
    if re.search(r'every\s+year|yearly|annually', phrase):
        month = '1'
        day_of_month = '1'
        if minute == '*':
            minute = '0'
        if hour == '*':
            hour = '0'

    return f"{minute} {hour} {day_of_month} {month} {day_of_week}"


def explain_cron(cron: str) -> str:
    """Explain a cron expression in human-readable terms"""
    parts = cron.split()
    if len(parts) != 5:
        return "Invalid cron expression (expected 5 fields)"

    minute, hour, day_of_month, month, day_of_week = parts

    explanations = []

    # Minute
    if minute == '*':
        explanations.append("every minute")
    elif minute.startswith('*/'):
        explanations.append(f"every {minute[2:]} minutes")
    else:
        explanations.append(f"at minute {minute}")

    # Hour
    if hour == '*':
        explanations.append("of every hour")
    elif hour.startswith('*/'):
        explanations.append(f"every {hour[2:]} hours")
    else:
        explanations.append(f"at hour {hour}")

    # Day of month
    if day_of_month != '*':
        explanations.append(f"on day {day_of_month}")

    # Month
    if month != '*':
        month_names = {str(v): k.capitalize() for k, v in MONTHS.items() if len(k) > 3}
        month_name = month_names.get(month, f"month {month}")
        explanations.append(f"in {month_name}")

    # Day of week
    if day_of_week != '*':
        day_names = {str(v): k.capitalize() for k, v in DAYS_OF_WEEK.items() if len(k) > 3}
        if day_of_week == '1-5':
            explanations.append("on weekdays")
        elif day_of_week == '0,6':
            explanations.append("on weekends")
        else:
            day_name = day_names.get(day_of_week, f"day {day_of_week}")
            explanations.append(f"on {day_name}")

    return ", ".join(explanations)


def main():
    parser = argparse.ArgumentParser(
        description='Convert natural language to cron expressions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  cron-speak "every day at 3pm"           -> 0 15 * * *
  cron-speak "every monday at 9am"        -> 0 9 * * 1
  cron-speak "every 5 minutes"            -> */5 * * * *
  cron-speak "first of the month"         -> 0 0 1 * *
  cron-speak "weekdays at 9am"            -> 0 9 * * 1-5
  cron-speak --explain "0 15 * * 1"       -> at minute 0, at hour 15, on Monday
'''
    )
    parser.add_argument('phrase', nargs='?', help='Natural language schedule description')
    parser.add_argument('--explain', '-e', metavar='CRON', help='Explain a cron expression')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show explanation with result')
    parser.add_argument('--version', action='version', version='cron-speak 0.1.0')

    args = parser.parse_args()

    if args.explain:
        print(explain_cron(args.explain))
        return

    if not args.phrase:
        parser.print_help()
        return

    try:
        cron = natural_to_cron(args.phrase)
        print(cron)
        if args.verbose:
            print(f"  ({explain_cron(cron)})")
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
