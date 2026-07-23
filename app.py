import streamlit as st
import pandas as pd
from db import init_db, get_players, get_all_stats

st.set_page_config(page_title="Team Basketball Tracker", page_icon="🏀", layout="wide")

init_db()

st.title("🏀 Team Basketball Tracker")
st.caption("Track your roster, log game stats, and watch player progression over time.")

players = get_players()
stats = get_all_stats()

col1, col2, col3 = st.columns(3)
col1.metric("Players on roster", len(players))
col2.metric("Games logged", stats["game_date"].nunique() if not stats.empty else 0)
col3.metric("Total stat entries", len(stats))

st.divider()

if players.empty:
    st.info("No players yet. Go to **📋 Roster** in the sidebar to add your team.")
else:
    st.subheader("Season totals by player")
    if stats.empty:
        st.info("No games logged yet. Go to **📊 Enter Stats** to add game data.")
    else:
        totals = (
            stats.groupby("player_name")[
                ["points", "rebounds", "assists", "steals", "blocks", "turnovers"]
            ]
            .sum()
            .sort_values("points", ascending=False)
        )
        st.dataframe(totals, use_container_width=True)

st.divider()
st.markdown(
    """
**How to use this app**
1. **📋 Roster** — add or remove players.
2. **📊 Enter Stats** — log stats after each game.
3. **📈 Track Progress** — graph a player's stats over any date range.

⚠️ **Backup reminder:** Streamlit Community Cloud can reset app storage on redeploys or after
long periods of inactivity. Use the **Export / Import** section on the Track Progress page
to download a CSV backup regularly, especially at the end of the season.
"""
)
