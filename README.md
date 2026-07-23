# 🏀 Team Basketball Tracker

A simple Streamlit app for coaches to manage a roster, log game stats, and
track player progression over time.

## Features
- **Roster** — add, edit, and remove players (name, jersey number, position).
- **Enter Stats** — log points, rebounds, assists, steals, blocks, turnovers,
  and minutes for each game.
- **Track Progress** — pick a player and date range, graph selected stats
  over time, and see season summaries (average / best / worst / total).
- **CSV backup/restore** — export all stats to CSV and re-import them if
  needed (important — see note below).

## Running locally

1. Install Python 3.9+.
2. In this folder, install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```
4. It will open in your browser at `http://localhost:8501`.

## Deploying to Streamlit Community Cloud

1. Create a free account at [streamlit.io](https://streamlit.io) if you
   don't have one, and connect your GitHub account.
2. Create a new GitHub repository and push this entire folder to it
   (`app.py`, `db.py`, `pages/`, `requirements.txt`).
3. In Streamlit Community Cloud, click **New app**, pick your repo/branch,
   and set the main file path to `app.py`.
4. Click **Deploy**. Your app will be live at a public URL like
   `https://your-app-name.streamlit.app`.

### ⚠️ Important note about data persistence
Streamlit Community Cloud apps run in containers that can be **rebooted or
redeployed**, which resets the local filesystem — including the SQLite
database file (`basketball_stats.db`). Your data is safe as long as the app
keeps running, but to be safe:

- Use the **Export** button on the Track Progress page regularly (e.g. after
  every game or at least weekly) to download a CSV backup.
- If your app ever resets, use the **Import** feature on the same page to
  restore your last backup.

If you'd rather have guaranteed persistence with no manual backups, the next
step up is connecting the app to a hosted database (e.g. a free tier on
Supabase, Turso, or a Google Sheet) instead of local SQLite — happy to help
set that up if this becomes a hassle.

## File structure
```
basketball-tracker/
├── app.py                       # Home page / dashboard
├── db.py                        # SQLite database helper functions
├── requirements.txt
├── README.md
└── pages/
    ├── 1_📋_Roster.py           # Add/edit/remove players
    ├── 2_📊_Enter_Stats.py      # Log game stats
    └── 3_📈_Track_Progress.py   # Graphs, summaries, CSV backup
```
