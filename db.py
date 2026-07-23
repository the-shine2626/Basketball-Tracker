"""
Database helper functions for the Basketball Team Tracker.
Uses SQLite for storage (file: basketball_stats.db).
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).parent / "basketball_stats.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            jersey_number INTEGER,
            position TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS game_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            game_date TEXT NOT NULL,
            opponent TEXT,
            points INTEGER DEFAULT 0,
            rebounds INTEGER DEFAULT 0,
            assists INTEGER DEFAULT 0,
            steals INTEGER DEFAULT 0,
            blocks INTEGER DEFAULT 0,
            turnovers INTEGER DEFAULT 0,
            minutes INTEGER DEFAULT 0,
            FOREIGN KEY (player_id) REFERENCES players (id) ON DELETE CASCADE
        )
        """
    )
    conn.commit()
    conn.close()


# ---------- Player functions ----------

def add_player(name, jersey_number=None, position=None):
    conn = get_connection()
    conn.execute(
        "INSERT INTO players (name, jersey_number, position) VALUES (?, ?, ?)",
        (name, jersey_number, position),
    )
    conn.commit()
    conn.close()


def get_players():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT id, name, jersey_number, position FROM players ORDER BY name", conn
    )
    conn.close()
    return df


def delete_player(player_id):
    conn = get_connection()
    conn.execute("DELETE FROM players WHERE id = ?", (player_id,))
    conn.commit()
    conn.close()


def update_player(player_id, name, jersey_number, position):
    conn = get_connection()
    conn.execute(
        "UPDATE players SET name = ?, jersey_number = ?, position = ? WHERE id = ?",
        (name, jersey_number, position, player_id),
    )
    conn.commit()
    conn.close()


# ---------- Game stat functions ----------

def add_game_stat(
    player_id,
    game_date,
    opponent,
    points=0,
    rebounds=0,
    assists=0,
    steals=0,
    blocks=0,
    turnovers=0,
    minutes=0,
):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO game_stats
            (player_id, game_date, opponent, points, rebounds, assists, steals, blocks, turnovers, minutes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            player_id,
            str(game_date),
            opponent,
            points,
            rebounds,
            assists,
            steals,
            blocks,
            turnovers,
            minutes,
        ),
    )
    conn.commit()
    conn.close()


def delete_game_stat(stat_id):
    conn = get_connection()
    conn.execute("DELETE FROM game_stats WHERE id = ?", (stat_id,))
    conn.commit()
    conn.close()


def get_all_stats():
    """Return every game stat row joined with player name."""
    conn = get_connection()
    df = pd.read_sql_query(
        """
        SELECT gs.id, p.name AS player_name, p.id AS player_id, gs.game_date, gs.opponent,
               gs.points, gs.rebounds, gs.assists, gs.steals, gs.blocks, gs.turnovers, gs.minutes
        FROM game_stats gs
        JOIN players p ON p.id = gs.player_id
        ORDER BY gs.game_date DESC
        """,
        conn,
    )
    conn.close()
    if not df.empty:
        df["game_date"] = pd.to_datetime(df["game_date"])
    return df


def get_player_stats(player_id, start_date=None, end_date=None):
    df = get_all_stats()
    if df.empty:
        return df
    df = df[df["player_id"] == player_id]
    if start_date:
        df = df[df["game_date"] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df["game_date"] <= pd.to_datetime(end_date)]
    return df.sort_values("game_date")


def import_stats_df(df):
    """Bulk import stats from a CSV (used for restoring after a redeploy)."""
    conn = get_connection()
    for _, row in df.iterrows():
        conn.execute(
            """
            INSERT INTO game_stats
                (player_id, game_date, opponent, points, rebounds, assists, steals, blocks, turnovers, minutes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(row["player_id"]),
                str(row["game_date"]),
                row.get("opponent", ""),
                int(row.get("points", 0)),
                int(row.get("rebounds", 0)),
                int(row.get("assists", 0)),
                int(row.get("steals", 0)),
                int(row.get("blocks", 0)),
                int(row.get("turnovers", 0)),
                int(row.get("minutes", 0)),
            ),
        )
    conn.commit()
    conn.close()
