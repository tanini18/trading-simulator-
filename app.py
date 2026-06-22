"""
app.py — Main Flask Application
=================================
All routes in one file for simplicity.
Supports both local (SQLite) and online (MySQL/PythonAnywhere) databases.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template, make_response
from database import Database
from models.user import User
from models.stock import Stock
from models.trade import Trade

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET"] = os.environ.get("SECRET_KEY", "tradelearn-dev-key")

Database().setup()


def current_user():
    token   = request.cookies.get("token", "")
    payload = User.decode_token(token, app.config["SECRET"])
    if not payload:
        return None
    return User.find(payload["user_id"])


# ── Pages ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/learn")
def learn():
    return render_template("learn.html")

@app.route("/lessons")
def lessons():
    return render_template("lessons.html")

@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    u, pw = data.get("username","").strip(), data.get("password","")
    if not u or not pw:
        return jsonify({"error": "Fill in all fields"}), 400
    if len(pw) < 6:
        return jsonify({"error": "Password must be 6+ characters"}), 400
    try:
        user  = User.register(u, pw)
        token = user.make_token(app.config["SECRET"])
        resp  = make_response(jsonify({"ok": True, "user": user.to_dict()}))
        resp.set_cookie("token", token, httponly=True, max_age=86400)
        return resp, 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.login(data.get("username","").strip(), data.get("password",""))
    if not user:
        return jsonify({"error": "Wrong username or password"}), 401
    token = user.make_token(app.config["SECRET"])
    resp  = make_response(jsonify({"ok": True, "user": user.to_dict()}))
    resp.set_cookie("token", token, httponly=True, max_age=86400)
    return resp

@app.route("/api/logout", methods=["POST"])
def logout():
    resp = make_response(jsonify({"ok": True}))
    resp.delete_cookie("token")
    return resp


# ── Market ────────────────────────────────────────────────────────────────────

@app.route("/api/stocks")
def stocks():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    return jsonify({"stocks": [s.to_dict() for s in Stock.get_all()]})

@app.route("/api/me")
def me():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    open_trades = Trade.get_open(user.id)
    total_pnl   = 0
    for t in open_trades:
        s = Stock.find(t["symbol"])
        if s:
            total_pnl += (s.price - t["price"]) * t["shares"] \
                         if t["action"] == "BUY" \
                         else (t["price"] - s.price) * t["shares"]
    return jsonify({
        "user":           user.to_dict(),
        "open_count":     len(open_trades),
        "unrealised_pnl": round(total_pnl, 2)
    })


# ── Trades ────────────────────────────────────────────────────────────────────

@app.route("/api/trade/open", methods=["GET", "POST"])
def trade_open():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401

    if request.method == "GET":
        return jsonify({"trades": Trade.get_open(user.id)})

    data        = request.get_json()
    symbol      = data.get("symbol","").upper()
    action      = data.get("action","BUY").upper()
    shares      = float(data.get("shares", 0))
    stop_loss   = float(data["stop_loss"])   if data.get("stop_loss")   else None
    take_profit = float(data["take_profit"]) if data.get("take_profit") else None

    stock = Stock.find(symbol)
    if not stock:
        return jsonify({"error": f"Symbol '{symbol}' not found"}), 404

    trade, err = Trade.open(user, stock, action, shares, stop_loss, take_profit)
    if err:
        return jsonify({"error": err}), 400

    return jsonify({
        "ok":      True,
        "message": f"Opened {action} {shares}× {symbol} at ${stock.price:.2f}",
        "balance": user.balance
    })

@app.route("/api/trade/close", methods=["POST"])
def trade_close():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    data  = request.get_json()
    stock = Stock.find(data.get("symbol","").upper())
    if not stock:
        return jsonify({"error": "Symbol not found"}), 404
    pnl, err = Trade.close(data.get("trade_id"), user, stock.price)
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"ok": True, "pnl": pnl,
                    "message": f"Closed. P&L: {'+'if pnl>=0 else ''}${pnl:.2f}",
                    "balance": user.balance})

@app.route("/api/trade/history")
def trade_history():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    return jsonify({"trades": Trade.get_history(user.id)})

@app.route("/api/check-stops", methods=["POST"])
def check_stops():
    user = current_user()
    if not user:
        return jsonify({"triggered": []})
    prices    = {s.symbol: s.price for s in Stock.get_all()}
    triggered = Trade.check_stops(user, prices)
    return jsonify({"triggered": triggered})

@app.route("/api/quiz/save", methods=["POST"])
def save_quiz():
    user = current_user()
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    score = request.get_json().get("score", 0)
    Trade.save_quiz_score(user.id, score)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=False, port=5000)
