from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import hashlib
import os

app = Flask(__name__)
app.secret_key = "boardgame_secret_key_2026"

client = MongoClient("mongodb+srv://kitrishv2_db_user:mSokU8bhRQI7OqLW@cluster0.svak0jo.mongodb.net/")
db = client["boardgames_platform"]
users_col = db["users"]
events_col = db["events"]
requests_col = db["join_requests"]

INTERESTS = ["Стратегії","Рольові ігри","Квести","Детектив","Кооперативні","Сімейні","Пригоди","Фентезі","Жахи","Економіка","Карткові","Дуелі"]
EVENT_TYPES = ["Настільна гра","Квест","Турнір","Навчання"]

def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()
def current_user(): return db.users.find_one({"_id": ObjectId(session["user_id"])}) if session.get("user_id") else None

BASE = """<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BoardQuest</title>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700;900&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
:root{--bg:#0d0a07;--surface:#1a1410;--card:#221c16;--border:#3d2e1e;--gold:#c9963a;--gold2:#e8b84b;--red:#8b2e2e;--red2:#c04040;--text:#e8dcc8;--muted:#8a7a65;--green:#4a8c4a;}
*{margin:0;padding:0;box-sizing:border-box;}
body{background:var(--bg);color:var(--text);font-family:'Crimson Text',serif;font-size:17px;min-height:100vh;}
a{color:var(--gold);text-decoration:none;}a:hover{color:var(--gold2);}
nav{background:var(--surface);border-bottom:2px solid var(--border);padding:0 30px;display:flex;align-items:center;justify-content:space-between;height:60px;position:sticky;top:0;z-index:100;}
.logo{font-family:'Cinzel',serif;font-size:22px;color:var(--gold);letter-spacing:2px;}
.logo span{color:var(--red2);}
nav ul{list-style:none;display:flex;gap:6px;}
nav ul li a{padding:7px 14px;border-radius:4px;font-size:15px;color:var(--text);transition:background .2s;}
nav ul li a:hover,.nav-active{background:var(--border);color:var(--gold)!important;}
.nav-user{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--muted);}
.nav-user strong{color:var(--gold);}
.container{max-width:1100px;margin:0 auto;padding:30px 20px;}
.page-title{font-family:'Cinzel',serif;font-size:28px;color:var(--gold);margin-bottom:24px;border-bottom:1px solid var(--border);padding-bottom:12px;}
.subtitle{color:var(--muted);font-style:italic;margin-bottom:30px;font-size:16px;}
.cards-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px;}
.card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:22px;transition:border-color .2s,transform .2s;}
.card:hover{border-color:var(--gold);transform:translateY(-2px);}
.card-type{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:var(--muted);margin-bottom:6px;}
.card-title{font-family:'Cinzel',serif;font-size:17px;color:var(--gold2);margin-bottom:8px;}
.card-desc{color:var(--text);font-size:15px;margin-bottom:12px;line-height:1.5;}
.card-meta{font-size:13px;color:var(--muted);display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;}
.badge{background:var(--border);padding:3px 10px;border-radius:20px;font-size:12px;}
.card-footer{display:flex;justify-content:space-between;align-items:center;}
.spots{font-size:13px;}.full{color:var(--red2);}.open{color:var(--green);}
.btn{display:inline-block;padding:8px 20px;border-radius:4px;font-family:'Crimson Text',serif;font-size:16px;cursor:pointer;border:none;transition:all .2s;}
.btn-gold{background:var(--gold);color:#0d0a07;font-weight:600;}
.btn-gold:hover{background:var(--gold2);color:#0d0a07;}
.btn-red{background:var(--red);color:var(--text);}
.btn-red:hover{background:var(--red2);}
.btn-outline{background:transparent;border:1px solid var(--gold);color:var(--gold);}
.btn-outline:hover{background:var(--gold);color:#0d0a07;}
.btn-sm{padding:5px 14px;font-size:14px;}
.btn-ghost{background:transparent;border:1px solid var(--border);color:var(--muted);}
.btn-ghost:hover{border-color:var(--gold);color:var(--gold);}
.form-box{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:32px;max-width:520px;margin:0 auto;}
.form-title{font-family:'Cinzel',serif;font-size:22px;color:var(--gold);margin-bottom:24px;text-align:center;}
.form-group{margin-bottom:18px;}
label{display:block;font-size:14px;color:var(--muted);margin-bottom:6px;letter-spacing:.5px;}
input,select,textarea{width:100%;background:var(--surface);border:1px solid var(--border);color:var(--text);padding:10px 14px;border-radius:4px;font-family:'Crimson Text',serif;font-size:16px;transition:border-color .2s;}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--gold);}
textarea{resize:vertical;min-height:90px;}
select option{background:var(--surface);}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
.checkbox-group{display:flex;flex-wrap:wrap;gap:10px;}
.checkbox-item{display:flex;align-items:center;gap:6px;background:var(--surface);border:1px solid var(--border);padding:6px 12px;border-radius:4px;cursor:pointer;transition:border-color .2s;}
.checkbox-item:hover{border-color:var(--gold);}
.checkbox-item input[type=checkbox]{width:auto;accent-color:var(--gold);}
.alert{padding:12px 18px;border-radius:4px;margin-bottom:20px;font-size:15px;}
.alert-error{background:#3d1010;border:1px solid var(--red2);color:#e88;}
.alert-success{background:#0e2e0e;border:1px solid var(--green);color:#8e8;}
.hero{text-align:center;padding:60px 20px;}
.hero-title{font-family:'Cinzel',serif;font-size:48px;color:var(--gold);margin-bottom:16px;line-height:1.2;}
.hero-title span{color:var(--red2);}
.hero-sub{font-size:20px;color:var(--muted);font-style:italic;margin-bottom:36px;}
.hero-actions{display:flex;gap:16px;justify-content:center;flex-wrap:wrap;}
.divider{border:none;border-top:1px solid var(--border);margin:40px 0;}
.stats-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:40px;}
.stat-box{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:20px;text-align:center;}
.stat-num{font-family:'Cinzel',serif;font-size:32px;color:var(--gold);}
.stat-label{font-size:13px;color:var(--muted);margin-top:4px;}
.detail-box{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:30px;}
.detail-header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:20px;flex-wrap:wrap;gap:12px;}
.tag-list{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0;}
.tag{background:var(--border);padding:4px 12px;border-radius:20px;font-size:13px;color:var(--gold);}
.profile-header{display:flex;align-items:center;gap:24px;margin-bottom:30px;flex-wrap:wrap;}
.avatar{width:72px;height:72px;background:var(--border);border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'Cinzel',serif;font-size:28px;color:var(--gold);border:2px solid var(--gold);}
.profile-info h2{font-family:'Cinzel',serif;color:var(--gold);font-size:22px;}
.profile-info p{color:var(--muted);font-size:15px;}
.search-bar{display:flex;gap:10px;margin-bottom:24px;flex-wrap:wrap;}
.search-bar input{flex:1;min-width:200px;}
.filter-row{display:flex;gap:10px;margin-bottom:24px;flex-wrap:wrap;}
.filter-row select{width:auto;}
table{width:100%;border-collapse:collapse;}
th{text-align:left;padding:10px 14px;color:var(--muted);font-size:13px;letter-spacing:1px;text-transform:uppercase;border-bottom:1px solid var(--border);}
td{padding:10px 14px;border-bottom:1px solid var(--border);font-size:15px;}
tr:hover td{background:rgba(255,255,255,.02);}
.empty-state{text-align:center;padding:60px 20px;color:var(--muted);}
.empty-state p{font-size:18px;margin-bottom:16px;}
</style>
</head>
<body>
<nav>
  <div class="logo">Board<span>Quest</span></div>
  <ul>
    <li><a href="{{ url_for('index') }}" {% if active=='index' %}class="nav-active"{% endif %}>Головна</a></li>
    <li><a href="{{ url_for('events') }}" {% if active=='events' %}class="nav-active"{% endif %}>Події</a></li>
    <li><a href="{{ url_for('players') }}" {% if active=='players' %}class="nav-active"{% endif %}>Гравці</a></li>
    {% if session.user_id %}
    <li><a href="{{ url_for('create_event') }}" {% if active=='create' %}class="nav-active"{% endif %}>+ Подія</a></li>
    {% endif %}
  </ul>
  <div class="nav-user">
    {% if session.user_id %}
      <a href="{{ url_for('profile') }}"><strong>{{ session.username }}</strong></a>
      <a href="{{ url_for('logout') }}" class="btn btn-ghost btn-sm">Вийти</a>
    {% else %}
      <a href="{{ url_for('login') }}" class="btn btn-ghost btn-sm">Увійти</a>
      <a href="{{ url_for('register') }}" class="btn btn-gold btn-sm">Реєстрація</a>
    {% endif %}
  </div>
</nav>
{% with msgs = get_flashed_messages(with_categories=true) %}
{% if msgs %}
<div style="max-width:1100px;margin:16px auto;padding:0 20px;">
{% for cat,msg in msgs %}<div class="alert alert-{{ cat }}">{{ msg }}</div>{% endfor %}
</div>
{% endif %}
{% endwith %}
__CONTENT__
</body></html>"""

