"""
app_secure.py — version CORRIGEE du lab
==========================================
A utiliser pour la 2e partie du cours : montrer a l'eleve l'effet
d'une vraie protection anti-bruteforce, et relancer bruteforce.py
contre cette version pour comparer.

Necessite : pip install Flask-Limiter
"""

from flask import Flask, request, render_template, session, redirect, url_for, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import time

app = Flask(__name__)
app.secret_key = "lab-secret-key-changeme"

limiter = Limiter(get_remote_address, app=app, default_limits=[])

START_TIME = time.time()

USERS = {
    "admin": "soleil2024",
    "stagiaire": "azerty123",
}

attempts_log = []
failed_by_user = {}  # verrouillage simple par compte


def uptime_str():
    s = int(time.time() - START_TIME)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


@app.route("/", methods=["GET", "POST"])
@limiter.limit("5 per minute")  # <-- LA correction principale : limite par IP
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        attempts_log.append((username, password, time.time()))

        # Verrouillage de compte apres 5 echecs consecutifs
        if failed_by_user.get(username, 0) >= 5:
            error = "Compte temporairement verrouille suite a trop d'echecs."
            return render_template("login.html", error=error,
                                    total_attempts=len(attempts_log), uptime=uptime_str())

        if username in USERS and USERS[username] == password:
            session["user"] = username
            failed_by_user[username] = 0
            return redirect(url_for("success"))
        else:
            failed_by_user[username] = failed_by_user.get(username, 0) + 1
            error = "Identifiants incorrects."

    return render_template("login.html", error=error,
                            total_attempts=len(attempts_log), uptime=uptime_str())


@app.route("/api/stats")
def api_stats():
    return jsonify(total_attempts=len(attempts_log), uptime=uptime_str())


@app.route("/success")
def success():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("success.html", user=session["user"],
                            total_attempts=len(attempts_log))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
