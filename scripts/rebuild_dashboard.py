#!/usr/bin/env python3
"""
Rebuild index.html with restructured navigation:
  Home | Opportunities | [Pipeline:] Deals | Kanban | Forecast | CEO View | Targets

Key changes:
- Home = combined intel overview + pipeline summary
- Opportunities = single table with filter chips + est. opportunity column
- Marine/Originals/Dept/Geography/Brands/RangeFit become filter chips on Opportunities
- Est. opportunity = avg deal value of existing accounts per outlet type
"""
import re, os

DASH = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

with open(os.path.join(DASH, 'index.html')) as f:
    html = f.read()

# ── Extract pieces ────────────────────────────────────────────────────────────
css_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
existing_css = css_match.group(1)

scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
js = scripts[0]

# Extract modal block
main_start = html.index('<div class="main">')
main_end = html.index('</div><!-- /main -->')
main = html[main_start:main_end]
modal_idx = main.find('<div class="modal-overlay"')
modal_html = main[modal_idx:].strip()

# ── Extract pipeline section HTML blocks ──────────────────────────────────────
def get_section(src, section_id):
    tag = f'id="section-{section_id}"'
    start = src.index(tag)
    # Find the matching closing </div> at top level
    # We count div depth
    block_start = src.rfind('<div', 0, start)
    depth = 0
    i = block_start
    while i < len(src):
        if src[i:i+4] == '<div':
            depth += 1
            i += 4
        elif src[i:i+6] == '</div>':
            depth -= 1
            if depth == 0:
                return src[block_start:i+6]
            i += 6
        else:
            i += 1
    return ''

pipeline_section  = get_section(main, 'pipeline')
kanban_section    = get_section(main, 'kanban')
forecast_section  = get_section(main, 'forecast')
ceo_section       = get_section(main, 'ceo')
targets_section   = get_section(main, 'targets')

# Fix section classes to not have "active" (home will be active)
for s in [pipeline_section, kanban_section, forecast_section, ceo_section, targets_section]:
    pass  # We'll rebuild with correct active states below

