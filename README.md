# YouTube Growth Intelligence Dashboard

Automated pipeline that pulls public YouTube channel and video data,
computes growth and performance analytics, and delivers a monthly
summary via Google Sheets/dashboard + email.

Architecture: fetch -> analyze -> output -> schedule
(Same pattern as the Weekly Sales MIS Automation project.)

## Structure
- notebooks/   - exploration & build-out, phase by phase
- scripts/     - production script used by the scheduled job
- data/        - raw pulls and processed DataFrames
- outputs/     - generated reports and charts
- .github/workflows/ - GitHub Actions cron config

## Status
Project in progress - build log to be filled in as phases complete.
