# cron-speak

Natural language to cron expression converter. Stop looking up cron syntax.

## Installation

```bash
pip install cron-speak
```

Or run directly:

```bash
python cron_speak.py "every day at 3pm"
```

## Usage

### Convert natural language to cron

```bash
cron-speak "every day at 3pm"
# 0 15 * * *

cron-speak "every monday at 9am"
# 0 9 * * 1

cron-speak "every 5 minutes"
# */5 * * * *

cron-speak "first of the month"
# 0 0 1 * *

cron-speak "weekdays at 9am"
# 0 9 * * 1-5

cron-speak "every friday at noon"
# 0 12 * * 5
```

### Verbose mode (with explanation)

```bash
cron-speak -v "every friday at noon"
# 0 12 * * 5
#   (at minute 0, at hour 12, on Friday)
```

### Explain existing cron expressions

```bash
cron-speak --explain "0 15 * * 1"
# at minute 0, at hour 15, on Monday
```

## Supported Patterns

### Time Expressions
- `at 3pm`, `at 9:30am`, `at 15:00`
- `at noon`, `at midnight`

### Intervals
- `every minute`, `every hour`
- `every 5 minutes`, `every 2 hours`

### Days
- `every day`, `daily`
- `every monday`, `every friday`
- `weekdays`, `weekends`
- `every week`, `weekly`

### Monthly
- `first of the month`, `first day of month`
- `15th of the month`
- `every month`, `monthly`
- `last day of month`

### Yearly
- `every year`, `yearly`, `annually`
- `in january`, `in march`

## As a Library

```python
from cron_speak import natural_to_cron, explain_cron

cron = natural_to_cron("every monday at 9am")
print(cron)  # 0 9 * * 1

explanation = explain_cron("0 9 * * 1")
print(explanation)  # at minute 0, at hour 9, on Monday
```

## Cron Format Reference

```
┌───────────── minute (0-59)
│ ┌───────────── hour (0-23)
│ │ ┌───────────── day of month (1-31)
│ │ │ ┌───────────── month (1-12)
│ │ │ │ ┌───────────── day of week (0-6, 0=Sunday)
│ │ │ │ │
* * * * *
```

## License

MIT
