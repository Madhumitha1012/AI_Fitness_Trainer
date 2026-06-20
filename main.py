import streamlit as st
import cv2
import mediapipe as mp
import pandas as pd
import matplotlib.pyplot as plt
import time
from datetime import datetime
import matplotlib.dates as mdates
import os

from utils.angle_calculator import calculate_angle
from exercises.bicep_curl import bicep_curl
from exercises.squat import squat
from exercises.pushup import pushup
from exercises.shoulder_press import shoulder_press

from auth import create_user, login_user

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="AI Fitness Trainer", layout="wide")

# =========================
# MEDIAPIPE SETUP
# =========================
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose()

# =========================
# SESSION STATE
# =========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# =========================
# LOGIN / SIGNUP
# =========================
if not st.session_state.logged_in:

    st.title("🔐 AI Fitness Trainer Login")

    option = st.radio("Select Option", ["Login", "Signup"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if option == "Signup":
        if st.button("Create Account"):
            success, msg = create_user(username, password)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    if option == "Login":
        if st.button("Login"):
            if login_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success(f"Welcome {username}")
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()

# =========================
# LOGOUT
# =========================
col_top1, col_top2 = st.columns([8,1])
with col_top1:
    st.title("🏋️ AI Fitness Trainer")
with col_top2:
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

st.write(f"👤 Logged in as: {st.session_state.username}")

# =========================
# SESSION VARIABLES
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
# UI
# =========================
col1, col2, col3 = st.columns([1, 2, 1])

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

    view_history = st.button("📊 View My Routine")

frame_window = col2.image([])

counter = 0
stage = None

def generate_feedback(reps, exercise):
    if reps < 5:
        return f"Good {exercise} 👍"
    elif reps < 15:
        return f"Great {exercise} 💪"
    else:
        return f"Fantastic {exercise}! 🔥"

# =========================
# WORKOUT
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

            # 🔹 DRAW SKELETON
            mp_drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0,255,0), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(0,0,255), thickness=2, circle_radius=2)
            )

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

            # 🔹 DISPLAY REPS + STAGE
            stage_color = (0, 255, 0) if stage == "up" else (0, 0, 255)

            cv2.rectangle(frame, (10, 60), (260, 150), (0, 0, 0), -1)

            cv2.putText(frame, f"Reps: {counter}", (20, 95),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        (255, 255, 255), 2)

            cv2.putText(frame, f"Stage: {stage}", (20, 135),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        stage_color, 2)

            if counter > prev:
                st.session_state.feedback_list.append(feedback)

                st.session_state.data.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "exercise": st.session_state.exercise,
                    "reps": counter,
                    "calories": counter * 0.5,
                    "feedback": feedback
                })

        cv2.putText(frame, "LIVE STREAM", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 0, 255), 3)

        frame_window.image(frame, channels="BGR")

    cap.release()

# =========================
# RESULTS
# =========================
if not st.session_state.running and len(st.session_state.data) > 0:

    df = pd.DataFrame(st.session_state.data)

    filename = f"{st.session_state.username}_workout.csv"
    df.to_csv(filename, index=False)

    reps = int(df["reps"].max())
    calories = float(df["calories"].max())

    total_seconds = int(time.time() - st.session_state.start_time)
    workout_time = time.strftime("%H:%M:%S", time.gmtime(total_seconds))

    feedback_summary = (
        max(set(st.session_state.feedback_list),
            key=st.session_state.feedback_list.count)
        if st.session_state.feedback_list else "N/A"
    )

    col3.markdown("## Workout Status")
    col3.markdown(f"Total Reps: {reps}")
    col3.markdown(f"Calories: {calories:.2f}")
    col3.markdown(f"Workout Time: {workout_time}")
    col3.markdown(f"Feedback: {feedback_summary}")

# =========================
# VIEW HISTORY
# =========================
if view_history:

    filename = f"{st.session_state.username}_workout.csv"

    if not os.path.exists(filename):
        st.warning("No workout history found")
    else:
        df = pd.read_csv(filename)

        st.subheader("📊 Your Workout History")
        st.dataframe(df)

        df["time"] = pd.to_datetime(df["time"], format="%H:%M:%S")

        fig, ax = plt.subplots()
        ax.plot(df["time"], df["reps"], marker='o')

        ax.set_xlabel("Time")
        ax.set_ylabel("Reps")
        ax.set_title("Your Progress")

        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        plt.xticks(rotation=45)

        st.pyplot(fig)