def render(content, **ctx):
    tmpl = BASE.replace("__CONTENT__", content)
    return render_template_string(tmpl, **ctx)

@app.route("/")
def index():
    total_events = events_col.count_documents({})
    total_users  = users_col.count_documents({})
    total_quests = events_col.count_documents({"type":"Квест"})
    recent = list(events_col.find().sort("created_at",-1).limit(6))
    for e in recent:
        e["spots_left"] = e["max_players"] - len(e.get("players",[]))
    content = """
<div class="container">
  <div class="hero">
    <div class="hero-title">Знайди свою <span>пригоду</span></div>
    <div class="hero-sub">Платформа для організації настільних ігор, квестів і турнірів</div>
    <div class="hero-actions">
      <a href="{{ url_for('events') }}" class="btn btn-gold">Переглянути події</a>
      {% if not session.user_id %}
      <a href="{{ url_for('register') }}" class="btn btn-outline">Приєднатись</a>
      {% else %}
      <a href="{{ url_for('create_event') }}" class="btn btn-outline">Створити подію</a>
      {% endif %}
    </div>
  </div>
  <div class="stats-row">
    <div class="stat-box"><div class="stat-num">{{ total_events }}</div><div class="stat-label">Активних подій</div></div>
    <div class="stat-box"><div class="stat-num">{{ total_users }}</div><div class="stat-label">Гравців</div></div>
    <div class="stat-box"><div class="stat-num">{{ total_quests }}</div><div class="stat-label">Квестів</div></div>
  </div>
  {% if recent %}
  <div class="page-title">Останні події</div>
  <div class="cards-grid">
    {% for e in recent %}
    <div class="card">
      <div class="card-type">{{ e.type }}</div>
      <div class="card-title">{{ e.title }}</div>
      <div class="card-desc">{{ e.description[:100] }}{% if e.description|length > 100 %}…{% endif %}</div>
      <div class="card-meta"><span> {{ e.date }}</span><span> {{ e.location }}</span></div>
      <div class="card-footer">
        <span class="spots {% if e.spots_left==0 %}full{% else %}open{% endif %}">
          {% if e.spots_left==0 %}Місць немає{% else %}{{ e.spots_left }} місць{% endif %}
        </span>
        <a href="{{ url_for('event_detail', event_id=e._id) }}" class="btn btn-outline btn-sm">Детальніше</a>
      </div>
    </div>
    {% endfor %}
  </div>
  {% endif %}
</div>"""
    return render(content, active="index", total_events=total_events,
                  total_users=total_users, total_quests=total_quests, recent=recent)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username  = request.form.get("username","").strip()
        email     = request.form.get("email","").strip()
        password  = request.form.get("password","")
        interests = request.form.getlist("interests")
        city      = request.form.get("city","").strip()
        if not username or not email or not password:
            flash("Заповніть всі поля","error"); return redirect(url_for("register"))
        if users_col.find_one({"$or":[{"username":username},{"email":email}]}):
            flash("Користувач вже існує","error"); return redirect(url_for("register"))
        users_col.insert_one({"username":username,"email":email,"password":hash_pw(password),
                               "interests":interests,"city":city,"bio":"","created_at":datetime.now()})
        flash("Реєстрація успішна! Увійдіть.","success"); return redirect(url_for("login"))
    content = """
<div class="container" style="padding-top:40px;">
<div class="form-box" style="max-width:620px;">
  <div class="form-title">Реєстрація</div>
  <form method="POST">
    <div class="form-row">
      <div class="form-group"><label>Нікнейм</label><input name="username" required placeholder="Ваш нік"></div>
      <div class="form-group"><label>Місто</label><input name="city" placeholder="Київ"></div>
    </div>
    <div class="form-group"><label>Email</label><input type="email" name="email" required></div>
    <div class="form-group"><label>Пароль</label><input type="password" name="password" required></div>
    <div class="form-group">
      <label>Інтереси</label>
      <div class="checkbox-group">
        {% for i in interests %}
        <label class="checkbox-item"><input type="checkbox" name="interests" value="{{ i }}"> {{ i }}</label>
        {% endfor %}
      </div>
    </div>
    <button type="submit" class="btn btn-gold" style="width:100%;">Зареєструватись</button>
  </form>
  <p style="text-align:center;margin-top:16px;color:var(--muted);">Вже є акаунт? <a href="{{ url_for('login') }}">Увійти</a></p>
</div>
</div>"""
    return render(content, active="", interests=INTERESTS)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        user = users_col.find_one({"username":username,"password":hash_pw(password)})
        if not user:
            flash("Невірний логін або пароль","error"); return redirect(url_for("login"))
        session["user_id"] = str(user["_id"]); session["username"] = user["username"]
        flash(f"Ласкаво просимо, {user['username']}!","success"); return redirect(url_for("index"))
    content = """
<div class="container" style="padding-top:60px;">
<div class="form-box">
  <div class="form-title">Вхід</div>
  <form method="POST">
    <div class="form-group"><label>Нікнейм</label><input name="username" required></div>
    <div class="form-group"><label>Пароль</label><input type="password" name="password" required></div>
    <button type="submit" class="btn btn-gold" style="width:100%;">Увійти</button>
  </form>
  <p style="text-align:center;margin-top:16px;color:var(--muted);">Немає акаунту? <a href="{{ url_for('register') }}">Реєстрація</a></p>
</div>
</div>"""
    return render(content, active="")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

