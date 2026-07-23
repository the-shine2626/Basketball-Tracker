import streamlit as st
from db import init_db, add_player, get_players, delete_player, update_player

st.set_page_config(page_title="Roster", page_icon="📋", layout="wide")
init_db()

st.title("📋 Team Roster")

with st.expander("➕ Add a new player", expanded=True):
    with st.form("add_player_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        name = c1.text_input("Player name")
        jersey = c2.number_input("Jersey number", min_value=0, max_value=99, step=1)
        position = c3.selectbox(
            "Position", ["", "Guard", "Forward", "Center", "Guard/Forward", "Forward/Center"]
        )
        submitted = st.form_submit_button("Add player")
        if submitted:
            if name.strip():
                add_player(name.strip(), int(jersey), position or None)
                st.success(f"Added {name} to the roster.")
                st.rerun()
            else:
                st.error("Please enter a player name.")

st.divider()
st.subheader("Current roster")

players = get_players()

if players.empty:
    st.info("No players added yet.")
else:
    for _, row in players.iterrows():
        c1, c2, c3, c4 = st.columns([3, 1, 2, 1])
        c1.write(f"**{row['name']}**")
        c2.write(f"#{row['jersey_number']}" if row["jersey_number"] is not None else "—")
        c3.write(row["position"] or "—")
        if c4.button("🗑️ Remove", key=f"del_{row['id']}"):
            delete_player(row["id"])
            st.rerun()

    with st.expander("✏️ Edit a player"):
        edit_name = st.selectbox(
            "Select player to edit", players["name"], key="edit_select"
        )
        edit_row = players[players["name"] == edit_name].iloc[0]
        with st.form("edit_player_form"):
            c1, c2, c3 = st.columns(3)
            new_name = c1.text_input("Name", value=edit_row["name"])
            new_jersey = c2.number_input(
                "Jersey number",
                min_value=0,
                max_value=99,
                step=1,
                value=int(edit_row["jersey_number"] or 0),
            )
            new_position = c3.selectbox(
                "Position",
                ["", "Guard", "Forward", "Center", "Guard/Forward", "Forward/Center"],
                index=(
                    ["", "Guard", "Forward", "Center", "Guard/Forward", "Forward/Center"].index(
                        edit_row["position"]
                    )
                    if edit_row["position"]
                    in ["", "Guard", "Forward", "Center", "Guard/Forward", "Forward/Center"]
                    else 0
                ),
            )
            if st.form_submit_button("Save changes"):
                update_player(edit_row["id"], new_name.strip(), int(new_jersey), new_position or None)
                st.success("Player updated.")
                st.rerun()