# ── New CSS additions ─────────────────────────────────────────────────────────
new_css = """
/* ── Restructured nav ── */
.nav { display: flex; align-items: center; gap: 2px; padding: 0 16px; background: var(--navy); border-bottom: 1px solid rgba(255,255,255,0.07); flex-wrap: nowrap; overflow-x: auto; }
.nav-tab { padding: 10px 14px; font-size: 13px; font-weight: 500; color: rgba(255,255,255,0.5); cursor: pointer; border-bottom: 2px solid transparent; white-space: nowrap; transition: color 0.15s; }
.nav-tab:hover { color: rgba(255,255,255,0.8); }
.nav-tab.active { color: #C9A84C; border-bottom-color: #C9A84C; }
.nav-section-label { font-size: 10px; font-weight: 700; letter-spacing: 1.5px; color: rgba(255,255,255,0.25); padding: 0 8px 0 16px; white-space: nowrap; text-transform: uppercase; }
.nav-divider { width: 1px; background: rgba(255,255,255,0.1); height: 20px; margin: 0 8px; flex-shrink: 0; }

/* ── Home page ── */
.home-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
@media (max-width: 900px) { .home-grid { grid-template-columns: 1fr; } }
.home-cta-row { display: flex; gap: 12px; margin-top: 12px; }
.home-cta { flex: 1; padding: 10px 16px; border-radius: 8px; border: 1px solid rgba(201,168,76,0.3); background: rgba(201,168,76,0.05); color: #C9A84C; font-size: 13px; font-weight: 600; cursor: pointer; text-align: center; transition: background 0.15s; }
.home-cta:hover { background: rgba(201,168,76,0.12); }
.stage-funnel { display: flex; flex-direction: column; gap: 6px; }
.stage-row { display: flex; align-items: center; gap: 10px; }
.stage-label { font-size: 11px; color: rgba(255,255,255,0.5); width: 100px; flex-shrink: 0; }
.stage-bar-wrap { flex: 1; height: 20px; background: rgba(255,255,255,0.05); border-radius: 4px; overflow: hidden; }
.stage-bar-fill { height: 100%; border-radius: 4px; display: flex; align-items: center; padding-left: 8px; font-size: 11px; font-weight: 600; color: rgba(255,255,255,0.9); }
.stage-count { font-size: 11px; color: rgba(255,255,255,0.5); width: 80px; text-align: right; }

/* ── Opportunities filter chips ── */
.filter-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; align-items: center; }
.filter-group-label { font-size: 10px; font-weight: 700; letter-spacing: 1px; color: rgba(255,255,255,0.3); text-transform: uppercase; margin-right: 4px; }
.chip-btn { padding: 4px 12px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.15); background: transparent; color: rgba(255,255,255,0.55); font-size: 12px; cursor: pointer; transition: all 0.12s; white-space: nowrap; }
.chip-btn:hover { border-color: rgba(201,168,76,0.4); color: rgba(255,255,255,0.8); }
.chip-btn.active { border-color: #C9A84C; background: rgba(201,168,76,0.12); color: #C9A84C; font-weight: 600; }
.filter-sep { width: 1px; height: 20px; background: rgba(255,255,255,0.1); margin: 0 4px; }
.opp-search-wrap { flex: 1; min-width: 200px; }
.opp-search-wrap input { width: 100%; padding: 6px 12px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12); border-radius: 8px; color: #fff; font-size: 13px; }

/* ── Opportunities table ── */
.est-opp { font-size: 12px; color: #4CAF50; font-weight: 600; }
.est-opp.no-data { color: rgba(255,255,255,0.3); font-weight: 400; }
.brand-overlap-cell { font-size: 11px; }
.range-fit-cell .rf-score { display: inline-block; width: 32px; height: 32px; border-radius: 50%; border: 2px solid; font-size: 11px; font-weight: 700; text-align: center; line-height: 28px; }
.pipeline-status-badge { font-size: 10px; padding: 2px 8px; border-radius: 10px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
.ps-none { color: rgba(255,255,255,0.3); }
.ps-active { background: rgba(201,168,76,0.15); color: #C9A84C; }
.ps-won { background: rgba(76,175,80,0.15); color: #4CAF50; }

/* ── Row drawer ── */
.org-drawer-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.5); z-index: 200; display: none; }
.org-drawer-overlay.open { display: block; }
.org-drawer { position: fixed; top: 0; right: -520px; width: 520px; height: 100vh; background: #0F2038; border-left: 1px solid rgba(255,255,255,0.1); z-index: 201; overflow-y: auto; transition: right 0.25s ease; padding: 24px; }
.org-drawer.open { right: 0; }
.drawer-close { float: right; background: none; border: none; color: rgba(255,255,255,0.4); font-size: 20px; cursor: pointer; padding: 0; }
.drawer-org-name { font-size: 20px; font-weight: 700; color: #fff; margin: 8px 0 4px; }
.drawer-meta { font-size: 13px; color: rgba(255,255,255,0.5); margin-bottom: 16px; }
.drawer-section { margin-bottom: 20px; }
.drawer-section h4 { font-size: 11px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; color: rgba(255,255,255,0.3); margin-bottom: 10px; }
.drawer-kpi-row { display: flex; gap: 12px; margin-bottom: 12px; }
.drawer-kpi { flex: 1; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 10px 12px; }
.drawer-kpi-label { font-size: 10px; color: rgba(255,255,255,0.4); text-transform: uppercase; letter-spacing: 0.5px; }
.drawer-kpi-val { font-size: 18px; font-weight: 700; color: #fff; margin-top: 2px; }
.drawer-kpi-val.green { color: #4CAF50; }
.drawer-kpi-val.gold { color: #C9A84C; }
.drawer-add-btn { width: 100%; padding: 12px; background: #C9A84C; color: #0a1628; font-size: 14px; font-weight: 700; border: none; border-radius: 8px; cursor: pointer; margin-top: 8px; }
.drawer-add-btn:hover { background: #d4b055; }
.brand-list { display: flex; flex-wrap: wrap; gap: 6px; }
.brand-tag { font-size: 11px; padding: 3px 10px; border-radius: 12px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1); color: rgba(255,255,255,0.7); }
.rf-bar-row { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.rf-cat { font-size: 12px; color: rgba(255,255,255,0.6); width: 120px; flex-shrink: 0; }
.rf-bar { flex: 1; height: 6px; background: rgba(255,255,255,0.08); border-radius: 3px; overflow: hidden; }
.rf-bar-fill { height: 100%; border-radius: 3px; background: #C9A84C; }
.rf-val { font-size: 12px; color: rgba(255,255,255,0.5); width: 32px; text-align: right; }
"""

# ── New HTML sections ─────────────────────────────────────────────────────────

home_section = """<div class="atlas-section active" id="section-home">
  <div class="home-grid">
    <div class="chart-card">
      <h3>Distribution Intelligence</h3>
      <div id="home-tier-grid" class="tier-grid"></div>
      <div id="home-type-bars" style="margin-top:16px;"></div>
      <div class="home-cta-row">
        <div class="home-cta" onclick="switchTab('opportunities',document.querySelector('[data-section=opportunities]'))">View all opportunities →</div>
      </div>
    </div>
    <div class="chart-card">
      <h3>Sales Pipeline</h3>
      <div id="home-pipeline-kpis" style="display:flex;gap:10px;margin-bottom:16px;"></div>
      <div id="home-stage-funnel" class="stage-funnel"></div>
      <div id="home-top-deals" style="margin-top:16px;"></div>
      <div class="home-cta-row">
        <div class="home-cta" onclick="switchTab('deals',document.querySelector('[data-section=deals]'))">Open pipeline →</div>
      </div>
    </div>
  </div>
</div>"""