@app.route("/events")
def events():
    q        = request.args.get("q","").strip()
    type_f   = request.args.get("type","")
    interest_f = request.args.get("interest","")
    filt = {}
    if q: filt["$or"] = [{"title":{"$regex":q,"$options":"i"}},{"description":{"$regex":q,"$options":"i"}}]
    if type_f: filt["type"] = type_f
    if interest_f: filt["interests"] = interest_f
    evlist = list(events_col.find(filt).sort("created_at",-1))
    for e in evlist:
        e["spots_left"] = e["max_players"] - len(e.get("players",[]))
    content = """
<div class="container">
  <div class="page-title">Всі події</div>
  <form method="GET">
    <div class="search-bar">
      <input name="q" value="{{ q }}" placeholder="Пошук за назвою або описом…">
      <button type="submit" class="btn btn-gold">Шукати</button>
      {% if q or type_f or interest_f %}<a href="{{ url_for('events') }}" class="btn btn-ghost">Скинути</a>{% endif %}
    </div>
    <div class="filter-row">
      <select name="type" onchange="this.form.submit()">
        <option value="">Всі типи</option>
        {% for t in types %}<option value="{{ t }}" {% if t==type_f %}selected{% endif %}>{{ t }}</option>{% endfor %}
      </select>
      <select name="interest" onchange="this.form.submit()">
        <option value="">Всі інтереси</option>
        {% for i in interests %}<option value="{{ i }}" {% if i==interest_f %}selected{% endif %}>{{ i }}</option>{% endfor %}
      </select>
    </div>
  </form>
  {% if evlist %}
  <div class="cards-grid">
    {% for e in evlist %}
    <div class="card">
      <div class="card-type"><span class="badge">{{ e.type }}</span></div>
      <div class="card-title" style="margin-top:8px;">{{ e.title }}</div>
      <div class="card-desc">{{ e.description[:120] }}{% if e.description|length > 120 %}…{% endif %}</div>
      <div class="tag-list">{% for i in e.get('interests',[]) %}<span class="tag">{{ i }}</span>{% endfor %}</div>
      <div class="card-meta">
        <span> {{ e.date }}</span><span> {{ e.location }}</span><span> {{ e.organizer_name }}</span>
      </div>
      <div class="card-footer">
        <span class="spots {% if e.spots_left==0 %}full{% else %}open{% endif %}">
          {% if e.spots_left==0 %}Немає місць{% else %}{{ e.spots_left }} / {{ e.max_players }} місць{% endif %}
        </span>
        <a href="{{ url_for('event_detail', event_id=e._id) }}" class="btn btn-outline btn-sm">Детальніше</a>
      </div>
    </div>
    {% endfor %}
  </div>
  {% else %}
  <div class="empty-state"><p>Подій не знайдено</p><a href="{{ url_for('events') }}" class="btn btn-gold">Всі події</a></div>
  {% endif %}
</div>"""
    return render(content, active="events", evlist=evlist, q=q,
                  type_f=type_f, interest_f=interest_f, types=EVENT_TYPES, interests=INTERESTS)

