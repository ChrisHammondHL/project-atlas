#!/usr/bin/env python3
"""
Merge index.html (intelligence) and sales.html (pipeline) into one unified index.html.
Run: python3 merge_dashboard.py
"""
import re, os

DASH = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

with open(os.path.join(DASH, 'index.html')) as f:
    intel = f.read()
with open(os.path.join(DASH, 'sales.html')) as f:
    sales = f.read()

# ── helpers ──────────────────────────────────────────────────────────────────
def between(src, start_marker, end_marker):
    s = src.index(start_marker) + len(start_marker)
    e = src.index(end_marker, s)
    return src[s:e]

def style_block(src):
    return between(src, '<style>', '</style>')

def script_block(src):
    return between(src, '<script>', '</script>')

def extract_sections(src, section_class, id_prefix):
    """Extract all div blocks with class containing section_class, renaming ids."""
    # Find the <div class="main"> block
    main_start = src.index('<div class="main">')
    main_end   = src.rindex('</div><!-- /main -->')
    main_content = src[main_start + len('<div class="main">'):main_end]
    # Rename class and ids
    main_content = main_content.replace(f'class="{section_class} active"', 'class="atlas-section active"')
    main_content = main_content.replace(f'class="{section_class}"', 'class="atlas-section"')
    main_content = re.sub(rf'id="{id_prefix}', 'id="section-', main_content)
    return main_content.strip()

def extract_pipeline_sections(src):
    """Extract pipeline tab content from sales.html."""
    # Get content inside <div class="main">
    main_start = src.index('<div class="main">')
    main_end   = src.rindex('</div><!-- /main -->')
    content = src[main_start + len('<div class="main">'):main_end]
    # Rename tab-content → atlas-section, tab-* ids → section-*
    content = content.replace('class="tab-content active"', 'class="atlas-section"')
    content = content.replace('class="tab-content"', 'class="atlas-section"')
    content = re.sub(r'id="tab-', 'id="section-', content)
    return content.strip()

# ── Extract pieces ────────────────────────────────────────────────────────────
intel_css    = style_block(intel)
sales_css    = style_block(sales)
intel_js     = script_block(intel)
sales_js     = script_block(sales)

# Extract only the panel sections (skipping header/nav)
intel_body = extract_sections(intel, 'panel', 'panel-')
sales_body = extract_pipeline_sections(sales)
# Extract deal modal from sales
modal_start = sales.index('<!-- ═══')
modal_end   = sales.index('<!-- /main -->')
modal_html  = between(sales, '<!-- ════════════════════════════════════════════════════════════════════════ -->\n<!-- DEAL MODAL', '</div>\n\n<script>')
# simpler: grab everything after </div><!-- /main --> up to <script>
after_main  = sales[sales.index('</div><!-- /main -->') + len('</div><!-- /main -->'):]
modal_html  = between(after_main, '', '<script>').strip()

# Fix singleAddToPipeline to switch tab instead of opening sales.html
sales_js = sales_js.replace(
    "window.open(`/sales.html?org=${encodeURIComponent(orgId)}`, '_blank');",
    "switchTab('pipeline', document.querySelector('.nav-tab[data-section=\"pipeline\"]')); setTimeout(()=>openDealModal(null, orgId, name), 50);"
)

# Fix showToast link to pipeline tab
intel_js = intel_js.replace(
    "link.href = '/sales.html';",
    "link.href = '#';"
).replace(
    "link.target = '_blank';",
    "link.onclick = (e) => { e.preventDefault(); switchTab('pipeline', document.querySelector('[data-section=pipeline]')); };"
)
intel_js = intel_js.replace(
    "link.textContent = 'View pipeline →';",
    "link.textContent = 'View pipeline →';"
)

# Fix sales checkUrlParams to not redirect to /sales.html
sales_js = sales_js.replace(
    "window.history.replaceState({}, '', '/sales.html');",
    "window.history.replaceState({}, '', '/index.html');"
)

# ── Intel JS: rename init() → initIntelligence() ─────────────────────────────
intel_js = re.sub(r'\bfunction init\(\)', 'function initIntelligence()', intel_js)
intel_js = re.sub(r'(?<!["\'])(?<!\.)(?<!\w)\binit\(\)(?!\w)', 'initIntelligence()', intel_js)
# loadData calls init() at the end:
intel_js = intel_js.replace('initIntelligence();\n}\n\n// ─', 'initIntelligence();\n}\n\n// ─')

# Intel nav JS: replace data-panel panel- references
intel_js = re.sub(r"'panel-' \+ tab\.dataset\.panel", "'section-' + tab.dataset.section", intel_js)
intel_js = re.sub(r"tab\.dataset\.panel", "tab.dataset.section", intel_js)

# ── Sales JS: rename init() → initPipeline() ─────────────────────────────────
sales_js = re.sub(r'\bfunction init\(\)', 'function initPipeline()', sales_js)
# Replace bare init() call at the bottom
sales_js = re.sub(r'\binit\(\)\.then', 'initPipeline().then', sales_js)

# Remove intel inline nav handler (we have a unified switchTab)
intel_js = re.sub(
    r'// ─+\n// NAV\n// ─+\ndocument\.querySelectorAll.*?}\);',
    '',
    intel_js,
    flags=re.DOTALL
)