opportunities_section = """<div class="atlas-section" id="section-opportunities">
  <div class="filter-bar" id="opp-filter-bar">
    <div class="opp-search-wrap">
      <input id="opp-search2" placeholder="Search name, town, county…" oninput="renderOpportunities()">
    </div>
    <div class="filter-sep"></div>
    <span class="filter-group-label">Category</span>
    <button class="chip-btn active" data-type="" onclick="setTypeFilter(this)">All</button>
    <button class="chip-btn" data-type="MARINE_CHANDLER" onclick="setTypeFilter(this)">Marine Chandlery</button>
    <button class="chip-btn" data-type="MARINA" onclick="setTypeFilter(this)">Marina</button>
    <button class="chip-btn" data-type="YACHT_CLUB" onclick="setTypeFilter(this)">Yacht Club</button>
    <button class="chip-btn" data-type="PREMIUM_FASHION" onclick="setTypeFilter(this)">Premium Fashion</button>
    <button class="chip-btn" data-type="DEPT_STORE" onclick="setTypeFilter(this)">Dept Stores</button>
    <button class="chip-btn" data-type="OUTDOOR" onclick="setTypeFilter(this)">Outdoor</button>
    <button class="chip-btn" data-type="CHARTER" onclick="setTypeFilter(this)">Charter</button>
    <button class="chip-btn" data-type="BOAT_DEALER" onclick="setTypeFilter(this)">Boat Dealer</button>
    <button class="chip-btn" data-type="SAILING_SCHOOL" onclick="setTypeFilter(this)">Sailing School</button>
    <button class="chip-btn" data-type="ONLINE" onclick="setTypeFilter(this)">Online</button>
    <div class="filter-sep"></div>
    <span class="filter-group-label">Tier</span>
    <button class="chip-btn active" data-tier="" onclick="setTierFilter(this)">All</button>
    <button class="chip-btn" data-tier="TIER_1" onclick="setTierFilter(this)">T1</button>
    <button class="chip-btn" data-tier="TIER_2" onclick="setTierFilter(this)">T2</button>
    <button class="chip-btn" data-tier="TIER_3" onclick="setTierFilter(this)">T3</button>
    <div class="filter-sep"></div>
    <span class="filter-group-label">Region</span>
    <select id="opp-region" onchange="renderOpportunities()" style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);border-radius:8px;color:#fff;font-size:12px;padding:4px 8px;">
      <option value="">All regions</option>
    </select>
  </div>
  <div class="data-table-wrap">
    <table class="data-table" id="opp-table2">
      <thead><tr>
        <th onclick="oppSort('name')" style="cursor:pointer">Organisation ↕</th>
        <th onclick="oppSort('score_tier')" style="cursor:pointer">Tier ↕</th>
        <th>Type</th>
        <th onclick="oppSort('county')" style="cursor:pointer">County ↕</th>
        <th onclick="oppSort('_est_opp')" style="cursor:pointer">Est. Opportunity ↕</th>
        <th>Brand Overlap</th>
        <th onclick="oppSort('range_fit')" style="cursor:pointer">Range Fit ↕</th>
        <th>Pipeline Status</th>
      </tr></thead>
      <tbody id="opp-tbody2"></tbody>
    </table>
  </div>
</div>"""

