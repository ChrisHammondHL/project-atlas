#!/usr/bin/env python3
"""
Project Atlas — Sales Pipeline API
Lightweight Flask REST API for the sales CRM.
"""

import sqlite3
import json
import uuid
import os
import re
from datetime import datetime, date, timedelta
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

# Use ATLAS_DB_PATH env var (Railway persistent volume) or fall back to local db/
_default_db = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
DB_PATH = os.environ.get('ATLAS_DB_PATH', _default_db)
DASHBOARD_DIR = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

app = Flask(__name__, static_folder=DASHBOARD_DIR)
app.secret_key = os.environ.get('ATLAS_SECRET_KEY', 'atlas-dev-secret-change-in-prod')

# ── Users ────────────────────────────────────────────────────────────────────
# role: 'manager' sees everything; 'rep' defaults to their own pipeline
USERS = {
    # Managers
    'chris.hammond@henrilloyd.com': {'password': generate_password_hash('S14h-2ems-ach8!'), 'name': 'Chris Hammond', 'role': 'manager', 'rep': None},
    'tom.jobson@henrilloyd.com': {'password': generate_password_hash('1963HLCFO'), 'name': 'Tom Jobson', 'role': 'manager', 'rep': None},
    'chris':    {'password': generate_password_hash('S14h-2ems-ach8!'), 'name': 'Chris Hammond',          'role': 'manager', 'rep': None},
    'manager2': {'password': generate_password_hash('Henri2026'), 'name': 'Manager 2',              'role': 'manager', 'rep': None},
    'manager3': {'password': generate_password_hash('Henri2026'), 'name': 'Manager 3',              'role': 'manager', 'rep': None},
    # Wholesale reps
    'tommy':    {'password': generate_password_hash('0000'), 'name': 'Tommy Entwistle',          'role': 'rep', 'rep': 'Tommy Entwistle'},
    'tommy.entwistle@henrilloyd.com': {'password': generate_password_hash('0000'), 'name': 'Tommy Entwistle', 'role': 'rep', 'rep': 'Tommy Entwistle'},
    'lars':     {'password': generate_password_hash('Henri2026'), 'name': 'Lars-Erik Heibek',       'role': 'rep', 'rep': 'Lars-Erik Heibek'},
    'larserik.heibek@henrilloyd.com': {'password': generate_password_hash('12345678'), 'name': 'Lars-Erik Heibek', 'role': 'rep', 'rep': 'Lars-Erik Heibek'},
    'karl':     {'password': generate_password_hash('Henri2026'), 'name': 'Karl Zeitz',             'role': 'rep', 'rep': 'Karl Zeitz'},
    'john':     {'password': generate_password_hash('Henri2026'), 'name': 'John den Engelsman',     'role': 'rep', 'rep': 'John den Engelsman'},
    # Corporate reps
    'ross':     {'password': generate_password_hash('Henri2026'), 'name': 'Ross Partridge',         'role': 'rep', 'rep': 'Ross Partridge'},
    'ross.partridge@henrilloyd.com': {'password': generate_password_hash('0000'), 'name': 'Ross Partridge', 'role': 'manager', 'rep': None},
    'ian':      {'password': generate_password_hash('Henri2026'), 'name': 'Ian Holtedahl-Finlay',   'role': 'rep', 'rep': 'Ian Holtedahl-Finlay'},
    'ian.holtedahl-finlay@henrilloyd.com': {'password': generate_password_hash('12345678'), 'name': 'Ian Holtedahl-Finlay', 'role': 'rep', 'rep': 'Ian Holtedahl-Finlay'},
    'riccardo': {'password': generate_password_hash('Henri2026'), 'name': 'Riccardo Colla',         'role': 'rep', 'rep': 'Riccardo Colla'},
    # Test / demo accounts
    'testhl63': {'password': generate_password_hash('PassHL63'), 'name': 'Test User',             'role': 'manager', 'rep': None},
}


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized'}), 401
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    # Migrations — safe to run on every connect (IF NOT EXISTS equivalent via try/except)
    for col_def in [
        "ALTER TABLE pipeline ADD COLUMN decision_makers TEXT",
    ]:
        try:
            db.execute(col_def)
            db.commit()
        except Exception:
            pass
    return db


def now_iso():
    return datetime.utcnow().isoformat()


def fy_start() -> str:
    """Return the ISO date string for the start of the current financial year (1 July)."""
    today = date.today()
    year = today.year if today.month >= 7 else today.year - 1
    return f"{year}-07-01"


