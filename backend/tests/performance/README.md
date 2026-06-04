# P5 Performance Tests

This directory contains local performance testing assets for the Campus BBS backend.

## Prepare Data

Run from `backend/`:

```powershell
python tests/performance/seed_perf_data.py
```

The script creates reusable performance users, boards, posts, comments, interactions, notifications, point rules, and user levels.

## Locust

Read-heavy SQLite-safe run:

```powershell
$env:PERF_ENABLE_WRITES="0"
$env:PERF_INCLUDE_DETAIL="0"
locust -f tests/performance/locustfile.py --host=http://127.0.0.1:8000 --headless -u 50 -r 5 -t 5m --csv reports/performance/load_50_readonly
```

Low-concurrency write smoke run:

```powershell
$env:PERF_ENABLE_WRITES="1"
$env:PERF_INCLUDE_DETAIL="1"
locust -f tests/performance/locustfile.py --host=http://127.0.0.1:8000 --headless -u 5 -r 1 -t 1m --csv reports/performance/load_5_write_low
```

SQLite is not suitable for high-concurrency mixed writes. Use PostgreSQL or MySQL for final production-like write performance conclusions.

## JMeter

Open `campus_bbs_api_test_plan.jmx` in JMeter GUI to review or edit variables. For command-line execution:

```powershell
jmeter -n -t tests/performance/campus_bbs_api_test_plan.jmx -l reports/performance/jmeter.jtl -e -o reports/performance/jmeter-html
```

Default variables target `http://127.0.0.1:8000`, user `perf_user_0001`, and password `PerfTest12345`.