# ── New JavaScript ────────────────────────────────────────────────────────────
new_js = r"""
// ═══════════════════════════════════════════════════════════════════════════
// RESTRUCTURED NAV + HOME + OPPORTUNITIES
// ═══════════════════════════════════════════════════════════════════════════

// ── Unified switchTab ────────────────────────────────────────────────────────
function switchTab(name, el) {
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.atlas-section').forEach(s => s.classList.remove('active'));
  if (el) el.classList.add('active');
  else {
    const t = document.querySelector(`.nav-tab[data-section="${name}"]`);
    if (t) t.classList.add('active');
  }
  const sec = document.getElementById('section-' + name);
  if (sec) sec.classList.add('active');
  if (name === 'kanban')   renderKanban();
  if (name === 'forecast') { loadForecast(CURRENT_PERIOD); renderConfBuckets(); renderRepSummary(); }
  if (name === 'ceo')      renderCEOView();
  if (name === 'targets')  loadTargets();
  if (name === 'opportunities') renderOpportunities();
  if (name === 'home') renderHome();
}

// ── Est. opportunity: avg deal value per outlet type ────────────────────────
function buildEstOppMap() {
  const typeMap = {};
  DEALS.forEach(d => {
    const type = d.outlet_type || d.type || '';
    if (!type) return;
    if (!typeMap[type]) typeMap[type] = { total: 0, count: 0 };
    const val = d.value_gbp || d.potential_gbp || 0;
    if (val > 0) { typeMap[type].total += val; typeMap[type].count++; }
  });
  const avgMap = {};
  Object.entries(typeMap).forEach(([t, v]) => {
    if (v.count > 0) avgMap[t] = Math.round(v.total / v.count);
  });
  return avgMap;
}

let EST_OPP_MAP = {};

function fmtGbp(n) {
  if (!n) return '—';
  if (n >= 1000000) return '£' + (n/1000000).toFixed(1) + 'm';
  if (n >= 1000) return '£' + Math.round(n/1000) + 'k';
  return '£' + n;
}

// ── Opportunities filter state ───────────────────────────────────────────────
let OPP_TYPE_FILTER = '';
let OPP_TIER_FILTER = '';
let OPP_SORT_KEY = '_est_opp';
let OPP_SORT_DIR = -1;

function setTypeFilter(btn) {
  document.querySelectorAll('[data-type]').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  OPP_TYPE_FILTER = btn.dataset.type;
  renderOpportunities();
}
function setTierFilter(btn) {
  document.querySelectorAll('[data-tier]').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  OPP_TIER_FILTER = btn.dataset.tier;
  renderOpportunities();
}
function oppSort(key) {
  if (OPP_SORT_KEY === key) OPP_SORT_DIR *= -1;
  else { OPP_SORT_KEY = key; OPP_SORT_DIR = -1; }
  renderOpportunities();
}

// Build a map of org_id → pipeline deal info
function buildPipelineStatusMap() {
  const map = {};
  DEALS.forEach(d => {
    const key = (d.org_name || '').toLowerCase().trim();
    if (!map[key] || d.stage === 'WON') map[key] = d.stage;
  });
  return map;
}

function renderOpportunities() {
  if (!ALL_DATA || !ALL_DATA.length) return;
  EST_OPP_MAP = buildEstOppMap();
  const pipeMap = buildPipelineStatusMap();

  const search = (document.getElementById('opp-search2')?.value || '').toLowerCase();
  const region = document.getElementById('opp-region')?.value || '';

  // Populate region dropdown once
  const regionSel = document.getElementById('opp-region');
  if (regionSel && regionSel.options.length <= 1) {
    const regions = [...new Set(ALL_DATA.map(d => d.county).filter(Boolean))].sort();
    regions.forEach(r => {
      const o = document.createElement('option');
      o.value = r; o.textContent = r;
      regionSel.appendChild(o);
    });
  }

  let data = ALL_DATA.filter(d => {
    if (OPP_TYPE_FILTER && d.outlet_type !== OPP_TYPE_FILTER) return false;
    if (OPP_TIER_FILTER && d.score_tier !== OPP_TIER_FILTER) return false;
    if (region && d.county !== region) return false;
    if (search) {
      const hay = [d.name, d.town, d.county, d.outlet_type].join(' ').toLowerCase();
      if (!hay.includes(search)) return false;
    }
    return true;
  });

  // Attach est. opp
  data = data.map(d => ({
    ...d,
    _est_opp: EST_OPP_MAP[d.outlet_type] || 0,
    _pipe_status: pipeMap[(d.name || '').toLowerCase().trim()] || ''
  }));

  // Sort
  data.sort((a, b) => {
    let av = a[OPP_SORT_KEY], bv = b[OPP_SORT_KEY];
    if (typeof av === 'string') av = av.toLowerCase();
    if (typeof bv === 'string') bv = bv.toLowerCase();
    if (av < bv) return OPP_SORT_DIR;
    if (av > bv) return -OPP_SORT_DIR;
    return 0;
  });

  const TIER_COLOR = { TIER_1: '#27AE60', TIER_2: '#F39C12', TIER_3: '#3498DB', TIER_4: '#7F8C8D' };
  const TYPE_LABEL = {
    MARINE_CHANDLER:'Marine Chandlery', MARINA:'Marina', YACHT_CLUB:'Yacht Club',
    PREMIUM_FASHION:'Premium Fashion', DEPT_STORE:'Dept Store', OUTDOOR:'Outdoor',
    CHARTER:'Charter', BOAT_DEALER:'Boat Dealer', BOAT_BROKER:'Boat Broker',
    SAILING_SCHOOL:'Sailing School', ONLINE:'Online', EVENT:'Event',
    HOSPITALITY:'Hospitality', CORPORATE:'Corporate', OTHER:'Other'
  };

  const tbody = document.getElementById('opp-tbody2');
  tbody.innerHTML = data.slice(0, 300).map(d => {
    const tierColor = TIER_COLOR[d.score_tier] || '#999';
    const tierLabel = d.score_tier ? d.score_tier.replace('TIER_','T') : '—';
    const estOpp = d._est_opp;
    const estHtml = estOpp
      ? `<span class="est-opp">${fmtGbp(estOpp)}</span>`
      : `<span class="est-opp no-data">No data</span>`;

    // Brand overlap — top 2 brands
    const brands = d.competitor_brands || [];
    const brandHtml = brands.length
      ? brands.slice(0,2).map(b => `<span class="brand-tag" style="font-size:10px;padding:2px 7px">${b}</span>`).join('')
        + (brands.length > 2 ? `<span class="brand-tag" style="font-size:10px;padding:2px 7px">+${brands.length-2}</span>` : '')
      : '<span style="color:rgba(255,255,255,0.2);font-size:11px">—</span>';

    // Range fit score
    const rf = d.range_fit || d.range_fit_score || 0;
    const rfColor = rf >= 70 ? '#27AE60' : rf >= 50 ? '#F39C12' : rf >= 30 ? '#3498DB' : '#666';
    const rfHtml = rf
      ? `<span style="display:inline-block;width:28px;height:28px;border-radius:50%;border:2px solid ${rfColor};font-size:10px;font-weight:700;text-align:center;line-height:24px;color:${rfColor}">${rf}</span>`
      : '<span style="color:rgba(255,255,255,0.2);font-size:11px">—</span>';

    // Pipeline status
    const ps = d._pipe_status;
    let psHtml = '<span class="ps-none">—</span>';
    if (ps === 'WON') psHtml = '<span class="pipeline-status-badge ps-won">Won</span>';
    else if (ps) psHtml = `<span class="pipeline-status-badge ps-active">${ps.toLowerCase()}</span>`;

    return `<tr onclick="openOrgDrawer(${JSON.stringify(d.id || d.name)})" style="cursor:pointer">
      <td style="font-weight:600">${d.name}</td>
      <td><span style="color:${tierColor};font-weight:700;font-size:12px">${tierLabel}</span></td>
      <td style="font-size:12px;color:rgba(255,255,255,0.6)">${TYPE_LABEL[d.outlet_type]||d.outlet_type||'—'}</td>
      <td style="font-size:12px;color:rgba(255,255,255,0.6)">${d.county||'—'}</td>
      <td>${estHtml}</td>
      <td><div class="brand-list">${brandHtml}</div></td>
      <td>${rfHtml}</td>
      <td>${psHtml}</td>
    </tr>`;
  }).join('');

  // Update count
  const hdr = document.querySelector('#section-opportunities .filter-bar');
  const existing = document.getElementById('opp-result-count');
  if (existing) existing.remove();
  const countEl = document.createElement('span');
  countEl.id = 'opp-result-count';
  countEl.style.cssText = 'font-size:12px;color:rgba(255,255,255,0.35);margin-left:auto;flex-shrink:0;';
  countEl.textContent = `${data.length} orgs`;
  if (hdr) hdr.appendChild(countEl);
}

// ── Org drawer ───────────────────────────────────────────────────────────────
function openOrgDrawer(idOrName) {
  const d = ALL_DATA.find(x => x.id === idOrName || x.name === idOrName);
  if (!d) return;
  EST_OPP_MAP = buildEstOppMap();
  const pipeMap = buildPipelineStatusMap();
  const ps = pipeMap[(d.name || '').toLowerCase().trim()];
  const estOpp = EST_OPP_MAP[d.outlet_type] || 0;

  const TYPE_LABEL = {
    MARINE_CHANDLER:'Marine Chandlery', MARINA:'Marina', YACHT_CLUB:'Yacht Club',
    PREMIUM_FASHION:'Premium Fashion', DEPT_STORE:'Dept Store', OUTDOOR:'Outdoor',
    CHARTER:'Charter', BOAT_DEALER:'Boat Dealer', BOAT_BROKER:'Boat Broker',
    SAILING_SCHOOL:'Sailing School', ONLINE:'Online', EVENT:'Event',
    HOSPITALITY:'Hospitality', CORPORATE:'Corporate', OTHER:'Other'
  };
  const TIER_COLOR = { TIER_1:'#27AE60', TIER_2:'#F39C12', TIER_3:'#3498DB', TIER_4:'#7F8C8D' };

  const brands = d.competitor_brands || [];
  const rfCategories = d.range_fit_breakdown || {};

  let rfHtml = '';
  if (Object.keys(rfCategories).length) {
    rfHtml = Object.entries(rfCategories).map(([cat, val]) =>
      `<div class="rf-bar-row">
        <span class="rf-cat">${cat}</span>
        <div class="rf-bar"><div class="rf-bar-fill" style="width:${val}%"></div></div>
        <span class="rf-val">${val}%</span>
      </div>`
    ).join('');
  } else if (d.range_fit || d.range_fit_score) {
    const rf = d.range_fit || d.range_fit_score;
    rfHtml = `<div class="rf-bar-row"><span class="rf-cat">Overall</span><div class="rf-bar"><div class="rf-bar-fill" style="width:${rf}%"></div></div><span class="rf-val">${rf}%</span></div>`;
  } else {
    rfHtml = '<span style="color:rgba(255,255,255,0.3);font-size:12px">No range fit data</span>';
  }

  const tierColor = TIER_COLOR[d.score_tier] || '#999';
  const alreadyInPipeline = !!ps;

  document.getElementById('org-drawer-body').innerHTML = `
    <button class="drawer-close" onclick="closeOrgDrawer()">✕</button>
    <div style="margin-top:4px">
      <span style="font-size:11px;font-weight:700;color:${tierColor}">${(d.score_tier||'').replace('TIER_','TIER ')}</span>
      ${d.opportunity_score ? `<span style="font-size:11px;color:rgba(255,255,255,0.3);margin-left:8px">Score ${d.opportunity_score}</span>` : ''}
    </div>
    <div class="drawer-org-name">${d.name}</div>
    <div class="drawer-meta">${TYPE_LABEL[d.outlet_type]||d.outlet_type||''} · ${d.town||''}, ${d.county||''}</div>

    <div class="drawer-kpi-row">
      <div class="drawer-kpi">
        <div class="drawer-kpi-label">Est. Opportunity</div>
        <div class="drawer-kpi-val green">${estOpp ? fmtGbp(estOpp) : '—'}</div>
        ${estOpp ? '<div style="font-size:10px;color:rgba(255,255,255,0.3);margin-top:2px">avg of similar accounts</div>' : ''}
      </div>
      <div class="drawer-kpi">
        <div class="drawer-kpi-label">Range Fit</div>
        <div class="drawer-kpi-val gold">${d.range_fit || d.range_fit_score ? (d.range_fit || d.range_fit_score) + '%' : '—'}</div>
      </div>
      <div class="drawer-kpi">
        <div class="drawer-kpi-label">Pipeline</div>
        <div class="drawer-kpi-val" style="${ps ? 'color:#C9A84C' : 'color:rgba(255,255,255,0.3)'}">${ps || 'None'}</div>
      </div>
    </div>

    <div class="drawer-section">
      <h4>Brand Overlap</h4>
      ${brands.length
        ? `<div class="brand-list">${brands.map(b => `<span class="brand-tag">${b}</span>`).join('')}</div>`
        : '<span style="color:rgba(255,255,255,0.3);font-size:12px">No brand data</span>'}
    </div>

    <div class="drawer-section">
      <h4>Range Fit</h4>
      ${rfHtml}
    </div>

    ${d.website ? `<div class="drawer-section"><h4>Website</h4><a href="${d.website}" target="_blank" style="color:#C9A84C;font-size:13px">${d.website}</a></div>` : ''}

    ${!alreadyInPipeline
      ? `<button class="drawer-add-btn" onclick="closeOrgDrawer(); openDealModal(null, '${d.name}', '${d.name}')">+ Add to Pipeline</button>`
      : `<div style="text-align:center;padding:12px;font-size:13px;color:#4CAF50">✓ Already in pipeline (${ps})</div>`}
  `;
  document.getElementById('org-drawer').classList.add('open');
  document.getElementById('org-drawer-overlay').classList.add('open');
}

function closeOrgDrawer() {
  document.getElementById('org-drawer').classList.remove('open');
  document.getElementById('org-drawer-overlay').classList.remove('open');
}

// ── Home page ────────────────────────────────────────────────────────────────
function renderHome() {
  renderHomeTiers();
  renderHomeFunnel();
}

function renderHomeTiers() {
  const TIER_COLOR = { TIER_1:'#27AE60', TIER_2:'#F39C12', TIER_3:'#3498DB', TIER_4:'#7F8C8D' };
  const tiers = { TIER_1:0, TIER_2:0, TIER_3:0, TIER_4:0 };
  ALL_DATA.forEach(d => { if (d.score_tier) tiers[d.score_tier]++; });

  const grid = document.getElementById('home-tier-grid');
  if (!grid) return;
  grid.innerHTML = Object.entries(tiers).map(([t, n]) =>
    `<div class="tier-box"><div class="tier-number" style="color:${TIER_COLOR[t]}">${n}</div><div class="tier-label">${t.replace('_',' ')}</div><div class="tier-sub">${t==='TIER_1'?'Immediate priority':t==='TIER_2'?'Secondary targets':t==='TIER_3'?'Watch list':'Low priority'}</div></div>`
  ).join('');

  // Top 5 outlet types bar
  const typeCounts = {};
  ALL_DATA.forEach(d => { if (d.outlet_type) typeCounts[d.outlet_type] = (typeCounts[d.outlet_type]||0)+1; });
  const sorted = Object.entries(typeCounts).sort((a,b)=>b[1]-a[1]).slice(0,5);
  const max = sorted[0]?.[1] || 1;
  const TYPE_LABEL = {MARINE_CHANDLER:'Marine Chandlery',MARINA:'Marina',YACHT_CLUB:'Yacht Club',PREMIUM_FASHION:'Premium Fashion',DEPT_STORE:'Dept Store',OUTDOOR:'Outdoor',CHARTER:'Charter'};
  const barsEl = document.getElementById('home-type-bars');
  if (barsEl) barsEl.innerHTML = sorted.map(([t,n]) => {
    const pct = Math.round(n/max*100);
    return `<div style="display:flex;align-items:center;gap:8px;margin-bottom:5px">
      <div style="font-size:11px;color:rgba(255,255,255,0.5);width:130px;flex-shrink:0">${TYPE_LABEL[t]||t}</div>
      <div style="flex:1;height:12px;background:rgba(255,255,255,0.06);border-radius:3px;overflow:hidden">
        <div style="width:${pct}%;height:100%;background:#3498DB;border-radius:3px"></div>
      </div>
      <div style="font-size:11px;color:rgba(255,255,255,0.4);width:24px;text-align:right">${n}</div>
    </div>`;
  }).join('');
}

function renderHomeFunnel() {
  const STAGE_COLOR = {
    PROSPECT:'#3498DB', CONTACT:'#9B59B6', PROPOSAL:'#F39C12',
    NEGOTIATION:'#E67E22', WON:'#27AE60', LOST:'#E74C3C'
  };
  const stages = {};
  let totalVal = 0;
  DEALS.forEach(d => {
    if (!stages[d.stage]) stages[d.stage] = { count:0, value:0 };
    stages[d.stage].count++;
    stages[d.stage].value += d.value_gbp || d.potential_gbp || 0;
    if (d.stage !== 'WON' && d.stage !== 'LOST') totalVal += d.value_gbp || d.potential_gbp || 0;
  });

  // Pipeline KPIs
  const kpiEl = document.getElementById('home-pipeline-kpis');
  if (kpiEl) {
    const won = stages['WON'] || { count:0, value:0 };
    kpiEl.innerHTML = [
      { label:'Pipeline', val: fmtGbp(totalVal) },
      { label:'Won FY', val: fmtGbp(won.value) },
      { label:'Deals', val: DEALS.filter(d=>d.stage!=='WON'&&d.stage!=='LOST').length },
    ].map(k => `<div style="flex:1;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:8px;padding:10px 12px">
      <div style="font-size:10px;color:rgba(255,255,255,0.4);text-transform:uppercase;letter-spacing:0.5px">${k.label}</div>
      <div style="font-size:18px;font-weight:700;color:#C9A84C;margin-top:2px">${k.val}</div>
    </div>`).join('');
  }

  // Stage funnel
  const ORDER = ['NEGOTIATION','PROPOSAL','PROSPECT','CONTACT','WON','LOST'];
  const funnelEl = document.getElementById('home-stage-funnel');
  if (funnelEl) {
    const maxCount = Math.max(...Object.values(stages).map(s=>s.count), 1);
    funnelEl.innerHTML = ORDER.filter(s => stages[s]).map(s => {
      const { count, value } = stages[s];
      const pct = Math.round(count/maxCount*100);
      const color = STAGE_COLOR[s] || '#888';
      return `<div class="stage-row">
        <span class="stage-label">${s.charAt(0)+s.slice(1).toLowerCase()}</span>
        <div class="stage-bar-wrap">
          <div class="stage-bar-fill" style="width:${pct}%;background:${color}">
            <span style="font-size:10px;color:rgba(255,255,255,0.8)">${count}</span>
          </div>
        </div>
        <span class="stage-count">${fmtGbp(value)}</span>
      </div>`;
    }).join('');
  }

  // Top 5 active deals
  const topDealsEl = document.getElementById('home-top-deals');
  if (topDealsEl) {
    const active = DEALS.filter(d=>d.stage!=='WON'&&d.stage!=='LOST')
      .sort((a,b)=>(b.value_gbp||b.potential_gbp||0)-(a.value_gbp||a.potential_gbp||0))
      .slice(0,5);
    if (active.length) {
      topDealsEl.innerHTML = `<div style="font-size:10px;font-weight:700;letter-spacing:1px;color:rgba(255,255,255,0.3);text-transform:uppercase;margin-bottom:8px">Top opportunities</div>` +
        active.map(d => `<div style="display:flex;justify-content:space-between;align-items:center;padding:6px 0;border-bottom:1px solid rgba(255,255,255,0.04)">
          <span style="font-size:12px;color:rgba(255,255,255,0.75)">${d.org_name||d.name||'—'}</span>
          <span style="font-size:12px;font-weight:700;color:#C9A84C">${fmtGbp(d.value_gbp||d.potential_gbp)}</span>
        </div>`).join('');
    }
  }
}

// ── Override initAll to include home render ──────────────────────────────────
async function initAll() {
  initIntelligence();
  await Promise.all([loadDeals(), loadSummary(), loadReps()]);
  updateConfDisplay();
  loadForecast('MONTH');
  document.getElementById('a-date').value = new Date().toISOString().split('T')[0];
  checkUrlParams();
  renderHome();
}
"""

