def shoulder_press(angle, stage, counter):
    feedback = ""

    if angle < 90:
        stage = "Down"
        feedback = "Lower weight"

    elif angle > 160 and stage == "Down":
        stage = "Up"
        counter += 1
        feedback = "Strong press!"

    return stage, counter, feedback