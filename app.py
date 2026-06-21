"""
LAB PEDAGOGIQUE - Bruteforce ethique
=====================================
Application volontairement VULNERABLE, conçue pour l'apprentissage
du pentest dans un cadre 100% autorise.

A heberger UNIQUEMENT sur un serveur/reseau que vous controlez.
"""

from flask import Flask, request, render_template, session, redirect, url_for, jsonify
import time

app = Flask(__name__)
app.secret_key = "lab-secret-key-changeme"  # OK pour un lab, jamais en prod

START_TIME = time.time()

# Base de comptes volontairement faible (objectif du lab : la trouver)
USERS = {
    "admin": "soleil2024",
    "stagiaire": "azerty123",
}

attempts_log = []  # (username, password, timestamp)


def uptime_str():
    s = int(time.time() - START_TIME)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        attempts_log.append((username, password, time.time()))

        # !! Aucune limitation de tentatives, aucun delai, aucun captcha !!
        if username in USERS and USERS[username] == password:
            session["user"] = username
            return redirect(url_for("success"))
        else:
            error = "Identifiants incorrects."

    return render_template(
        "login.html",
        error=error,
        total_attempts=len(attempts_log),
        uptime=uptime_str(),
    )


@app.route("/api/stats")
def api_stats():
    return jsonify(total_attempts=len(attempts_log), uptime=uptime_str())


@app.route("/success")
def success():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template(
        "success.html",
        user=session["user"],
        total_attempts=len(attempts_log),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin/attempts")
def view_attempts():
    """Route bonus pour le prof : voir en direct les tentatives de l'eleve."""
    rows = "".join(
        f"<tr><td>{u}</td><td>{p}</td><td>{time.strftime('%H:%M:%S', time.localtime(t))}</td></tr>"
        for u, p, t in attempts_log[-100:]
    )
    return f"""
    <html><body style="font-family:monospace;background:#0d1117;color:#e6edf3;padding:2rem">
    <h2>Tentatives recentes ({len(attempts_log)} au total)</h2>
    <table border="1" cellpadding="6" style="border-color:#232b36">
        <tr><th>Utilisateur</th><th>Mot de passe essaye</th><th>Heure</th></tr>
        {rows}
    </table>
    <p><a href="/" style="color:#ffb020">Retour au login</a></p>
    </body></html>
    """


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
