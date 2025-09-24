import os
from datetime import datetime, timezone
from uuid import uuid4
from urllib.parse import urlencode

import jwt
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, session, url_for

load_dotenv()

app = Flask(__name__)
app.secret_key = uuid4().bytes

CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")
AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"

USERS = {
    "test@example.com": "password123",
    "username@example.com": "pass"
}


@app.route("/local_login", methods=["POST"])
def local_login():
    """
    Authenticate a user using a hardcoded email/password pair.

    Parameters
    ----------
    None (form data accessed via Flask request)

    Returns
    -------
    Response
        Redirects to the dashboard if authentication is successful,
        otherwise returns HTTP 401 with an error message.
    """
    email = request.form.get("email")
    password = request.form.get("password")

    if email in USERS and USERS[email] == password:
        session["username"] = email
        session["attributes"] = {"email": email, "login_type": "local"}
        return redirect(url_for("dashboard"))

    return "Invalid credentials. Try again.", 401


@app.route("/")
def index():
    """
    Display login page or redirect to dashboard.

    If a user is already logged in, they are redirected to the dashboard.
    Otherwise, the login page is shown with both:
    - Local login form
    - "Sign in with Google" button that redirects to the OAuth2 authorization endpoint.

    Returns
    -------
    Response
        Rendered login page (login_page.html) or redirect to dashboard.
    """
    if "username" in session:
        return redirect(url_for("dashboard"))

    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "openid email profile https://www.googleapis.com/auth/calendar.readonly",
        "access_type": "offline",
        "prompt": "consent",
    }

    login_uri = f"{AUTHORIZATION_ENDPOINT}?{urlencode(params)}"
    return render_template("login_page.html", login_uri=login_uri)


@app.route("/google/callback")
def google_callback():
    """
    Handle Google's OAuth2 redirect.

    1. Receive the authorization code from Google.
    2. Exchange it for tokens (ID token + Access token).
    3. Decode ID token to extract user profile information.
    4. Store user info and tokens in the session.

    Returns
    -------
    Response
        Redirects the authenticated user to the dashboard.
    """
    code = request.args.get("code")
    if not code:
        return "No code provided", 400

    token_resp = requests.post(
        TOKEN_ENDPOINT,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
    )

    token_data = token_resp.json()
    if "id_token" not in token_data:
        return f"Error fetching tokens: {token_data}", 400
    id_token = token_data["id_token"]
    access_token = token_data["access_token"]
    claims = jwt.decode(id_token, options={"verify_signature": False})
    session["username"] = claims.get("name", claims.get("email"))
    session["attributes"] = claims
    session["access_token"] = access_token

    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    """
    Display the user dashboard.

    If the user is logged in with Google, fetch up to 5 upcoming
    events from their primary Google Calendar using the access token.

    Returns
    -------
    Response
        Rendered dashboard page (dashboard_page.html) with:
        - User profile info (name, email, picture)
        - A list of upcoming calendar events (if available).
    """
    if "username" not in session:
        return redirect(url_for("index"))
    events = []
    access_token = session.get("access_token")
    if access_token:
        headers = {"Authorization": f"Bearer {access_token}"}
        now = datetime.now(timezone.utc).isoformat()
        resp = requests.get(
            "https://www.googleapis.com/calendar/v3/calendars/primary/events",
            headers=headers,
            params={
                "maxResults": 5,
                "orderBy": "startTime",
                "singleEvents": True,
                "timeMin": now,
            },
        )
        data = resp.json()
        if "items" in data:
            for event in data["items"]:
                start = event["start"].get("dateTime", event["start"].get("date"))
                end = event["end"].get("dateTime", event["end"].get("date"))

                def fmt(dt_str):
                    try:
                        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
                        return dt.strftime("%d %b %Y, %H:%M")
                    except Exception:
                        return dt_str

                events.append({
                    "summary": event.get("summary", "No title"),
                    "start_fmt": fmt(start),
                    "end_fmt": fmt(end),
                })

    return render_template(
        "dashboard_page.html",
        username=session["username"],
        attributes=session["attributes"],
        events=events
    )


@app.route("/logout", methods=["POST"])
def logout():
    """
    Log the user out.

    Clears the Flask session and redirects to the login page.

    Returns
    -------
    Response
        Redirect to the login page.
    """
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
