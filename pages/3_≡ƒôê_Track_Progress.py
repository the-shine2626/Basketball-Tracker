import streamlit as st
import pandas as pd
from datetime import date, timedelta
from db import init_db, get_players, get_player_stats, get_all_stats, import_stats_df

st.set_page_config(page_title="Track Progress", page_icon="📈", layout="wide")
init_db()

st.title("📈 Track Player Progress")

players = get_players()

if players.empty:
    st.warning("Add players on the **Roster** page first.")
    st.stop()

all_stats = get_all_stats()

c1, c2 = st.columns([1, 2])
player_name = c1.selectbox("Player", players["name"])
player_id = int(players[players["name"] == player_name]["id"].iloc[0])

if not all_stats.empty:
    min_date = all_stats["game_date"].min().date()
    max_date = all_stats["game_date"].max().date()
else:
    min_date = date.today() - timedelta(days=30)
    max_date = date.today()

date_range = c2.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

stat_options = ["points", "rebounds", "assists", "steals", "blocks", "turnovers", "minutes"]
selected_stats = st.multiselect(
    "Stats to graph", stat_options, default=["points", "rebounds", "assists"]
)

df = get_player_stats(player_id, start_date, end_date)

st.divider()

if df.empty:
    st.info(f"No game data for {player_name} in this date range.")
else:
    if selected_stats:
        chart_df = df.set_index("game_date")[selected_stats]
        st.subheader(f"{player_name}'s stats over time")
        st.line_chart(chart_df)

    st.subheader("Summary")
    summary = df[stat_options].agg(["mean", "max", "min", "sum"]).round(1)
    summary.index = ["Average", "Best game", "Worst game", "Total"]
    st.dataframe(summary, use_container_width=True)

    st.subheader("Game log")
    display_df = df[
        ["game_date", "opponent"] + stat_options
    ].rename(columns={"game_date": "Date", "opponent": "Opponent"})
    st.dataframe(display_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("💾 Backup & restore data")
st.caption(
    "Streamlit Community Cloud can reset app storage on redeploys or long idle periods. "
    "Export a CSV backup regularly and re-import it if your data ever resets."
)

bc1, bc2 = st.columns(2)

with bc1:
    st.markdown("**Export**")
    if not all_stats.empty:
        csv_data = all_stats.drop(columns=["player_name"]).to_csv(index=False)
        st.download_button(
            "⬇️ Download all stats as CSV",
            data=csv_data,
            file_name="basketball_stats_backup.csv",
            mime="text/csv",
        )
    else:
        st.write("No data to export yet.")

with bc2:
    st.markdown("**Import**")
    uploaded = st.file_uploader("Restore from a previously exported CSV", type="csv")
    if uploaded is not None:
        restore_df = pd.read_csv(uploaded)
        if st.button("Confirm import"):
            import_stats_df(restore_df)
            st.success("Data imported successfully.")
            st.rerun()