# ── Build the new unified nav ─────────────────────────────────────────────────
new_nav = """
<div class="header">
  <div class="logo">HENRI<br>LLOYD</div>
  <div class="header-title">Project Atlas</div>
  <div class="header-pills">
    <div class="pill">Orgs <span class="num" id="stat-total">—</span></div>
    <div class="pill">T1 <span class="num" id="stat-t1">—</span></div>
    <div class="pill">Pipeline <span class="num" id="hdr-pipeline">—</span></div>
    <div class="pill">Weighted <span class="num" id="hdr-weighted">—</span></div>
    <div class="pill">Won FY <span class="num" id="hdr-won">—</span></div>
  </div>
  <button class="btn btn-primary" onclick="openDealModal()">+ New Deal</button>
</div>
<div class="nav" id="main-nav">
  <div class="nav-tab active" data-section="home" onclick="switchTab('home',this)">Home</div>
  <div class="nav-tab" data-section="opportunities" onclick="switchTab('opportunities',this)">Opportunities</div>
  <div class="nav-divider"></div>
  <span class="nav-section-label">Pipeline</span>
  <div class="nav-tab" data-section="deals" onclick="switchTab('deals',this)">Deals</div>
  <div class="nav-tab" data-section="kanban" onclick="switchTab('kanban',this)">Kanban</div>
  <div class="nav-tab" data-section="forecast" onclick="switchTab('forecast',this)">Forecast</div>
  <div class="nav-tab" data-section="ceo" onclick="switchTab('ceo',this)">CEO View</div>
  <div class="nav-tab" data-section="targets" onclick="switchTab('targets',this)">Targets</div>
</div>
"""