# ── CSS: add variable aliases so intel CSS works with sales vars ──────────────
alias_css = """
  /* ── Variable aliases (intel ↔ pipeline) ── */
  --hl-navy:    var(--navy);
  --hl-mid:     var(--navy2);
  --hl-accent:  var(--gold);
  --hl-gold:    var(--gold2);
  --hl-red:     var(--red);
  --hl-green:   var(--green);
  --hl-border:  #2A4060;
  --text-main:  var(--text);
  --text-muted: #94a3b8;
  --tier1:      #27AE60;
  --tier2:      #F39C12;
  --tier3:      #3498DB;
  --tier4:      #7F8C8D;
  --card-bg:    #162447;
  --input-bg:   rgba(255,255,255,0.06);
"""

# Inject alias into sales :root block
sales_css = sales_css.replace(
    '--input-bg: rgba(255,255,255,0.06);',
    '--input-bg: rgba(255,255,255,0.06);' + alias_css
)

# Atlas-section display control (replaces both .panel and .tab-content)
section_css = """
  .atlas-section { display: none; }
  .atlas-section.active { display: block; }
"""

# ── Build unified nav ─────────────────────────────────────────────────────────
unified_nav = """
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
  <span class="nav-section-label">Intelligence</span>
  <div class="nav-tab active" data-section="overview" onclick="switchTab('overview',this)">Overview</div>
  <div class="nav-tab" data-section="opportunities" onclick="switchTab('opportunities',this)">All Opportunities</div>
  <div class="nav-tab" data-section="marine" onclick="switchTab('marine',this)">Marine</div>
  <div class="nav-tab" data-section="originals" onclick="switchTab('originals',this)">Originals</div>
  <div class="nav-tab" data-section="dept" onclick="switchTab('dept',this)">Dept Stores</div>
  <div class="nav-tab" data-section="geography" onclick="switchTab('geography',this)">Geography</div>
  <div class="nav-tab" data-section="brands" onclick="switchTab('brands',this)">Brand Overlap</div>
  <div class="nav-tab" data-section="rangefit" onclick="switchTab('rangefit',this)">Range Fit</div>
  <div class="nav-divider"></div>
  <span class="nav-section-label">Pipeline</span>
  <div class="nav-tab" data-section="pipeline" onclick="switchTab('pipeline',this)">Pipeline</div>
  <div class="nav-tab" data-section="kanban" onclick="switchTab('kanban',this)">Kanban</div>
  <div class="nav-tab" data-section="forecast" onclick="switchTab('forecast',this)">Forecast</div>
  <div class="nav-tab" data-section="ceo" onclick="switchTab('ceo',this)">CEO View</div>
  <div class="nav-tab" data-section="targets" onclick="switchTab('targets',this)">Targets</div>
</div>
"""

nav_css = """
  .nav-section-label {
    font-size: 9px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase;
    color: var(--text-muted); padding: 0 8px; align-self: center; opacity: 0.7; flex-shrink: 0;
  }
  .nav-divider {
    width: 1px; background: var(--border); margin: 8px 6px; flex-shrink: 0;
  }
"""

# Unified switchTab JS (replaces both intel nav handler and sales switchTab)
unified_js = """
// ── Unified tab switching ────────────────────────────────────────────────────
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
  // Lazy render pipeline sub-views
  if (name === 'kanban')   renderKanban();
  if (name === 'forecast') { loadForecast(CURRENT_PERIOD); renderConfBuckets(); renderRepSummary(); }
  if (name === 'ceo')      renderCEOView();
  if (name === 'targets')  loadTargets();
}

// ── Combined init ────────────────────────────────────────────────────────────
async function initAll() {
  initIntelligence();
  await Promise.all([loadDeals(), loadSummary(), loadReps()]);
  updateConfDisplay();
  loadForecast('MONTH');
  document.getElementById('a-date').value = new Date().toISOString().split('T')[0];
  checkUrlParams();
}

// Updated openDealModal to accept optional orgId/name for pre-fill
const _origOpenDealModal = openDealModal;
"""

# ── Compose the full file ────────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Project Atlas — Henri Lloyd</title>
<style>
{sales_css}

{intel_css}

{section_css}

{nav_css}

  .main {{ padding: 24px; max-width: 1600px; margin: 0 auto; }}
</style>
</head>
<body>

{unified_nav}

<div class="main">

<!-- INTELLIGENCE SECTIONS -->
{intel_body}

<!-- PIPELINE SECTIONS -->
{sales_body}

</div><!-- /main -->

{modal_html}

<script>
{sales_js}

/* ─────────────────────────────────────────────────────────────────
   INTELLIGENCE JS
───────────────────────────────────────────────────────────────── */
{intel_js}

{unified_js}

// Boot
document.addEventListener('DOMContentLoaded', initAll);
</script>
</body>
</html>"""

out = os.path.join(DASH, 'index.html')
with open(out, 'w') as f:
    f.write(html)

print(f"✓ Written: {out} ({len(html):,} chars)")

# Make sales.html a redirect
redirect = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<meta http-equiv="refresh" content="0;url=index.html">
<title>Redirecting…</title>
</head><body></body></html>'''
with open(os.path.join(DASH, 'sales.html'), 'w') as f:
    f.write(redirect)
print("✓ sales.html → redirect to index.html")
