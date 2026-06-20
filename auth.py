import pandas as pd
import hashlib
import os

USER_DB = "users.csv"


# =========================
# HASH PASSWORD
# =========================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# =========================
# LOAD DATABASE
# =========================
def load_users():
    if os.path.exists(USER_DB):
        return pd.read_csv(USER_DB)
    else:
        return pd.DataFrame(columns=["username", "password"])


# =========================
# SAVE DATABASE
# =========================
def save_users(df):
    df.to_csv(USER_DB, index=False)


# =========================
# CREATE USER (MULTI USER SAFE)
# =========================
def create_user(username, password):

    if not username or not password:
        return False, "Username & password required"

    if len(password) < 4:
        return False, "Password must be at least 4 characters"

    df = load_users()

    # Prevent duplicate users
    if username in df["username"].values:
        return False, "Username already exists"

    hashed = hash_password(password)

    new_user = pd.DataFrame(
        [[username, hashed]],
        columns=["username", "password"]
    )

    df = pd.concat([df, new_user], ignore_index=True)
    save_users(df)

    return True, "Account created successfully"


# =========================
# LOGIN USER
# =========================
def login_user(username, password):

    df = load_users()
    hashed = hash_password(password)

    user = df[
        (df["username"] == username) &
        (df["password"] == hashed)
    ]

    return not user.empty


# =========================
# GET ALL USERS
# =========================
def get_all_users():
    df = load_users()
    return df["username"].tolist()


# =========================
# USER EXISTS CHECK
# =========================
def user_exists(username):
    df = load_users()
    return username in df["username"].values