import streamlit as st
import random

st.title("County Tournament Seeding & Bracket")

# -------------------------
# Setup flights
# -------------------------
flights = [f"Flight {i}" for i in range(1, 6)]
flight = st.selectbox("Select Flight", flights)

# -------------------------
# Initialize per-flight state
# -------------------------
if flight not in st.session_state:
    st.session_state[flight] = {
        "players_text": "",
        "seeded_count": 8,
        "top_seeds": {},
        "final_seeds": [],
        "rounds": {}
    }

state = st.session_state[flight]

# -------------------------
# Player entry
# -------------------------
players_text = st.text_area(
    "Enter Players / Doubles Teams (one per line)",
    value=state["players_text"],
    height=200,
    key=f"{flight}_players"
)
state["players_text"] = players_text
players = [p.strip() for p in players_text.split("\n") if p.strip()]

# -------------------------
# Seed count
# -------------------------
seeded_count = st.radio(
    "How many players are being seeded?",
    [8, 9],
    horizontal=True,
    index=0 if state["seeded_count"] == 8 else 1
)
state["seeded_count"] = seeded_count

# -------------------------
# Assign top seeds
# -------------------------
if len(players) >= seeded_count:
    st.subheader(f"Assign Top {seeded_count} Seeds")

    available = players.copy()
    for seed in range(1, seeded_count + 1):
        choice = st.selectbox(
            f"Seed {seed}",
            available,
            key=f"{flight}_seed_{seed}"
        )
        state["top_seeds"][seed] = choice
        available.remove(choice)

    if st.button("Generate Bracket"):
        remaining = available.copy()
        random.shuffle(remaining)

        final_seeds = []
        for s in range(1, seeded_count + 1):
            final_seeds.append(state["top_seeds"][s])
        final_seeds.extend(remaining)

        state["final_seeds"] = final_seeds
        state["rounds"] = {}  # reset brackets

# -------------------------
# Build Bracket
# -------------------------
def build_matches(players):
    return [(players[i], players[i+1]) for i in range(0, len(players), 2)]

# -------------------------
# Tournament Bracket
# -------------------------
if state["final_seeds"]:
    st.subheader("Tournament Bracket")

    current_players = state["final_seeds"]
    round_num = 1

    while len(current_players) > 1:
        st.markdown(f"### Round {round_num}")

        if round_num not in state["rounds"]:
            state["rounds"][round_num] = []

        matches = build_matches(current_players)
        winners = []

        for i, (p1, p2) in enumerate(matches):
            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                winner = st.selectbox(
                    f"Match {i+1}",
                    [p1, p2],
                    key=f"{flight}_r{round_num}_m{i}"
                )

            with col2:
                st.text_input(
                    f"{p1} score",
                    key=f"{flight}_r{round_num}_m{i}_s1"
                )

            with col3:
                st.text_input(
                    f"{p2} score",
                    key=f"{flight}_r{round_num}_m{i}_s2"
                )

            winners.append(winner)

        current_players = winners
        round_num += 1

    st.success(f"Champion: {current_players[0]}")

else:
    st.info(f"Enter at least {seeded_count} players to begin.")
