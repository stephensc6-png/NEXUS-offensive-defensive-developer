import os, platform, subprocess, socket, shutil
from flask import Flask, render_template, request, jsonify, session, redirect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("NEXUS_SECRET", os.urandom(32))
USERNAME = os.environ.get("NEXUS_USER", "nexus")
PASSWORD = os.environ.get("NEXUS_PASSWORD", "change-me")
PASSWORD_HASH = generate_password_hash(PASSWORD)

def run_cmd(args, timeout=8):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return (p.stdout + p.stderr).strip()[:6000]
    except Exception as e:
        return str(e)

@app.before_request
def auth_guard():
    if request.endpoint not in ("login", "static") and not session.get("logged_in"):
        return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        if request.form.get("username") == USERNAME and check_password_hash(PASSWORD_HASH, request.form.get("password", "")):
            session["logged_in"] = True
            return redirect("/")
        error = "Invalid login"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/status")
def status():
    return jsonify({
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "uptime": run_cmd(["uptime"]),
        "ip": run_cmd(["hostname", "-I"]),
        "memory": run_cmd(["free", "-h"]),
        "disk": run_cmd(["df", "-h", "/"]),
        "interfaces": run_cmd(["ip", "-brief", "address"]),
        "cpu": platform.processor() or "ARM Linux"
    })

@app.route("/api/tool", methods=["POST"])
def tool():
    data = request.get_json(silent=True) or {}
    name = data.get("tool")
    value = str(data.get("value", "")).strip()
    # Strict allowlist; never execute arbitrary shell input.
    if name == "ping":
        import ipaddress
        try:
            ipaddress.ip_address(value)
        except ValueError:
            return jsonify(output="Enter an IP address (not a hostname)."), 400
        return jsonify(output=run_cmd(["ping", "-c", "3", "-W", "2", value], timeout=10))
    if name == "dns":
        if not value or len(value) > 253 or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-" for c in value):
            return jsonify(output="Invalid domain name."), 400
        return jsonify(output=run_cmd(["nslookup", value]))
    if name == "dev":
        return jsonify(output="Python: " + run_cmd(["python3", "--version"]) + "\n\nC compiler: " + (shutil.which("gcc") or "not installed") + "\n\nGit: " + (shutil.which("git") or "not installed"))
    if name == "logs":
        return jsonify(output=run_cmd(["journalctl", "-n", "40", "--no-pager"]))
    if name == "scan":
        return jsonify(output="Starter placeholder: use only in an authorized lab. Network scanning module is not enabled in this initial build.")
    return jsonify(output="Unknown tool."), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