@app.route("/events/<event_id>")
def event_detail(event_id):
    ev = events_col.find_one({"_id":ObjectId(event_id)})
    if not ev: flash("Подію не знайдено","error"); return redirect(url_for("events"))
    ev["spots_left"] = ev["max_players"] - len(ev.get("players",[]))
    user = current_user()
    is_player    = user and str(user["_id"]) in ev.get("players",[])
    is_organizer = user and str(user["_id"]) == ev.get("organizer_id","")
    pending      = user and requests_col.find_one({"event_id":event_id,"user_id":str(user["_id"]),"status":"pending"})
    participants = list(users_col.find({"_id":{"$in":[ObjectId(p) for p in ev.get("players",[])]}}))
    req_list     = list(requests_col.find({"event_id":event_id,"status":"pending"})) if is_organizer else []
    for r in req_list:
        r["user"] = users_col.find_one({"_id":ObjectId(r["user_id"])})
    content = """
<div class="container">
  <div style="margin-bottom:16px;"><a href="{{ url_for('events') }}" style="color:var(--muted);font-size:15px;">← Назад до подій</a></div>
  <div class="detail-box">
    <div class="detail-header">
      <div>
        <div style="font-size:12px;letter-spacing:2px;color:var(--muted);text-transform:uppercase;margin-bottom:6px;">{{ ev.type }}</div>
        <h1 style="font-family:'Cinzel',serif;font-size:26px;color:var(--gold2);">{{ ev.title }}</h1>
      </div>
      <span class="spots {% if ev.spots_left==0 %}full{% else %}open{% endif %}" style="font-size:15px;">
        {% if ev.spots_left==0 %}Місць немає{% else %}{{ ev.spots_left }} вільних місць{% endif %}
      </span>
    </div>
    <p style="color:var(--text);line-height:1.7;margin-bottom:16px;">{{ ev.description }}</p>
    <div class="tag-list">{% for i in ev.get('interests',[]) %}<span class="tag">{{ i }}</span>{% endfor %}</div>
    <div class="card-meta" style="margin-top:16px;">
      <span> {{ ev.date }} о {{ ev.time }}</span>
      <span> {{ ev.location }}</span>
      <span> Організатор: <strong>{{ ev.organizer_name }}</strong></span>
      <span> {{ ev.players|length }} / {{ ev.max_players }} гравців</span>
    </div>
    {% if not session.user_id %}
      <a href="{{ url_for('login') }}" class="btn btn-gold" style="margin-top:16px;">Увійдіть щоб записатись</a>
    {% elif is_organizer %}
      <div style="margin-top:20px;padding:14px;background:var(--surface);border-radius:6px;border:1px solid var(--border);">
        <strong style="color:var(--gold);">Ви організатор</strong>
        <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
          <a href="{{ url_for('edit_event', event_id=ev._id) }}" class="btn btn-outline btn-sm">Редагувати</a>
          <a href="{{ url_for('delete_event', event_id=ev._id) }}" class="btn btn-red btn-sm" onclick="return confirm('Видалити подію?')">Видалити</a>
        </div>
      </div>
    {% elif is_player %}
      <div style="margin-top:16px;display:flex;gap:10px;align-items:center;">
        <span style="color:var(--green);">✓ Ви записані</span>
        <a href="{{ url_for('leave_event', event_id=ev._id) }}" class="btn btn-ghost btn-sm">Покинути</a>
      </div>
    {% elif pending %}
      <p style="margin-top:16px;color:var(--gold);"> Ваша заявка на розгляді</p>
    {% elif ev.spots_left > 0 %}
      <form method="POST" action="{{ url_for('join_event', event_id=ev._id) }}" style="margin-top:16px;">
        <div class="form-group"><label>Повідомлення організатору (необов'язково)</label>
        <textarea name="message" rows="2" placeholder="Коротко про себе…"></textarea></div>
        <button type="submit" class="btn btn-gold">Подати заявку</button>
      </form>
    {% else %}
      <p style="margin-top:16px;color:var(--red2);">Місць більше немає</p>
    {% endif %}
  </div>
  {% if participants %}
  <div style="margin-top:28px;">
    <div class="page-title" style="font-size:20px;">Учасники ({{ participants|length }})</div>
    <div class="cards-grid">
      {% for p in participants %}
      <div class="card" style="padding:16px;">
        <div style="display:flex;align-items:center;gap:12px;">
          <div class="avatar" style="width:44px;height:44px;font-size:18px;">{{ p.username[0].upper() }}</div>
          <div>
            <a href="{{ url_for('user_profile', uid=p._id) }}" style="font-family:'Cinzel',serif;font-size:15px;">{{ p.username }}</a>
            <div style="font-size:13px;color:var(--muted);">{{ p.city }}</div>
          </div>
        </div>
      </div>
      {% endfor %}
    </div>
  </div>
  {% endif %}
  {% if is_organizer and req_list %}
  <div style="margin-top:28px;">
    <div class="page-title" style="font-size:20px;">Заявки на вступ ({{ req_list|length }})</div>
    <div class="detail-box">
      <table>
        <tr><th>Гравець</th><th>Повідомлення</th><th>Дії</th></tr>
        {% for r in req_list %}
        <tr>
          <td><a href="{{ url_for('user_profile', uid=r.user._id) }}">{{ r.user.username }}</a></td>
          <td style="color:var(--muted);">{{ r.message or '—' }}</td>
          <td style="display:flex;gap:8px;padding-top:14px;">
            <a href="{{ url_for('approve_request', req_id=r._id) }}" class="btn btn-gold btn-sm">Прийняти</a>
            <a href="{{ url_for('reject_request', req_id=r._id) }}" class="btn btn-red btn-sm">Відхилити</a>
          </td>
        </tr>
        {% endfor %}
      </table>
    </div>
  </div>
  {% endif %}
</div>"""
    return render(content, active="events", ev=ev, is_player=is_player,
                  is_organizer=is_organizer, pending=pending,
                  participants=participants, req_list=req_list)

