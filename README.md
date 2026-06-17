# DeeploveNotes Dashboard

A self-contained social media analytics dashboard for tracking content performance across **X (Twitter)**, **TikTok**, and **Reddit**.

Built as a single HTML file — no server needed. Just open in a browser.

## Live Demo

> Deploy via GitHub Pages and access at: `https://<username>.github.io/DeeploveNotes-Dashboard/`

## Features

- **Multi-platform tracking** — Log posts from X, TikTok, and Reddit in one place
- **Per-post metrics** — Record likes, comments, shares, views, and bookmarks for each piece of content
- **Data visualization** — Interactive charts powered by Chart.js:
  - Top posts by likes / comments / views
  - Engagement rate comparison
  - Publishing trend over time
  - Cross-platform performance comparison
- **Platform filtering** — View data for all platforms or drill into one
- **Data persistence** — All data saved in browser localStorage
- **Import / Export** — Backup and restore data as JSON, or export CSV for spreadsheet analysis
- **Zero dependencies** — Single HTML file, works offline after first load (Chart.js loaded via CDN)
- **Dark mode** — Easy on the eyes, designed for daily use

## Usage

### Option 1: Open locally

Just double-click `index.html` to open in your browser. Start logging data immediately.

### Option 2: GitHub Pages

1. Fork or clone this repo
2. Go to **Settings → Pages → Source** → select `main` branch
3. Your dashboard is live at `https://<username>.github.io/DeeploveNotes-Dashboard/`

### Logging data

1. Go to the **录入数据** (Input) tab
2. Select date, platform, paste the post URL
3. Fill in metrics (likes, comments, shares, views)
4. Click save — data appears in charts instantly

### Sharing data with others

- **Export JSON** → send the file → recipient imports it on their instance
- **Export CSV** → open in Excel / Google Sheets for further analysis

## Project Structure

```
├── index.html          # The dashboard (single-file app)
├── README.md
├── LICENSE
└── scripts/            # Optional: Python scraper utilities
    ├── scraper.py      # Data scraper (requires API keys)
    ├── generate_dashboard.py  # Dashboard HTML generator
    └── run.py          # One-click scrape + generate
```

## Screenshots

| Overview | Data Input | Visualization |
|----------|-----------|---------------|
| Platform summary cards | Per-post logging with date | Chart.js interactive charts |

## Tech Stack

- Vanilla HTML / CSS / JavaScript
- [Chart.js](https://www.chartjs.org/) 4.x (via CDN)
- localStorage for data persistence
- No build step, no framework, no server

## License

MIT