# ── Fix pipeline section IDs (pipeline → deals) ───────────────────────────────
# The existing pipeline section is id="section-pipeline", nav calls it "deals"
pipeline_fixed = pipeline_section.replace('id="section-pipeline"', 'id="section-deals"', 1)
pipeline_fixed = pipeline_fixed.replace('class="atlas-section active"', 'class="atlas-section"', 1)
pipeline_fixed = pipeline_fixed.replace('class="atlas-section"', 'class="atlas-section"', 1)

# Remove active from other sections
kanban_f   = kanban_section.replace('class="atlas-section active"', 'class="atlas-section"')
forecast_f = forecast_section.replace('class="atlas-section active"', 'class="atlas-section"')
ceo_f      = ceo_section.replace('class="atlas-section active"', 'class="atlas-section"')
targets_f  = targets_section.replace('class="atlas-section active"', 'class="atlas-section"')

# ── Compose final HTML ────────────────────────────────────────────────────────
out_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Project Atlas — Henri Lloyd</title>
<style>
{existing_css}
{new_css}
  .main {{ padding: 24px; max-width: 1600px; margin: 0 auto; }}
</style>
</head>
<body>

{new_nav}

<!-- Org drawer -->
<div class="org-drawer-overlay" id="org-drawer-overlay" onclick="closeOrgDrawer()"></div>
<div class="org-drawer" id="org-drawer">
  <div id="org-drawer-body"></div>
</div>

<div class="main">

{home_section}

{opportunities_section}

<!-- PIPELINE SECTIONS -->
{pipeline_fixed}

{kanban_f}

{forecast_f}

{ceo_f}

{targets_f}

{modal_html}

</div><!-- /main -->

<script>
{js}

{new_js}

// Boot
document.addEventListener('DOMContentLoaded', initAll);
</script>
</body>
</html>"""

out_path = os.path.join(DASH, 'index.html')
with open(out_path, 'w') as f:
    f.write(out_html)

print(f"✓ Written: {out_path} ({len(out_html):,} chars)")

# Verify sections
import re
sections = re.findall(r'id="section-([^"]+)"', out_html)
print(f"Sections: {sections}")
scripts_check = re.findall(r'<script[^>]*>', out_html)
print(f"Script tags: {len(scripts_check)}")
EOF