@app.route("/events/create", methods=["GET","POST"])
def create_event():
    if not session.get("user_id"): return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form.get("title","").strip()
        if not title: flash("Назва обов'язкова","error"); return redirect(url_for("create_event"))
        events_col.insert_one({
            "title": title, "description": request.form.get("description",""),
            "type": request.form.get("type","Настільна гра"),
            "date": request.form.get("date",""), "time": request.form.get("time",""),
            "location": request.form.get("location",""),
            "max_players": int(request.form.get("max_players",4)),
            "interests": request.form.getlist("interests"),
            "organizer_id": session["user_id"], "organizer_name": session["username"],
            "players": [session["user_id"]], "created_at": datetime.now()
        })
        flash("Подію створено!","success"); return redirect(url_for("events"))
    content = """
<div class="container" style="padding-top:30px;">
<div class="form-box" style="max-width:680px;">
  <div class="form-title">Нова подія</div>
  <form method="POST">
    <div class="form-group"><label>Назва події</label><input name="title" required placeholder="Наприклад: Вечір Catan у Львові"></div>
    <div class="form-row">
      <div class="form-group"><label>Тип</label>
        <select name="type">{% for t in types %}<option>{{ t }}</option>{% endfor %}</select>
      </div>
      <div class="form-group"><label>Макс. гравців</label><input type="number" name="max_players" value="4" min="2" max="50"></div>
    </div>
    <div class="form-group"><label>Опис</label><textarea name="description" placeholder="Розкажіть деталі…"></textarea></div>
    <div class="form-row">
      <div class="form-group"><label>Дата</label><input type="date" name="date" required></div>
      <div class="form-group"><label>Час</label><input type="time" name="time"></div>
    </div>
    <div class="form-group"><label>Місце проведення</label><input name="location" placeholder="Адреса або назва закладу"></div>
    <div class="form-group">
      <label>Категорії гри</label>
      <div class="checkbox-group">
        {% for i in interests %}<label class="checkbox-item"><input type="checkbox" name="interests" value="{{ i }}"> {{ i }}</label>{% endfor %}
      </div>
    </div>
    <button type="submit" class="btn btn-gold" style="width:100%;">Створити подію</button>
  </form>
</div>
</div>"""
    return render(content, active="create", types=EVENT_TYPES, interests=INTERESTS)

