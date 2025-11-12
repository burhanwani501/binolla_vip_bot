from flask
 import Flask, request, jsonify, render_template_string
import pymysql, os, requests

app = Flask(__name__)

MYSQL_HOST = os.getenv("sql12.freesqldatabase.com")
MYSQL_USER = os.getenv("sql12807348")
MYSQL_PASSWORD = os.getenv("x6DpEqVTsQ")
MYSQL_DB = os.getenv("sql12807348")
ADMIN_API_KEY = os.getenv("Monster501", "Monster501")
BOT_NOTIFY_URL = os.getenv("https://binolla-vip-bot.onrender.com/notify", "")

def get_db():
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        ssl={"ssl": {}},
        cursorclass=pymysql.cursors.DictCursor,
    )

@app.route('/')
def home():
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM traders ORDER BY id DESC")
        rows = cur.fetchall()
    db.close()
    html = """
    <h2> Binolla VIP Admin Panel</h2>
    <table border="1" cellpadding="6">
        <tr><th>ID</th><th>Trader ID</th><th>Registered</th><th>Deposited</th><th>Last Deposit</th></tr>
        {% for r in rows %}
        <tr>
          <td>{{r.id}}</td><td>{{r.trader_id}}</td>
          <td>{{r.registered_via_you}}</td><td>{{r.deposited}}</td>
          <td>{{r.last_deposit}}</td>
        </tr>
        {% endfor %}
    </table>
    """
    return render_template_string(html, rows=rows)

@app.route('/api/webhook/binolla', methods=['POST'])
def binolla_webhook():
    auth_header = request.headers.get("Authorization")
    if auth_header != f"Bearer {ADMIN_API_KEY}":
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    event_type = data.get("event_type")
    trader_id = data.get("trader_id")
    email = data.get("email")
    name = data.get("name", "")
    deposit_amount = float(data.get("amount", 0))

    if not trader_id:
        return jsonify({"error": "Missing trader_id"}), 400

    db = get_db()
    try:
        with db.cursor() as cur:
            if event_type == "signup":
                cur.execute("""INSERT IGNORE INTO traders
                               (trader_id,email,full_name,registered_via_you)
                               VALUES (%s,%s,%s,1)""",
                            (trader_id,email,name))
            elif event_type == "deposit":
                if deposit_amount >= 10:
                    cur.execute("""UPDATE traders SET deposited=1,
                                   last_deposit=%s WHERE trader_id=%s""",
                                (deposit_amount,trader_id))
                    db.commit()
                    if BOT_NOTIFY_URL:
                        requests.post(BOT_NOTIFY_URL, json={"trader_id": trader_id})
                else:
                    cur.execute("UPDATE traders SET last_deposit=%s WHERE trader_id=%s",
                                (deposit_amount, trader_id))
            db.commit()
        db.close()
        return jsonify({"success": True}), 200
    except Exception as e:
        print("Webhook error:", e)
        return jsonify({"error": str(e)}), 500