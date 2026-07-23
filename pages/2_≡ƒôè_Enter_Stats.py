import streamlit as st
from datetime import date
from db import init_db, get_players, add_game_stat, get_all_stats, delete_game_stat

st.set_page_config(page_title="Enter Stats", page_icon="📊", layout="wide")
init_db()

st.title("📊 Enter Game Stats")

players = get_players()

if players.empty:
    st.warning("Add players on the **Roster** page first.")
    st.stop()

with st.form("stat_entry_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    player_name = c1.selectbox("Player", players["name"])
    game_date = c2.date_input("Game date", value=date.today())
    opponent = c3.text_input("Opponent")

    c4, c5, c6, c7, c8, c9 = st.columns(6)
    points = c4.number_input("Points", min_value=0, step=1)
    rebounds = c5.number_input("Rebounds", min_value=0, step=1)
    assists = c6.number_input("Assists", min_value=0, step=1)
    steals = c7.number_input("Steals", min_value=0, step=1)
    blocks = c8.number_input("Blocks", min_value=0, step=1)
    turnovers = c9.number_input("Turnovers", min_value=0, step=1)

    minutes = st.slider("Minutes played", 0, 48, 20)

    submitted = st.form_submit_button("Log stats")
    if submitted:
        player_id = int(players[players["name"] == player_name]["id"].iloc[0])
        add_game_stat(
            player_id,
            game_date,
            opponent,
            points,
            rebounds,
            assists,
            steals,
            blocks,
            turnovers,
            minutes,
        )
        st.success(f"Logged stats for {player_name} vs {opponent or 'N/A'}.")
        st.rerun()

st.divider()
st.subheader("Recent entries")

stats = get_all_stats()
if stats.empty:
    st.info("No stats logged yet.")
else:
    recent = stats.head(20)
    for _, row in recent.iterrows():
        c = st.columns([2, 1.5, 1.5, 0.7, 0.7, 0.7, 0.7, 0.7, 0.8, 0.8])
        c[0].write(f"**{row['player_name']}**")
        c[1].write(row["game_date"].strftime("%Y-%m-%d"))
        c[2].write(row["opponent"] or "—")
        c[3].write(f"P:{row['points']}")
        c[4].write(f"R:{row['rebounds']}")
        c[5].write(f"A:{row['assists']}")
        c[6].write(f"S:{row['steals']}")
        c[7].write(f"B:{row['blocks']}")
        c[8].write(f"TO:{row['turnovers']}")
        if c[9].button("🗑️", key=f"del_stat_{row['id']}"):
            delete_game_stat(row["id"])
            st.rerun()