@app.route("/events/<event_id>/edit", methods=["GET","POST"])
def edit_event(event_id):
    if not session.get("user_id"): return redirect(url_for("login"))
    ev = events_col.find_one({"_id":ObjectId(event_id)})
    if not ev or ev["organizer_id"] != session["user_id"]:
        flash("Доступ заборонено","error"); return redirect(url_for("events"))
    if request.method == "POST":
        events_col.update_one({"_id":ObjectId(event_id)},{"$set":{
            "title": request.form.get("title",""), "description": request.form.get("description",""),
            "type": request.form.get("type",""), "date": request.form.get("date",""),
            "time": request.form.get("time",""), "location": request.form.get("location",""),
            "max_players": int(request.form.get("max_players",4)),
            "interests": request.form.getlist("interests")
        }})
        flash("Подію оновлено","success"); return redirect(url_for("event_detail", event_id=event_id))
    content = """
<div class="container" style="padding-top:30px;">
<div class="form-box" style="max-width:680px;">
  <div class="form-title">Редагувати подію</div>
  <form method="POST">
    <div class="form-group"><label>Назва</label><input name="title" value="{{ ev.title }}" required></div>
    <div class="form-row">
      <div class="form-group"><label>Тип</label>
        <select name="type">{% for t in types %}<option {% if t==ev.type %}selected{% endif %}>{{ t }}</option>{% endfor %}</select>
      </div>
      <div class="form-group"><label>Макс. гравців</label><input type="number" name="max_players" value="{{ ev.max_players }}"></div>
    </div>
    <div class="form-group"><label>Опис</label><textarea name="description">{{ ev.description }}</textarea></div>
    <div class="form-row">
      <div class="form-group"><label>Дата</label><input type="date" name="date" value="{{ ev.date }}"></div>
      <div class="form-group"><label>Час</label><input type="time" name="time" value="{{ ev.time }}"></div>
    </div>
    <div class="form-group"><label>Місце</label><input name="location" value="{{ ev.location }}"></div>
    <div class="form-group">
      <label>Категорії</label>
      <div class="checkbox-group">
        {% for i in interests %}<label class="checkbox-item"><input type="checkbox" name="interests" value="{{ i }}" {% if i in ev.get('interests',[]) %}checked{% endif %}> {{ i }}</label>{% endfor %}
      </div>
    </div>
    <button type="submit" class="btn btn-gold" style="width:100%;">Зберегти</button>
  </form>
</div>
</div>"""
    return render(content, active="events", ev=ev, types=EVENT_TYPES, interests=INTERESTS)

