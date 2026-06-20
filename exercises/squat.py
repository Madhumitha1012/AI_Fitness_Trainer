def squat(angle, stage, counter):
    feedback = ""

    if angle > 160:
        stage = "Up"
        feedback = "Stand straight"

    elif angle < 90 and stage == "Up":
        stage = "Down"
        counter += 1
        feedback = "Good squat!"

    return stage, counter, feedback