def bicep_curl(angle, stage, counter):
    feedback = ""

    if angle > 160:
        stage = "Down"
        feedback = "Lower arm fully"

    elif angle < 40 and stage == "Down":
        stage = "Up"
        counter += 1
        feedback = "Good curl!"

    return stage, counter, feedback