@app.route("/events/<event_id>/delete")
def delete_event(event_id):
    if not session.get("user_id"): return redirect(url_for("login"))
    ev = events_col.find_one({"_id":ObjectId(event_id)})
    if ev and ev["organizer_id"] == session["user_id"]:
        events_col.delete_one({"_id":ObjectId(event_id)})
        requests_col.delete_many({"event_id":event_id})
        flash("Подію видалено","success")
    return redirect(url_for("events"))

@app.route("/events/<event_id>/join", methods=["POST"])
def join_event(event_id):
    if not session.get("user_id"): return redirect(url_for("login"))
    if not requests_col.find_one({"event_id":event_id,"user_id":session["user_id"]}):
        requests_col.insert_one({"event_id":event_id,"user_id":session["user_id"],
                                  "message":request.form.get("message",""),
                                  "status":"pending","created_at":datetime.now()})
        flash("Заявку подано!","success")
    return redirect(url_for("event_detail", event_id=event_id))

@app.route("/requests/<req_id>/approve")
def approve_request(req_id):
    req = requests_col.find_one({"_id":ObjectId(req_id)})
    if req:
        ev = events_col.find_one({"_id":ObjectId(req["event_id"])})
        if ev and ev["organizer_id"] == session.get("user_id",""):
            if ev["max_players"] - len(ev.get("players",[])) > 0:
                events_col.update_one({"_id":ev["_id"]},{"$addToSet":{"players":req["user_id"]}})
                requests_col.update_one({"_id":ObjectId(req_id)},{"$set":{"status":"approved"}})
                flash("Гравця прийнято","success")
            else:
                flash("Місць немає","error")
    return redirect(url_for("event_detail", event_id=req["event_id"]))

@app.route("/requests/<req_id>/reject")
def reject_request(req_id):
    req = requests_col.find_one({"_id":ObjectId(req_id)})
    if req:
        requests_col.update_one({"_id":ObjectId(req_id)},{"$set":{"status":"rejected"}})
        flash("Заявку відхилено","success")
    return redirect(url_for("event_detail", event_id=req["event_id"]))

@app.route("/events/<event_id>/leave")
def leave_event(event_id):
    if session.get("user_id"):
        events_col.update_one({"_id":ObjectId(event_id)},{"$pull":{"players":session["user_id"]}})
        flash("Ви покинули подію","success")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/players")
def players():
    interest_f = request.args.get("interest","")
    city_f     = request.args.get("city","").strip()
    q          = request.args.get("q","").strip()
    filt = {}
    if interest_f: filt["interests"] = interest_f
    if city_f: filt["city"] = {"$regex":city_f,"$options":"i"}
    if q: filt["username"] = {"$regex":q,"$options":"i"}
    plist = list(users_col.find(filt).sort("created_at",-1).limit(60))
    content = """
<div class="container">
  <div class="page-title">Пошук гравців</div>
  <p class="subtitle">Знайдіть партнерів за спільними інтересами</p>
  <form method="GET">
    <div class="search-bar">
      <input name="q" value="{{ q }}" placeholder="Пошук за нікнеймом…">
      <input name="city" value="{{ city_f }}" placeholder="Місто…" style="max-width:200px;">
      <button type="submit" class="btn btn-gold">Знайти</button>
      {% if q or city_f or interest_f %}<a href="{{ url_for('players') }}" class="btn btn-ghost">Скинути</a>{% endif %}
    </div>
    <div class="filter-row">
      <select name="interest" onchange="this.form.submit()">
        <option value="">Всі інтереси</option>
        {% for i in interests %}<option value="{{ i }}" {% if i==interest_f %}selected{% endif %}>{{ i }}</option>{% endfor %}
      </select>
    </div>
  </form>
  {% if plist %}
  <div class="cards-grid">
    {% for p in plist %}
    <div class="card" style="padding:20px;">
      <div class="profile-header" style="margin-bottom:12px;">
        <div class="avatar" style="width:52px;height:52px;font-size:22px;">{{ p.username[0].upper() }}</div>
        <div>
          <a href="{{ url_for('user_profile', uid=p._id) }}" style="font-family:'Cinzel',serif;font-size:16px;">{{ p.username }}</a>
          {% if p.city %}<div style="font-size:13px;color:var(--muted);"> {{ p.city }}</div>{% endif %}
        </div>
      </div>
      {% if p.bio %}<p style="font-size:14px;color:var(--muted);margin-bottom:10px;">{{ p.bio[:80] }}</p>{% endif %}
      <div class="tag-list">{% for i in p.get('interests',[]) %}<span class="tag">{{ i }}</span>{% endfor %}</div>
    </div>
    {% endfor %}
  </div>
  {% else %}
  <div class="empty-state"><p>Гравців не знайдено</p></div>
  {% endif %}
</div>"""
    return render(content, active="players", plist=plist, interests=INTERESTS,
                  interest_f=interest_f, city_f=city_f, q=q)

