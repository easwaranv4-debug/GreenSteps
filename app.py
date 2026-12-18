import streamlit as st
import sqlite3
from datetime import date

st.set_page_config(page_title="GreenSteps", page_icon="🌱", layout="centered")

conn = sqlite3.connect("greensteps.db", check_same_thread=False)
c = conn.cursor()
c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        points INTEGER DEFAULT 0,
        last_challenge_date TEXT
    )
""")
conn.commit()

def get_or_create_user(username):
    c.execute("SELECT points, last_challenge_date FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO users (username, points, last_challenge_date) VALUES (?, 0, '')", (username,))
        conn.commit()
        return 0, ""
    return row

def add_points(username, pts, challenge_date=None):
    if challenge_date:
        c.execute("UPDATE users SET points = points + ?, last_challenge_date = ? WHERE username = ?", (pts, challenge_date, username))
    else:
        c.execute("UPDATE users SET points = points + ? WHERE username = ?", (pts, username))
    conn.commit()

st.title("🌱 GreenSteps")
st.write("Build eco-friendly habits, test your knowledge, and climb the leaderboard!")

username = st.text_input("Enter your name or nickname to start:", placeholder="e.g., Alex")

if username:
    username = username.strip()
    points, last_date = get_or_create_user(username)
    st.success(f"Welcome, **{username}**! Your current score: **{points} Green Points** 🌟")

    tab1, tab2, tab3 = st.tabs(["🌍 Daily Challenge", "🧠 Eco Quiz", "🏆 Leaderboard"])

    with tab1:
        st.subheader("Today's Eco Action")
        challenges = [
            "Carry a reusable water bottle instead of buying plastic.",
            "Turn off all lights and unplug unused chargers before leaving a room.",
            "Take a 5-minute shorter shower today to save water.",
            "Walk, cycle, or use public transport instead of a private car.",
            "Segregate wet and dry waste at home today.",
            "Eat a completely plant-based meal today.",
            "Use a cloth bag for all your shopping today."
        ]
        today_str = str(date.today())
        daily_task = challenges[date.today().toordinal() % len(challenges)]
        
        st.info(f"**Challenge for {today_str}:** {daily_task}")

        if last_date == today_str:
            st.write("✅ You have already completed today's challenge! Come back tomorrow for a new one.")
        else:
            if st.button("I Completed This Challenge! (+20 pts)"):
                add_points(username, 20, today_str)
                st.balloons()
                st.rerun()

    with tab2:
        st.subheader("Quick Eco Quiz (+10 pts per correct answer)")
        q1 = st.radio(
            "1. Which gas is the primary driver of recent human-caused global warming?",
            ["Oxygen", "Carbon Dioxide (CO2)", "Nitrogen", "Argon"]
        )
        q2 = st.radio(
            "2. Roughly how long does a standard plastic bottle take to decompose?",
            ["10 years", "50 years", "450 years", "1,000 years"]
        )
        q3 = st.radio(
            "3. What do the '3 Rs' of sustainability stand for?",
            ["Read, Write, Recite", "Reduce, Reuse, Recycle", "Run, Rest, Recover", "Repair, Replace, Remove"]
        )

        if st.button("Submit Quiz"):
            score = 0
            if q1 == "Carbon Dioxide (CO2)":
                score += 10
            if q2 == "450 years":
                score += 10
            if q3 == "Reduce, Reuse, Recycle":
                score += 10
            
            if score > 0:
                add_points(username, score)
                st.success(f"Awesome job! You earned **{score} Green Points**!")
                st.rerun()
            else:
                st.warning("No points this time—try reviewing your answers and submitting again!")

    with tab3:
        st.subheader("Top Eco Champions")
        c.execute("SELECT username, points FROM users ORDER BY points DESC LIMIT 10")
        leaders = c.fetchall()
        for rank, (user, pts) in enumerate(leaders, start=1):
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
            st.write(f"**{medal} {user}** — {pts} pts")
else:
    st.info("👆 Enter your name above to unlock your daily challenge and quiz.")
              
