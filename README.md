# 📊 YouTube Growth Intelligence Dashboard

An automated analytics pipeline that tracks channel growth and video performance for public YouTube channels using the YouTube Data API v3 — built as an end-to-end portfolio project demonstrating the full data lifecycle: **fetch → analyze → output → schedule**.

## Overview

Data analytics YouTube creators publish regularly but rarely have a systematic way to track whether their channel is growing, which videos are over/underperforming relative to their own baseline, and what content patterns (video length, upload day) actually correlate with performance.

This project builds that system for any public YouTube channel — no OAuth or channel-owner access required — and delivers insights through an interactive dashboard plus an automated monthly email summary.

**Channels analyzed:** Luke Barousse, Ken Jee, Alex The Analyst, StatQuest — chosen for contrast in content style (tutorial-heavy, career-advice, concept-explainer) to surface genuine, defensible patterns rather than trivial "everything grows" noise.

## Features

- 🔄 Automated data extraction via YouTube Data API v3 (channel + video-level stats)
- 📈 Performance analysis: growth trends, per-channel over/underperformance ratios, video-length and upload-day pattern detection
- 🖥️ Interactive Streamlit dashboard with channel filtering, KPI cards, and Plotly visualizations
- 📧 Monthly automated email report via Gmail SMTP
- ⏰ Fully scheduled via GitHub Actions — zero manual intervention after setup

## Tech Stack

| Category | Tools |
|---|---|
| Language | Python (Pandas, NumPy) |
| Data Source | YouTube Data API v3 |
| Dashboard | Streamlit, Plotly |
| Automation | GitHub Actions, Gmail SMTP |
| Environment | python-dotenv, venv |

## Architecture
Fetch (YouTube API) → Analyze (Pandas) → Output (Streamlit Dashboard) → Schedule (GitHub Actions + Email)

youtube-growth-intelligence/
├── notebooks/ # Exploratory build, phase by phase
├── scripts/
│ ├── run_pipeline.py # Production pipeline (fetch → analyze → save → email)
│ └── streamlit_app.py # Dashboard
├── data/
│ ├── raw/ # Untouched API pulls
│ └── processed/ # Cleaned, analysis-ready data
├── .github/workflows/
│ └── monthly_run.yml # Monthly cron automation
└── requirements.txt

## Key Engineering Decisions

- **Public API data only** — no OAuth/channel-owner login required, making the tool usable on any public channel instantly and enabling a scalable service model
- **Per-channel performance baselines** — each video's performance is compared against its own channel's average, not a global average, avoiding skew from channel-size differences
- **Notebook-to-script refactor** — exploratory logic (Jupyter) is separated from production code (`.py`), since scheduled environments run scripts, not notebooks
- **Batched API requests** (50 IDs per call) to conserve daily quota
- **Secrets management** — API keys and email credentials are never committed; handled via `.env` locally and GitHub Secrets in the cloud

## Dashboard Preview

Interactive filtering by channel, KPI summary cards, growth trend over time, and performance-by-video-length breakdown — built with a clean, corporate-style layout for at-a-glance insight.

## Automation

The pipeline runs automatically on the 1st of every month via GitHub Actions:
1. Fetches fresh channel and video data
2. Recomputes all performance metrics
3. Updates the dashboard's data source
4. Emails an HTML summary report

Can also be triggered manually via GitHub Actions' `workflow_dispatch`.

## Running Locally

```bash
git clone https://github.com/jyothivalluru92/youtube-growth-intelligence.git
cd youtube-growth-intelligence
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create a `.env` file in the project root:
YOUTUBE_API_KEY=your_key_here
GMAIL_ADDRESS=your_email@gmail.com
GMAIL_APP_PASSWORD=your_app_password

Run the pipeline:
```bash
python scripts/run_pipeline.py
```

Launch the dashboard:
```bash
streamlit run scripts/streamlit_app.py
```

## Author

**Jyothi Valluru**
Data Analyst | Python, SQL, Power BI, API Integration & Automation