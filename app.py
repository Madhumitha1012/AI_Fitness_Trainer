import streamlit as st
import cv2
import mediapipe as mp
import pandas as pd
import matplotlib.pyplot as plt
import time
from datetime import datetime
import matplotlib.dates as mdates

from utils.angle_calculator import calculate_angle
from exercises.bicep_curl import bicep_curl
from exercises.squat import squat
from exercises.pushup import pushup
from exercises.shoulder_press import shoulder_press

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="AI Fitness Trainer", layout="wide")

# =========================
# WHITE THEME FIX (INCLUDING TOOLBAR)
# =========================
st.markdown("""
<style>

/* Full app */
html, body, .stApp {
    background-color: white !important;
    color: black !important;
}

/* Force text black */
* {
    color: black !important;
}

/* FIX SELECTBOX */
div[data-baseweb="select"] > div {
    background-color: white !important;
    color: black !important;
    border: 1px solid black !important;
}

/* Dropdown menu */
ul {
    background-color: white !important;
}

/* STREAMLIT TOOLBAR (FIX BLACK FULLSCREEN ICON AREA) */
div[data-testid="stToolbar"] {
    background-color: white !important;
}

/* Buttons */
button[kind="primary"] {
    background-color: #22c55e !important;
    color: white !important;
    font-weight: bold;
}

button[kind="secondary"] {
    background-color: #ef4444 !important;
    color: white !important;
    font-weight: bold;
}

/* Metric cards */
.metric-card {
    background-color: white;
    border: 1px solid black;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)

# =========================
# SESSION STATE
# =========================
if "running" not in st.session_state:
    st.session_state.running = False

if "data" not in st.session_state:
    st.session_state.data = []

if "feedback_list" not in st.session_state:
    st.session_state.feedback_list = []

if "exercise" not in st.session_state:
    st.session_state.exercise = "bicep"

if "start_time" not in st.session_state:
    st.session_state.start_time = None

# =========================
# TITLE
# =========================
st.title("🏋️ AI Fitness Trainer")

# =========================
# LAYOUT
# =========================
col1, col2, col3 = st.columns([1, 2, 1])

# =========================
# LEFT PANEL
# =========================
with col1:
    st.subheader("Select Exercise")

    st.session_state.exercise = st.selectbox(
        "", ["bicep", "squat", "pushup", "shoulder"]
    )

    start = st.button("Start Workout", type="primary")
    stop = st.button("Stop Workout", type="secondary")

    if start:
        st.session_state.running = True
        st.session_state.data = []
        st.session_state.feedback_list = []
        st.session_state.start_time = time.time()

    if stop:
        st.session_state.running = False

    st.subheader("Tips")
    st.write("✔ Maintain posture")
    st.write("✔ Controlled movement")
    st.write("✔ Full range motion")

# =========================
# CAMERA PANEL
# =========================
frame_window = col2.image([])

# =========================
# MEDIAPIPE
# =========================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

# =========================
# VARIABLES
# =========================
counter = 0
stage = None

# =========================
# FEEDBACK FUNCTION
# =========================
def generate_feedback(reps, exercise):
    if reps < 5:
        return f"Good {exercise} 👍"
    elif reps < 15:
        return f"Great {exercise} 💪"
    else:
        return f"Fantastic {exercise}! 🔥"

# =========================
# MAIN LOOP
# =========================
if st.session_state.running:

    cap = cv2.VideoCapture(0)

    while st.session_state.running:

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)

        feedback = "Fix posture"

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            shoulder = [lm[11].x, lm[11].y]
            elbow = [lm[13].x, lm[13].y]
            wrist = [lm[15].x, lm[15].y]

            hip = [lm[23].x, lm[23].y]
            knee = [lm[25].x, lm[25].y]
            ankle = [lm[27].x, lm[27].y]

            prev = counter

            if st.session_state.exercise == "bicep":
                angle = calculate_angle(shoulder, elbow, wrist)
                stage, counter, _ = bicep_curl(angle, stage, counter)

            elif st.session_state.exercise == "squat":
                angle = calculate_angle(hip, knee, ankle)
                stage, counter, _ = squat(angle, stage, counter)

            elif st.session_state.exercise == "pushup":
                angle = calculate_angle(shoulder, elbow, wrist)
                stage, counter, _ = pushup(angle, stage, counter)

            elif st.session_state.exercise == "shoulder":
                angle = calculate_angle(elbow, shoulder, hip)
                stage, counter, _ = shoulder_press(angle, stage, counter)

            feedback = generate_feedback(counter, st.session_state.exercise)

            if counter > prev:
                st.session_state.feedback_list.append(feedback)

                st.session_state.data.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "exercise": st.session_state.exercise,
                    "reps": counter,
                    "calories": counter * 0.5,
                    "feedback": feedback
                })

        # LIVE STREAM TEXT
        cv2.putText(frame, "LIVE STREAM", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 0, 255), 3)

        frame_window.image(frame, channels="BGR")

    cap.release()

# =========================
# AFTER STOP
# =========================
if not st.session_state.running and len(st.session_state.data) > 0:

    df = pd.DataFrame(st.session_state.data)
    df.to_csv("workout.csv", index=False)

    reps = int(df["reps"].max())
    calories = float(df["calories"].max())

    end_time = time.time()
    total_seconds = int(end_time - st.session_state.start_time)

    workout_time = time.strftime("%H:%M:%S", time.gmtime(total_seconds))

    feedback_summary = (
        max(set(st.session_state.feedback_list),
            key=st.session_state.feedback_list.count)
        if st.session_state.feedback_list else "N/A"
    )

    col3.markdown("## Workout Status")

    col3.markdown(f"<div class='metric-card'>Total Reps: {reps}</div>", unsafe_allow_html=True)
    col3.markdown(f"<div class='metric-card'>Calories: {calories:.2f}</div>", unsafe_allow_html=True)
    col3.markdown(f"<div class='metric-card'>Workout Time: {workout_time}</div>", unsafe_allow_html=True)
    col3.markdown(f"<div class='metric-card'>Feedback: {feedback_summary}</div>", unsafe_allow_html=True)

    # GRAPH
    df["time"] = pd.to_datetime(df["time"], format="%H:%M:%S")

    fig, ax = plt.subplots()
    ax.plot(df["time"], df["reps"], marker='o')

    ax.set_xlabel("Time")
    ax.set_ylabel("Reps")
    ax.set_title("Workout Progress")

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    plt.xticks(rotation=45)

    col3.pyplot(fig)

    st.success("Workout complete! Data saved as workout.csv")

else:
    col3.markdown("## Workout Status")
    col3.markdown("<div class='metric-card'>Total Reps: --</div>", unsafe_allow_html=True)
    col3.markdown("<div class='metric-card'>Calories: --</div>", unsafe_allow_html=True)
    col3.markdown("<div class='metric-card'>Workout Time: --</div>", unsafe_allow_html=True)