@app.route("/profile")
def profile():
    if not session.get("user_id"): return redirect(url_for("login"))
    return redirect(url_for("user_profile", uid=session["user_id"]))

@app.route("/users/<uid>", methods=["GET","POST"])
def user_profile(uid):
    try: u = users_col.find_one({"_id":ObjectId(uid)})
    except: flash("Не знайдено","error"); return redirect(url_for("players"))
    if not u: flash("Користувача не знайдено","error"); return redirect(url_for("players"))
    is_own = session.get("user_id") == str(u["_id"])
    if request.method == "POST" and is_own:
        users_col.update_one({"_id":u["_id"]},{"$set":{
            "city": request.form.get("city",""),
            "bio": request.form.get("bio",""),
            "interests": request.form.getlist("interests")
        }})
        flash("Профіль оновлено","success"); return redirect(url_for("user_profile", uid=uid))
    my_events = list(events_col.find({"organizer_id":str(u["_id"])}).sort("created_at",-1).limit(5))
    joined    = list(events_col.find({"players":str(u["_id"]),"organizer_id":{"$ne":str(u["_id"])}}).sort("created_at",-1).limit(5))
    content = """
<div class="container">
  <div class="detail-box">
    <div class="profile-header">
      <div class="avatar">{{ u.username[0].upper() }}</div>
      <div class="profile-info">
        <h2>{{ u.username }}</h2>
        <p>{% if u.city %}📍 {{ u.city }}{% endif %}</p>
        {% if u.bio %}<p style="margin-top:6px;">{{ u.bio }}</p>{% endif %}
      </div>
    </div>
    <div class="tag-list">{% for i in u.get('interests',[]) %}<span class="tag">{{ i }}</span>{% endfor %}</div>
    {% if is_own %}
    <hr class="divider" style="margin:24px 0;">
    <div style="font-family:'Cinzel',serif;font-size:16px;color:var(--gold);margin-bottom:16px;">Редагувати профіль</div>
    <form method="POST">
      <div class="form-row">
        <div class="form-group"><label>Місто</label><input name="city" value="{{ u.city or '' }}"></div>
        <div class="form-group"><label>Про себе</label><input name="bio" value="{{ u.bio or '' }}" placeholder="Коротко…"></div>
      </div>
      <div class="form-group">
        <label>Мої інтереси</label>
        <div class="checkbox-group">
          {% for i in interests %}<label class="checkbox-item"><input type="checkbox" name="interests" value="{{ i }}" {% if i in u.get('interests',[]) %}checked{% endif %}> {{ i }}</label>{% endfor %}
        </div>
      </div>
      <button type="submit" class="btn btn-gold">Зберегти</button>
    </form>
    {% endif %}
  </div>
  {% if my_events %}
  <div style="margin-top:28px;">
    <div class="page-title" style="font-size:20px;">Організовані події</div>
    <div class="cards-grid">
      {% for e in my_events %}
      <div class="card">
        <div class="card-type">{{ e.type }}</div>
        <div class="card-title">{{ e.title }}</div>
        <div class="card-meta"><span> {{ e.date }}</span><span> {{ e.location }}</span></div>
        <a href="{{ url_for('event_detail', event_id=e._id) }}" class="btn btn-outline btn-sm">Детальніше</a>
      </div>
      {% endfor %}
    </div>
  </div>
  {% endif %}
  {% if joined %}
  <div style="margin-top:28px;">
    <div class="page-title" style="font-size:20px;">Участь у подіях</div>
    <div class="cards-grid">
      {% for e in joined %}
      <div class="card">
        <div class="card-type">{{ e.type }}</div>
        <div class="card-title">{{ e.title }}</div>
        <div class="card-meta"><span> {{ e.date }}</span></div>
        <a href="{{ url_for('event_detail', event_id=e._id) }}" class="btn btn-outline btn-sm">Детальніше</a>
      </div>
      {% endfor %}
    </div>
  </div>
  {% endif %}
</div>"""
    return render(content, active="", u=u, is_own=is_own,
                  interests=INTERESTS, my_events=my_events, joined=joined)

@app.route("/api/events")
def api_events():
    return jsonify(list(events_col.find({}, {"_id":0})))

@app.route("/api/players")
def api_players():
    interest = request.args.get("interest","")
    filt = {"interests":interest} if interest else {}
    return jsonify(list(users_col.find(filt, {"password":0,"_id":0})))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
