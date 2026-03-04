# YouTube Analytics Project

This repository contains a cleaned YouTube dataset and an interactive Streamlit dashboard for exploratory analytics.

## Dashboard

A Streamlit dashboard is provided in `dashboard.py`. It reads the cleaned dataset and supports filtering, comparison, and trend analysis.

### Current features

- Sidebar filters for:
  - Category
  - Channel
  - Publish date range
  - Minimum views
- KPI cards:
  - Total videos
  - Total views
  - Average likes
  - Average comments
- Data quality snapshot:
  - Filtered rows, column count, duplicate rows, date range
  - Missing-value table for key columns
- Quick insights:
  - Top category by views
  - Top channel by views
  - Median engagement rate
  - Best publish weekday by total views
- Visualizations:
  - Views by category
  - Views vs likes scatter plot (with optional log scale)
  - Daily or monthly total views trend
- Top videos table:
  - Configurable top N and sort metric
  - Formatted metrics for readability
- Export:
  - Download filtered dataset as CSV

### Prerequisites

- Python 3.8+
- Install dependencies:

```sh
python -m pip install -r requirements.txt
```

### Running the dashboard

From the workspace root run:

```sh
python -m streamlit run dashboard.py
```

This will open a browser window where you can filter by category and publish date, and explore several visualizations:

- Category and channel performance
- Engagement and popularity relationships
- Time-based view trends

## Data

The cleaned dataset is located at `cleaned_data/final_youtube_analytics_dataset.csv`.

Additional raw files are under `dataset/` and notebooks in `notebook/` show earlier data understanding steps.

## Deployment (Streamlit Community Cloud)

1. Push this repo to GitHub.
2. Sign in to Streamlit Community Cloud.
3. Create a new app and select:
   - Repository: your GitHub repo
   - Branch: your target branch
   - Main file path: `dashboard.py`
4. Deploy.
5. Ensure `requirements.txt` remains at repo root for dependency installation.