def fy_quarter(date_col: str) -> str:
    """SQLite expression returning FY quarter label (e.g. 'FY27-Q1') for a date column."""
    # FY quarter: month 7-9 → Q1, 10-12 → Q2, 1-3 → Q3, 4-6 → Q4
    # FY year label = calendar year + 1 if month >= 7, else calendar year
    return (
        f"'FY' || CASE WHEN CAST(strftime('%m', {date_col}) AS INT) >= 7 "
        f"THEN SUBSTR(strftime('%Y', {date_col}), 3) + 1 "
        f"ELSE SUBSTR(strftime('%Y', {date_col}), 3) END "
        f"|| '-Q' || CASE "
        f"WHEN CAST(strftime('%m', {date_col}) AS INT) BETWEEN 7 AND 9 THEN '1' "
        f"WHEN CAST(strftime('%m', {date_col}) AS INT) BETWEEN 10 AND 12 THEN '2' "
        f"WHEN CAST(strftime('%m', {date_col}) AS INT) BETWEEN 1 AND 3 THEN '3' "
        f"ELSE '4' END"
    )


def row_to_dict(row):
    return dict(row) if row else None


# ── Auth routes ──────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip().lower()
        password = request.form.get('password') or ''
        user = USERS.get(username)
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            session['name'] = user['name']
            session['role'] = user['role']
            session['rep'] = user['rep']
            return redirect('/')
        return redirect('/login?error=1')
    return send_from_directory(DASHBOARD_DIR, 'login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


@app.route('/api/me')
@login_required
def me():
    return jsonify({
        'username': session['username'],
        'name': session['name'],
        'role': session['role'],
        'rep': session.get('rep'),
    })


# ── Static files ────────────────────────────────────────────────────────────

@app.route('/')
@login_required
def index():
    return send_from_directory(DASHBOARD_DIR, 'index.html')

@app.route('/sales.html')
@login_required
def sales():
    return send_from_directory(DASHBOARD_DIR, 'sales.html')

@app.route('/atlas_data.json')
@login_required
def atlas_data():
    return send_from_directory(DASHBOARD_DIR, 'atlas_data.json')

@app.route('/<path:filename>')
def static_files(filename):
    if filename.startswith('api/'):
        from flask import abort
        abort(404)
    # Login page always accessible
    if filename == 'login.html':
        return send_from_directory(DASHBOARD_DIR, filename)
    if 'username' not in session:
        return redirect('/login')
    return send_from_directory(DASHBOARD_DIR, filename)


# ── Pipeline CRUD ────────────────────────────────────────────────────────────

@app.route('/api/pipeline', methods=['GET'])
@login_required
def list_pipeline():
    db = get_db()
    stage = request.args.get('stage')
    rep = request.args.get('rep')
    conf_min = request.args.get('conf_min', 0, type=int)
    conf_max = request.args.get('conf_max', 100, type=int)

    query = """
        SELECT p.*,
               COUNT(a.id) as activity_count,
               MAX(a.activity_date) as last_activity_date
        FROM pipeline p
        LEFT JOIN pipeline_activities a ON a.pipeline_id = p.id
        WHERE p.confidence BETWEEN ? AND ?
    """
    params = [conf_min, conf_max]

    if stage and stage != 'ALL':
        query += " AND p.stage = ?"
        params.append(stage)
    if rep and rep != 'ALL':
        query += " AND p.rep = ?"
        params.append(rep)

    query += " GROUP BY p.id ORDER BY p.confidence DESC, p.opportunity_gbp DESC"

    rows = db.execute(query, params).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/pipeline/<pid>', methods=['GET'])
@login_required
def get_deal(pid):
    db = get_db()
    deal = db.execute("SELECT * FROM pipeline WHERE id=?", (pid,)).fetchone()
    if not deal:
        db.close()
        return jsonify({'error': 'Not found'}), 404
    activities = db.execute(
        "SELECT * FROM pipeline_activities WHERE pipeline_id=? ORDER BY activity_date DESC",
        (pid,)
    ).fetchall()
    result = dict(deal)
    result['activities'] = [dict(a) for a in activities]
    db.close()
    return jsonify(result)


@app.route('/api/pipeline', methods=['POST'])
@login_required
def create_deal():
    data = request.json
    if not data.get('account_name'):
        return jsonify({'error': 'account_name required'}), 400

    pid = 'PIPE_' + uuid.uuid4().hex[:8].upper()
    now = now_iso()
    db = get_db()
    # Auto-create or find a customer record for this account
    org_id = data.get('org_id')
    if not org_id:
        existing_org = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (data['account_name'],)
        ).fetchone()
        if existing_org:
            org_id = existing_org['id']
        else:
            org_id = 'ORG_' + uuid.uuid4().hex[:8].upper()
            db.execute("""
                INSERT INTO organisations
                    (id, name, outlet_type, status, data_quality, confidence,
                     source_primary, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (
                org_id, data['account_name'],
                data.get('outlet_type', 'OTHER'),
                'ACTIVE', 'MANUAL', 1.0, 'MANUAL_ENTRY', now, now
            ))

    db.execute("""
        INSERT INTO pipeline
            (id, org_id, account_name, account_type, outlet_type, positioning,
             rep, stage, confidence, opportunity_gbp, margin_pct, notes,
             next_action, next_action_date, first_contact_date, close_target_date,
             decision_makers, created_at, updated_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        pid,
        org_id,
        data['account_name'],
        data.get('account_type', 'NEW'),
        data.get('outlet_type'),
        data.get('positioning'),
        data.get('rep'),
        data.get('stage', 'PROSPECT'),
        int(data.get('confidence', 20)),
        data.get('opportunity_gbp'),
        data.get('margin_pct'),
        data.get('notes'),
        data.get('next_action'),
        data.get('next_action_date'),
        data.get('first_contact_date', date.today().isoformat()),
        data.get('close_target_date'),
        data.get('decision_makers'),
        now, now
    ))
    db.commit()
    deal = db.execute("SELECT * FROM pipeline WHERE id=?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(deal)), 201


@app.route('/api/pipeline/<pid>', methods=['PUT'])
@login_required
def update_deal(pid):
    data = request.json
    now = now_iso()
    db = get_db()
    existing = db.execute("SELECT id FROM pipeline WHERE id=?", (pid,)).fetchone()
    if not existing:
        db.close()
        return jsonify({'error': 'Not found'}), 404

    fields = ['account_name','account_type','outlet_type','positioning','rep',
              'stage','confidence','opportunity_gbp','potential_gbp','margin_pct','notes',
              'next_action','next_action_date','close_target_date','won_date','lost_reason',
              'org_id','decision_makers']
    updates = []
    params = []
    for f in fields:
        if f in data:
            updates.append(f"{f}=?")
            params.append(data[f])
    updates.append("updated_at=?")
    params.append(now)
    params.append(pid)

    db.execute(f"UPDATE pipeline SET {', '.join(updates)} WHERE id=?", params)
    db.commit()
    deal = db.execute("SELECT * FROM pipeline WHERE id=?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(deal))


@app.route('/api/pipeline/<pid>', methods=['DELETE'])
@login_required
def delete_deal(pid):
    db = get_db()
    db.execute("DELETE FROM pipeline WHERE id=?", (pid,))
    db.commit()
    db.close()
    return jsonify({'deleted': pid})


# ── Activities ───────────────────────────────────────────────────────────────

@app.route('/api/pipeline/<pid>/activities', methods=['POST'])
@login_required
def add_activity(pid):
    data = request.json
    aid = 'ACT_' + uuid.uuid4().hex[:8].upper()
    act_date = data.get('activity_date', date.today().isoformat())
    # compute ISO week
    d = date.fromisoformat(act_date)
    week_key = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
    db = get_db()
    db.execute("""
        INSERT INTO pipeline_activities
            (id, pipeline_id, activity_type, activity_date, week_key, notes, outcome, created_at)
        VALUES (?,?,?,?,?,?,?,?)
    """, (aid, pid, data.get('activity_type','CALL'), act_date, week_key,
          data.get('notes'), data.get('outcome','NEUTRAL'), now_iso()))
    # update pipeline updated_at
    db.execute("UPDATE pipeline SET updated_at=? WHERE id=?", (now_iso(), pid))
    db.commit()
    db.close()
    return jsonify({'id': aid}), 201


# ── Budget targets ────────────────────────────────────────────────────────────

@app.route('/api/budget', methods=['GET'])
@login_required
def list_budget():
    db = get_db()
    rows = db.execute("SELECT * FROM budget_targets ORDER BY period_type, period_key").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/budget/<bid>', methods=['DELETE'])
@login_required
def delete_budget(bid):
    db = get_db()
    db.execute("DELETE FROM budget_targets WHERE id=?", (bid,))
    db.commit()
    db.close()
    return jsonify({'ok': True})


@app.route('/api/budget/<bid>', methods=['PUT'])
@login_required
def update_budget(bid):
    data = request.json
    db = get_db()
    db.execute("UPDATE budget_targets SET target_gbp=? WHERE id=?", (data['target_gbp'], bid))
    db.commit()
    db.close()
    return jsonify({'ok': True})


@app.route('/api/budget', methods=['POST'])
@login_required
def set_budget():
    data = request.json
    bid = 'BT_' + uuid.uuid4().hex[:8].upper()
    db = get_db()
    db.execute("""
        INSERT INTO budget_targets (id, period_type, period_key, rep, target_gbp, created_at)
        VALUES (?,?,?,?,?,?)
        ON CONFLICT(period_type, period_key, rep) DO UPDATE SET target_gbp=excluded.target_gbp
    """, (bid, data['period_type'], data['period_key'], data.get('rep'), data['target_gbp'], now_iso()))
    db.commit()
    db.close()
    return jsonify({'ok': True})


# ── Summary / forecast ───────────────────────────────────────────────────────

@app.route('/api/summary', methods=['GET'])
@login_required
def summary():
    db = get_db()

    # Pipeline totals by stage
    by_stage = db.execute("""
        SELECT stage,
               COUNT(*) as count,
               SUM(opportunity_gbp) as total_gbp,
               AVG(confidence) as avg_confidence,
               SUM(opportunity_gbp * confidence / 100.0) as weighted_gbp
        FROM pipeline
        WHERE stage NOT IN ('WON','SHIPPED','LOST')
        GROUP BY stage
    """).fetchall()

    # Won this financial year (July–June) — includes SHIPPED (fulfilled)
    won = db.execute("""
        SELECT COUNT(*) as count, SUM(opportunity_gbp) as total_gbp
        FROM pipeline WHERE stage IN ('WON','SHIPPED') AND won_date >= ?
    """, (fy_start(),)).fetchone()

    # Shipped this financial year
    shipped = db.execute("""
        SELECT COUNT(*) as count, SUM(opportunity_gbp) as total_gbp
        FROM pipeline WHERE stage='SHIPPED' AND won_date >= ?
    """, (fy_start(),)).fetchone()

    # By rep
    by_rep = db.execute("""
        SELECT rep,
               COUNT(*) as deals,
               SUM(CASE WHEN stage IN ('WON','SHIPPED') THEN opportunity_gbp ELSE 0 END) as won_gbp,
               SUM(CASE WHEN stage='SHIPPED' THEN opportunity_gbp ELSE 0 END) as shipped_gbp,
               SUM(CASE WHEN stage NOT IN ('WON','SHIPPED','LOST') THEN opportunity_gbp * confidence / 100.0 ELSE 0 END) as pipeline_weighted,
               COUNT(CASE WHEN next_action_date < date('now') AND stage NOT IN ('WON','SHIPPED','LOST') THEN 1 END) as overdue_actions
        FROM pipeline
        GROUP BY rep
        ORDER BY pipeline_weighted DESC
    """).fetchall()

    # Confidence buckets
    buckets = db.execute("""
        SELECT
            CASE WHEN confidence <= 50 THEN 'unlikely'
                 WHEN confidence <= 89 THEN 'likely'
                 ELSE 'committed' END as bucket,
            COUNT(*) as count,
            SUM(opportunity_gbp) as total_gbp,
            SUM(opportunity_gbp * confidence / 100.0) as weighted_gbp
        FROM pipeline WHERE stage NOT IN ('WON','SHIPPED','LOST')
        GROUP BY bucket
    """).fetchall()

    # Stale deals (no activity in 14+ days, not won/shipped/lost)
    stale = db.execute("""
        SELECT p.id, p.account_name, p.rep, p.stage, p.confidence,
               p.opportunity_gbp, MAX(a.activity_date) as last_activity,
               julianday('now') - julianday(COALESCE(MAX(a.activity_date), p.first_contact_date)) as days_stale
        FROM pipeline p
        LEFT JOIN pipeline_activities a ON a.pipeline_id = p.id
        WHERE p.stage NOT IN ('WON','SHIPPED','LOST')
        GROUP BY p.id
        HAVING days_stale >= 7
        ORDER BY days_stale DESC
    """).fetchall()

    db.close()
    return jsonify({
        'by_stage': [dict(r) for r in by_stage],
        'won': dict(won),
        'shipped': dict(shipped),
        'by_rep': [dict(r) for r in by_rep],
        'confidence_buckets': [dict(r) for r in buckets],
        'stale_deals': [dict(r) for r in stale],
    })


@app.route('/api/forecast', methods=['GET'])
@login_required
def forecast():
    period_type = request.args.get('period', 'MONTH')
    db = get_db()

    # Won deals grouped by period
    if period_type == 'WEEK':
        period_expr = "strftime('%Y-W%W', won_date)"
        won_period_expr = "strftime('%Y-W%W', won_date)"
        close_period_expr = "strftime('%Y-W%W', close_target_date)"
    elif period_type == 'QUARTER':
        period_expr = fy_quarter('close_target_date')
        won_period_expr = fy_quarter('won_date')
        close_period_expr = period_expr
    else:  # MONTH
        period_expr = "strftime('%Y-%m', close_target_date)"
        won_period_expr = "strftime('%Y-%m', won_date)"
        close_period_expr = period_expr

    pipeline_data = db.execute(f"""
        SELECT {close_period_expr} as period_key,
               COUNT(*) as deals,
               SUM(opportunity_gbp) as total_gbp,
               SUM(opportunity_gbp * confidence / 100.0) as weighted_gbp,
               AVG(confidence) as avg_confidence
        FROM pipeline
        WHERE stage NOT IN ('WON','SHIPPED','LOST') AND close_target_date IS NOT NULL
        GROUP BY period_key
        ORDER BY period_key
    """).fetchall()

    won_data = db.execute(f"""
        SELECT {won_period_expr} as period_key,
               COUNT(*) as deals,
               SUM(opportunity_gbp) as total_gbp,
               SUM(CASE WHEN stage='SHIPPED' THEN opportunity_gbp ELSE 0 END) as shipped_gbp
        FROM pipeline
        WHERE stage IN ('WON','SHIPPED') AND won_date IS NOT NULL
        GROUP BY period_key
        ORDER BY period_key
    """).fetchall()

    targets = db.execute(
        "SELECT * FROM budget_targets WHERE period_type=? ORDER BY period_key",
        (period_type,)
    ).fetchall()

    db.close()
    return jsonify({
        'pipeline': [dict(r) for r in pipeline_data],
        'won': [dict(r) for r in won_data],
        'targets': [dict(r) for r in targets],
    })


# ── Potential calculation ─────────────────────────────────────────────────────

BASE_PER_DOOR = {
    'DEPT_STORE':      15000,
    'PREMIUM_FASHION':  8000,
    'OUTDOOR':          6000,
    'ONLINE':          30000,
    'MARINE_CHANDLER':  5000,
    'MARINA':           3000,
    'YACHT_CLUB':       2000,
    'SAILING_SCHOOL':   1500,
    'BOAT_DEALER':      4000,
    'BOAT_BUILDER':     9000,
    'BOAT_BROKER':      3000,
    'CHARTER':          3500,
    'HOSPITALITY':      4000,
    'CORPORATE':        6000,
    'EVENT':            5000,
}
POS_MULT  = {'LUXURY': 2.5, 'PREMIUM': 1.5, 'MID': 1.0, 'VALUE': 0.6}
COMP_BRANDS = {'musto','gill','zhik','helly hansen','rooster','magic marine','slam','guy cotten','north sails'}

def calc_potential(org_id, db):
    """Estimate total addressable HL spend for this account."""
    row = db.execute("""
        SELECT o.outlet_type, o.chain_count, c.positioning, c.turnover_est_gbp,
               op.opportunity_score,
               GROUP_CONCAT(LOWER(bs.brand), '|') as brands
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        LEFT JOIN opportunities op ON op.org_id = o.id
        LEFT JOIN brand_stocking bs ON bs.org_id = o.id
        WHERE o.id = ?
        GROUP BY o.id
    """, (org_id,)).fetchone()
    if not row:
        return None
    outlet  = row['outlet_type'] or 'OTHER'
    chain   = max(1, row['chain_count'] or 1)
    pos     = (row['positioning'] or 'MID').upper()
    score   = row['opportunity_score'] or 50
    brands  = set((row['brands'] or '').split('|'))
    comp_count = len(brands & COMP_BRANDS)

    base      = BASE_PER_DOOR.get(outlet, 2000)
    pos_m     = POS_MULT.get(pos, 1.0)
    brand_m   = 1.0 + comp_count * 0.20   # each competitor brand stocked = +20% headroom
    score_m   = 0.6 + (score / 100) * 0.8  # score scales 0.6–1.4×

    raw = base * chain * pos_m * brand_m * score_m
    return int(round(raw / 1000) * 1000)   # round to nearest £1k


@app.route('/api/accounts/search', methods=['GET'])
@login_required
def search_accounts():
    q = request.args.get('q', '')
    db = get_db()
    rows = db.execute("""
        SELECT o.id, o.name, o.outlet_type, c.positioning, o.chain_count,
               op.opportunity_score, op.score_tier, l.town, l.county
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        LEFT JOIN opportunities op ON op.org_id = o.id
        LEFT JOIN locations l ON l.org_id = o.id AND l.is_primary = 1
        WHERE o.status != 'REJECTED'
        AND o.name LIKE ?
        ORDER BY op.opportunity_score DESC
        LIMIT 20
    """, (f'%{q}%',)).fetchall()
    results = []
    for r in rows:
        d = dict(r)
        d['potential_gbp'] = calc_potential(r['id'], db)
        results.append(d)
    db.close()
    return jsonify(results)


@app.route('/api/accounts/<org_id>', methods=['GET'])
@login_required
def get_account(org_id):
    db = get_db()
    row = db.execute("""
        SELECT o.id, o.name, o.outlet_type, o.chain_count, c.positioning,
               op.opportunity_score, op.score_tier, l.town, l.county
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        LEFT JOIN opportunities op ON op.org_id = o.id
        LEFT JOIN locations l ON l.org_id = o.id AND l.is_primary = 1
        WHERE o.id = ?
    """, (org_id,)).fetchone()
    if not row:
        db.close()
        return jsonify({'error': 'Not found'}), 404
    result = dict(row)
    result['potential_gbp'] = calc_potential(org_id, db)
    db.close()
    return jsonify(result)


@app.route('/api/accounts/<org_id>/potential', methods=['GET'])
@login_required
def get_potential(org_id):
    db = get_db()
    pot = calc_potential(org_id, db)
    db.close()
    return jsonify({'potential_gbp': pot})


@app.route('/api/pipeline/bulk', methods=['POST'])
@login_required
def bulk_create_deals():
    """Create pipeline deals from a list of Atlas org IDs."""
    data = request.json  # {org_ids: [...], rep: '...', stage: '...'}
    org_ids = data.get('org_ids', [])
    rep   = data.get('rep')
    stage = data.get('stage', 'PROSPECT')
    now   = now_iso()
    db    = get_db()
    created = []
    skipped = []

    for org_id in org_ids:
        # Skip if already in pipeline
        existing = db.execute("SELECT id FROM pipeline WHERE org_id=?", (org_id,)).fetchone()
        if existing:
            skipped.append(org_id)
            continue

        org = db.execute("""
            SELECT o.name, o.outlet_type, o.chain_count,
                   c.positioning, op.opportunity_score
            FROM organisations o
            LEFT JOIN commercial c ON c.org_id = o.id
            LEFT JOIN opportunities op ON op.org_id = o.id
            WHERE o.id = ?
        """, (org_id,)).fetchone()
        if not org:
            skipped.append(org_id)
            continue

        pot = calc_potential(org_id, db)
        # Confidence seeded from Atlas score: score 68+ → 20%, 50-67 → 15%, else 10%
        score = org['opportunity_score'] or 0
        conf = 20 if score >= 68 else 15 if score >= 50 else 10

        pid = 'PIPE_' + uuid.uuid4().hex[:8].upper()
        db.execute("""
            INSERT INTO pipeline
                (id, org_id, account_name, account_type, outlet_type, positioning,
                 rep, stage, confidence, potential_gbp,
                 first_contact_date, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            pid, org_id, org['name'], 'NEW', org['outlet_type'],
            org['positioning'], rep, stage, conf, pot,
            date.today().isoformat(), now, now
        ))
        created.append({'id': pid, 'name': org['name'], 'potential_gbp': pot})

    db.commit()
    db.close()
    return jsonify({'created': created, 'skipped_count': len(skipped)}), 201


@app.route('/api/sales-history', methods=['GET'])
@login_required
def sales_history():
    """Return B2B Shopify sales totals grouped by company and financial year."""
    db = get_db()
    company_id = request.args.get('company_id')
    company_name = request.args.get('company_name')
    fy = request.args.get('fy')

    where = []
    params = []
    if company_id:
        where.append("company_id = ?")
        params.append(company_id)
    if company_name:
        where.append("LOWER(company_name) LIKE ?")
        params.append(f"%{company_name.lower()}%")
    if fy:
        where.append("fy = ?")
        params.append(fy)

    clause = ("WHERE " + " AND ".join(where)) if where else ""

    rows = db.execute(f"""
        SELECT company_id, company_name, fy,
               COUNT(*) as order_count,
               ROUND(SUM(amount_gbp), 2) as total_gbp
        FROM sales_history
        {clause}
        GROUP BY company_id, company_name, fy
        ORDER BY company_name, fy
    """, params).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/sales-summary', methods=['GET'])
@login_required
def sales_summary():
    """
    Return per-org sales totals indexed by org_id for the dashboard.
    Uses b2b_accounts.org_id linkage where available, falls back to
    pipeline shopify_id, then company name.
    """
    db = get_db()

    # Aggregate via org_id (set by sync_b2b_accounts.py)
    rows = db.execute("""
        SELECT sh.org_id, sh.company_id, sh.company_name, sh.fy,
               ROUND(SUM(sh.amount_gbp), 2) as total_gbp,
               COUNT(*) as order_count
        FROM sales_history sh
        GROUP BY sh.org_id, sh.company_id, sh.company_name, sh.fy
        ORDER BY sh.company_name, sh.fy
    """).fetchall()

    # org_id -> org.name lookup
    org_names = {r['id']: r['name'] for r in
                 db.execute("SELECT id, name FROM organisations").fetchall()}

    # pipeline shopify_id fallback
    pipe_map = {p['shopify_id'].replace('shopify_', ''): p['account_name']
                for p in db.execute(
                    "SELECT shopify_id, account_name FROM pipeline WHERE shopify_id IS NOT NULL"
                ).fetchall()}

    db.close()

    # Build result: one entry per (org_id or company_id), with by_fy map
    by_key = {}
    for r in rows:
        org_id = r['org_id']
        cid = r['company_id']
        # Choose the best display name and lookup key
        if org_id:
            key = f"org:{org_id}"
            display = org_names.get(org_id, r['company_name'])
        else:
            key = f"co:{cid}"
            display = pipe_map.get(cid, r['company_name'])

        if key not in by_key:
            by_key[key] = {
                'key': key,
                'org_id': org_id,
                'company_id': cid,
                'company_name': r['company_name'],
                'org_name': display,
                'by_fy': {}
            }
        fy_data = by_key[key]['by_fy'].get(r['fy'], {'total_gbp': 0, 'order_count': 0})
        fy_data['total_gbp'] = round(fy_data['total_gbp'] + r['total_gbp'], 2)
        fy_data['order_count'] += r['order_count']
        by_key[key]['by_fy'][r['fy']] = fy_data

    return jsonify(list(by_key.values()))


@app.route('/api/b2b-accounts', methods=['GET'])
@login_required
def b2b_accounts():
    """All Shopify B2B companies with spend, orders and org match."""
    db = get_db()
    rows = db.execute("""
        SELECT b.shopify_company_id, b.name, b.total_spent_gbp,
               b.orders_count, b.country_code, b.city, b.match_score,
               b.org_id, o.name as org_name,
               b.updated_at
        FROM b2b_accounts b
        LEFT JOIN organisations o ON b.org_id = o.id
        ORDER BY b.total_spent_gbp DESC
    """).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/organisations', methods=['POST'])
@login_required
def create_organisation():
    """Create a new organisation record (called when a deal is added for an unknown account)."""
    data = request.json or {}
    name = (data.get('name') or '').strip()
    if not name:
        return jsonify({'error': 'name required'}), 400

    db = get_db()
    # Return existing org if name already matches
    existing = db.execute(
        "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (name,)
    ).fetchone()
    if existing:
        db.close()
        return jsonify({'id': existing['id'], 'existing': True}), 200

    org_id = 'ORG_' + uuid.uuid4().hex[:8].upper()
    now = now_iso()
    db.execute("""
        INSERT INTO organisations
            (id, name, outlet_type, status, data_quality, confidence,
             source_primary, created_at, updated_at)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (
        org_id, name,
        data.get('outlet_type', 'OTHER'),
        'ACTIVE', 'MANUAL', 1.0,
        'MANUAL_ENTRY', now, now
    ))
    db.commit()
    db.close()
    return jsonify({'id': org_id, 'existing': False}), 201


@app.route('/api/organisations/<oid>', methods=['PUT'])
@login_required
def update_organisation(oid):
    data = request.json or {}
    db = get_db()
    existing = db.execute("SELECT id FROM organisations WHERE id=?", (oid,)).fetchone()
    if not existing:
        db.close()
        return jsonify({'error': 'Not found'}), 404
    allowed = ['name','outlet_type','status','is_b2b_customer','country_code','source_primary']
    updates, params = [], []
    for f in allowed:
        if f in data:
            updates.append(f"{f}=?")
            params.append(data[f])
    if not updates:
        db.close()
        return jsonify({'error': 'No valid fields'}), 400
    updates.append("updated_at=?")
    params.append(now_iso())
    params.append(oid)
    db.execute(f"UPDATE organisations SET {', '.join(updates)} WHERE id=?", params)
    db.commit()
    org = db.execute("SELECT id, name, is_b2b_customer FROM organisations WHERE id=?", (oid,)).fetchone()
    db.close()
    return jsonify(dict(org))


@app.route('/api/organisations', methods=['GET'])
@login_required
def list_organisations():
    """Return all organisations with their intel, location, and B2B data.
    Matches the atlas_data.json record schema so the dashboard can use it directly.
    Supports ?country=GB,NO,... and ?source=b2b|intel|all filters."""
    db = get_db()
    country_filter = request.args.get('country', '')
    source_filter = request.args.get('source', 'all')

    where_clauses = ["o.status != 'INACTIVE'"]
    params = []

    if country_filter:
        codes = [c.strip().upper() for c in country_filter.split(',') if c.strip()]
        placeholders = ','.join('?' * len(codes))
        where_clauses.append(f"o.country_code IN ({placeholders})")
        params.extend(codes)

    if source_filter == 'b2b':
        # Customers = has Shopify B2B account OR has a pipeline deal
        where_clauses.append("(o.is_b2b_customer = 1 OR EXISTS (SELECT 1 FROM pipeline p WHERE p.org_id = o.id AND p.stage NOT IN ('LOST')))")
    elif source_filter == 'intel':
        where_clauses.append("(o.is_b2b_customer IS NULL OR o.is_b2b_customer = 0) AND NOT EXISTS (SELECT 1 FROM pipeline p WHERE p.org_id = o.id AND p.stage NOT IN ('LOST'))")

    where_sql = ' AND '.join(where_clauses)

    rows = db.execute(f"""
        SELECT
            o.id, o.name, o.outlet_type, o.chain_count,
            o.country_code, o.is_b2b_customer,
            o.b2b_lifetime_gbp, o.b2b_orders_count,
            o.source_primary, o.source_notes,
            c.positioning, c.turnover_est_gbp, c.employees_est,
            op.opportunity_score, op.score_tier,
            op.fit_technical, op.fit_lifestyle, op.fit_originals,
            op.fit_archive, op.fit_corporate, op.fit_teamwear,
            op.fit_accessories, op.fit_footwear,
            op.recommended_approach, op.opportunity_types,
            l.town, l.county, l.country, l.postcode, l.country_code as loc_country_code,
            dig.website,
            (SELECT p.stage FROM pipeline p WHERE p.org_id = o.id AND p.stage NOT IN ('LOST') ORDER BY p.created_at DESC LIMIT 1) as pipeline_stage,
            GROUP_CONCAT(bs.brand, '|') as brands_raw
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        LEFT JOIN opportunities op ON op.org_id = o.id
        LEFT JOIN locations l ON l.org_id = o.id AND l.is_primary = 1
        LEFT JOIN digital dig ON dig.org_id = o.id
        LEFT JOIN brand_stocking bs ON bs.org_id = o.id
        WHERE {where_sql}
        GROUP BY o.id
        ORDER BY COALESCE(op.opportunity_score, 0) DESC, COALESCE(o.b2b_lifetime_gbp, 0) DESC
    """, params).fetchall()

    records = []
    for r in rows:
        d = dict(r)
        raw = d.pop('brands_raw', None)
        d['brands_stocked'] = [b for b in (raw or '').split('|') if b] if raw else []
        # Resolve country_code from org or location
        cc = d.get('country_code') or d.get('loc_country_code') or ''
        d['country_code'] = cc
        # Normalise country field — always override if non-GB, to fix legacy "England" values
        if cc and cc != 'GB':
            country_names = {
                'GB': 'United Kingdom', 'NO': 'Norway', 'SE': 'Sweden',
                'FI': 'Finland', 'DE': 'Germany', 'NL': 'Netherlands',
                'FR': 'France', 'ES': 'Spain', 'IT': 'Italy', 'HR': 'Croatia',
                'GR': 'Greece', 'PL': 'Poland', 'CH': 'Switzerland',
                'MT': 'Malta', 'IE': 'Republic of Ireland', 'AU': 'Australia',
                'US': 'United States', 'CA': 'Canada', 'JP': 'Japan',
                'NZ': 'New Zealand', 'HK': 'Hong Kong', 'SG': 'Singapore',
                'AE': 'UAE', 'BM': 'Bermuda', 'EE': 'Estonia', 'LT': 'Lithuania',
                'DK': 'Denmark', 'PT': 'Portugal', 'BE': 'Belgium',
                'GG': 'Guernsey', 'JE': 'Jersey', 'IM': 'Isle of Man', 'LR': 'Liberia',
            }
            d['country'] = country_names.get(cc, cc)
        d.pop('loc_country_code', None)
        # Fallback: extract URL from source_notes if digital.website is missing
        if not d.get('website'):
            notes = d.get('source_notes') or ''
            m = re.search(r'([\w-]+\.(com|no|co\.uk|se|dk|fi|nl|fr|de|es|pt|ie|au|ca|net|org)[\w./\-]*)', notes, re.I)
            if m:
                url = m.group(1).rstrip('.')
                if '.' in url and len(url) > 4:
                    d['website'] = 'https://' + url
        records.append(d)

    db.close()
    return jsonify({
        'total': len(records),
        'records': records
    })


SALES_TEAM = [
    'Tommy Entwistle',
    'Lars-Erik Heibek',
    'Karl Zeitz',
    'John den Engelsman',
    'Ross Partridge',
    'Ian Holtedahl-Finlay',
    'Riccardo Colla',
]

@app.route('/api/reps', methods=['GET'])
@login_required
def list_reps():
    return jsonify(SALES_TEAM)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 7890))
    print(f"Project Atlas Sales API running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
