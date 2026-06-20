def pushup(angle, stage, counter):
    feedback = ""

    if angle > 160:
        stage = "Up"
        feedback = "Push up fully"

    elif angle < 90 and stage == "Up":
        stage = "Down"
        counter += 1
        feedback = "Nice push-up!"

    return stage, counter, feedback