#!/usr/bin/env python3
"""
Code Frontend Generator
Generates actual frontend code files with template support
"""

import sys
from pathlib import Path

class FrontendCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.templates_dir = Path(__file__).parent.parent / "templates"

    def _load_token_vars(self) -> str:
        """Impeccable: load design.tokens.css if available, else return empty string."""
        css_file = self.feature_dir / "design.tokens.css"
        if css_file.exists():
            return css_file.read_text(encoding='utf-8', errors='replace')
        return ""

    def _write_atomic_components(self, frontend_dir: Path, token_vars: str) -> int:
        """Impeccable Typography: atomic components use rem units, semantic token names,
        vertical rhythm (line-height as spacing base), font-display:swap loading."""
        comp_dir = frontend_dir / "components"
        comp_dir.mkdir(exist_ok=True)

        # Semantic token names (--text-body not --font-size-body)
        # rem units throughout — never px for font sizes (respects user browser settings)
        primary  = "var(--color-primary, #2563eb)"
        bg       = "var(--color-background, #fafaf9)"
        text     = "var(--color-text, #18181b)"
        surface  = "var(--color-surface, #f4f4f2)"
        error    = "var(--color-error, #dc2626)"
        sp_sm    = "var(--space-sm, 0.5rem)"   # 8px at 16px base
        sp_md    = "var(--space-md, 1rem)"     # 16px — 1x rhythm unit
        sp_lg    = "var(--space-lg, 1.5rem)"   # 24px — vertical rhythm base (16px * 1.5 lh)
        sp_xl    = "var(--space-xl, 2rem)"     # 32px — 2x rhythm unit
        radius   = "var(--border-radius-md, 0.5rem)"
        shadow   = "var(--shadow-md, 0 4px 6px -1px rgba(0,0,0,0.1))"
        # Semantic font tokens
        font     = "var(--text-body-font, 'Outfit', 'Helvetica Neue', sans-serif)"
        size_base = "var(--text-base, 1rem)"       # 16px — WCAG minimum
        size_sm   = "var(--text-sm, 0.875rem)"     # 14px — secondary UI
        size_xs   = "var(--text-xs, 0.75rem)"      # 12px — captions only
        lh_normal = "var(--text-lh-normal, 1.5)"   # vertical rhythm base
        lh_tight  = "var(--text-lh-tight, 1.25)"

        # Button.jsx
        button_jsx = f'''import React from 'react';
import './Button.css';

export function Button({{ children, variant = 'primary', onClick, disabled }}) {{
  return (
    <button
      className={{`btn btn--${{variant}}`}}
      onClick={{onClick}}
      disabled={{disabled}}
    >
      {{children}}
    </button>
  );
}}
'''
        # min-height 44px for touch targets (WCAG 2.5.5)
        button_css = f'''.btn {{
  font-family: {font};
  font-size: {size_base};
  line-height: {lh_tight};
  padding: {sp_sm} {sp_md};
  min-height: 2.75rem;
  border-radius: {radius};
  border: none;
  cursor: pointer;
  font-kerning: normal;
  transition: opacity 150ms ease-out;
}}
/* Impeccable: 8 interactive states */
.btn:hover:not(:disabled) {{ opacity: 0.88; }}
.btn:active:not(:disabled) {{ opacity: 0.75; transform: translateY(1px); }}
.btn:disabled {{ opacity: 0.4; cursor: not-allowed; pointer-events: none; }}
/* focus: hide ring for mouse, show for keyboard (Impeccable: never outline:none without replacement) */
.btn:focus {{ outline: none; }}
.btn:focus-visible {{
  outline: 2px solid {primary};
  outline-offset: 2px;
}}
.btn--primary {{ background: {primary}; color: #fff; }}
.btn--secondary {{ background: {surface}; color: {text}; }}
.btn--danger {{ background: {error}; color: #fff; }}
.btn--ghost {{ background: transparent; color: {primary}; border: 1px solid {primary}; }}
.btn[aria-busy="true"] {{ opacity: 0.7; cursor: wait; }}
'''

        # Card.jsx
        card_jsx = f'''import React from 'react';
import './Card.css';

export function Card({{ children, title }}) {{
  return (
    <div className="card">
      {{title && <div className="card__title">{{title}}</div>}}
      <div className="card__body">{{children}}</div>
    </div>
  );
}}
'''
        card_css = f'''.card {{
  background: {bg};
  border-radius: {radius};
  box-shadow: {shadow};
  padding: {sp_lg};
  font-family: {font};
}}
.card__title {{
  font-size: {size_base};
  font-weight: 600;
  line-height: {lh_tight};
  color: {text};
  margin-bottom: {sp_sm};
}}
.card__body {{
  color: {text};
  font-size: {size_sm};
  line-height: {lh_normal};
  max-width: 65ch;
}}
'''

        # Input.jsx
        input_jsx = f'''import React from 'react';
import './Input.css';

export function Input({{ label, value, onChange, placeholder, type = 'text', error, id }}) {{
  const fieldId = id || label?.toLowerCase().replace(/\\s+/g, '-');
  const errorId = fieldId ? `${{fieldId}}-error` : undefined;
  return (
    <div className="input-group">
      {{label && <label className="input-group__label" htmlFor={{fieldId}}>{{label}}</label>}}
      <input
        id={{fieldId}}
        className="input-group__field"
        type={{type}}
        value={{value}}
        onChange={{onChange}}
        placeholder={{placeholder}}
        aria-invalid={{error ? 'true' : undefined}}
        aria-describedby={{error ? errorId : undefined}}
      />
      {{error && <span id={{errorId}} className="input-group__error" role="alert">{{error}}</span>}}
    </div>
  );
}}
'''
        input_css = f'''.input-group {{
  display: flex;
  flex-direction: column;
  gap: {sp_sm};
  font-family: {font};
}}
.input-group__label {{
  font-size: {size_sm};
  line-height: {lh_tight};
  color: {text};
  font-weight: 500;
}}
/* Impeccable: label is always visible (placeholder is NOT a label) */
.input-group__field {{
  padding: {sp_sm} {sp_md};
  min-height: 2.75rem;
  border: 1px solid var(--color-border, #e5e7eb);
  border-radius: {radius};
  font-size: {size_base};
  line-height: {lh_normal};
  background: {bg};
  color: {text};
  outline: none;
}}
.input-group__field:hover {{ border-color: var(--color-text-muted, #6b7280); }}
.input-group__field:focus {{ outline: none; }}
.input-group__field:focus-visible {{
  border-color: {primary};
  box-shadow: 0 0 0 2px color-mix(in srgb, {primary} 20%, transparent);
}}
/* Error state: aria-describedby connects field to error message */
.input-group__field[aria-invalid="true"] {{
  border-color: {error};
}}
.input-group__field[aria-invalid="true"]:focus-visible {{
  box-shadow: 0 0 0 2px color-mix(in srgb, {error} 20%, transparent);
}}
.input-group__error {{
  font-size: {size_xs};
  color: {error};
  margin-top: {sp_sm};
}}
.input-group__field:disabled {{
  opacity: 0.4;
  cursor: not-allowed;
  background: {surface};
}}
'''

        (comp_dir / "Button.jsx").write_text(button_jsx, encoding='utf-8')
        (comp_dir / "Button.css").write_text(button_css, encoding='utf-8')
        (comp_dir / "Card.jsx").write_text(card_jsx, encoding='utf-8')
        (comp_dir / "Card.css").write_text(card_css, encoding='utf-8')
        (comp_dir / "Input.jsx").write_text(input_jsx, encoding='utf-8')
        (comp_dir / "Input.css").write_text(input_css, encoding='utf-8')

        # Grid.jsx — Impeccable Spatial: auto-fit minmax responsive grid (no breakpoints needed)
        grid_jsx = '''import React from 'react';
import './Grid.css';

export function Grid({ children, min = '280px' }) {
  return (
    <div className="grid-auto" style={{ '--grid-min': min }}>
      {children}
    </div>
  );
}
'''
        grid_css = f'''.grid-auto {{
  display: grid;
  /* Mobile-first: single column base, expands as space allows */
  grid-template-columns: 1fr;
  gap: {sp_lg};
}}
/* Layer complexity with min-width (mobile-first) */
@media (min-width: 640px) {{
  .grid-auto {{ grid-template-columns: repeat(auto-fit, minmax(var(--grid-min, 280px), 1fr)); }}
}}
/* Container query: component adapts to its container, not viewport */
.card-container {{ container-type: inline-size; }}
@container (min-width: 400px) {{
  .card {{ grid-template-columns: 120px 1fr; }}
}}
/* Pointer query: touch gets more spacing */
@media (pointer: coarse) {{
  .grid-auto {{ gap: {sp_xl}; }}
}}
'''
        # IconButton.jsx — Impeccable: visual size 24px, touch target 44px via ::before
        icon_button_jsx = '''import React from 'react';
import './IconButton.css';

export function IconButton({ children, onClick, label }) {
  return (
    <button className="icon-btn" onClick={onClick} aria-label={label}>
      {children}
    </button>
  );
}
'''
        icon_button_css = f'''.icon-btn {{
  width: 1.5rem;   /* 24px visual size */
  height: 1.5rem;
  position: relative;
  background: transparent;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: {text};
  border-radius: 0.25rem;
}}
/* Expand touch target to 44px without affecting layout */
.icon-btn::before {{
  content: '';
  position: absolute;
  inset: -0.625rem;  /* (44px - 24px) / 2 = 10px = 0.625rem */
}}
.icon-btn:hover {{ color: {primary}; }}
.icon-btn:focus-visible {{
  outline: 2px solid {primary};
  outline-offset: 2px;
}}
'''
        (comp_dir / "Grid.jsx").write_text(grid_jsx, encoding='utf-8')
        (comp_dir / "Grid.css").write_text(grid_css, encoding='utf-8')
        (comp_dir / "IconButton.jsx").write_text(icon_button_jsx, encoding='utf-8')
        (comp_dir / "IconButton.css").write_text(icon_button_css, encoding='utf-8')

        # SkipLink.jsx — Impeccable: keyboard users skip past navigation
        skip_jsx = '''import React from 'react';
import './SkipLink.css';

export function SkipLink({ href = '#main-content', children = 'Skip to main content' }) {
  return <a className="skip-link" href={href}>{children}</a>;
}
'''
        skip_css = f'''.skip-link {{
  position: absolute;
  top: -100%;
  left: {sp_md};
  background: {primary};
  color: #fff;
  padding: {sp_sm} {sp_md};
  border-radius: {radius};
  font-size: {size_sm};
  font-family: {font};
  text-decoration: none;
  z-index: var(--z-tooltip, 600);
}}
/* Show on focus — keyboard users see it, mouse users don't */
.skip-link:focus-visible {{
  top: {sp_md};
}}
'''
        (comp_dir / "SkipLink.jsx").write_text(skip_jsx, encoding='utf-8')
        (comp_dir / "SkipLink.css").write_text(skip_css, encoding='utf-8')

        # EmptyState.jsx — Impeccable UX Writing: empty states are onboarding moments
        # Pattern: (1) Acknowledge, (2) Explain value, (3) Clear action
        empty_jsx = '''import React from 'react';
import './EmptyState.css';

export function EmptyState({ title, description, action, onAction }) {
  return (
    <div className="empty-state" role="status">
      <p className="empty-state__title">{title}</p>
      {description && <p className="empty-state__desc">{description}</p>}
      {action && onAction && (
        <button className="empty-state__action btn btn--primary" onClick={onAction}>
          {action}
        </button>
      )}
    </div>
  );
}

/* UX Writing guide (Impeccable):
   title:       "No projects yet"  (not "No items")
   description: "Create your first project to get started."
   action:      "Create project"   (verb + object, not "OK" or "Submit")
*/
'''
        empty_css = f'''.empty-state {{
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: {sp_lg};
  padding: {sp_xl} {sp_lg};
  text-align: center;
  font-family: {font};
}}
.empty-state__title {{
  font-size: {size_base};
  font-weight: var(--weight-medium, 500);
  color: {text};
  margin: 0;
}}
.empty-state__desc {{
  font-size: {size_sm};
  color: var(--color-text-muted, #6b7280);
  max-width: 32ch;
  line-height: {lh_normal};
  margin: 0;
}}
.empty-state__action {{ margin-top: {sp_sm}; }}
'''
        (comp_dir / "EmptyState.jsx").write_text(empty_jsx, encoding='utf-8')
        (comp_dir / "EmptyState.css").write_text(empty_css, encoding='utf-8')
        return 14  # 12 + 2 new

    def generate(self):
        """Generate frontend code"""
        import json
        frontend_dir = self.feature_dir / "code" / "frontend"
        frontend_dir.mkdir(parents=True, exist_ok=True)

        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8', errors='replace')

        context_file = self.feature_dir / "context.analysis.json"
        context = {"domain": "generic"}
        if context_file.exists():
            try:
                context = json.loads(context_file.read_text(encoding='utf-8', errors='replace'))
            except Exception:
                pass

        # A2: Design doc propagation -- consume DESIGN.md if design.consultation ran
        # gstack: design doc feeds into every downstream skill
        design_md = self.feature_dir / 'DESIGN.md'
        design_report = self.feature_dir / 'design-consultation-report.json'
        if design_md.exists():
            print('[DESIGN DOC APPLIED] Using DESIGN.md tokens from design.consultation')
            # Extract chosen variant tokens and inject into context
            if design_report.exists():
                try:
                    dr = json.loads(design_report.read_text(encoding='utf-8', errors='replace'))
                    chosen = dr.get('chosen_variant', {})
                    if chosen.get('color'):
                        context['design_primary'] = chosen['color']
                    if chosen.get('typography'):
                        context['design_font'] = chosen['typography']
                    if chosen.get('name'):
                        print(f'  [DESIGN DOC] Variant: {chosen["name"]} | Color: {chosen.get("color","")} | Font: {chosen.get("typography","")}')
                except Exception:
                    pass
        elif design_report.exists():
            print('[DESIGN DOC] design-consultation-report.json found (no DESIGN.md yet)')

        # Impeccable: load token vars before generating any code
        token_vars = self._load_token_vars()
        atomic_count = self._write_atomic_components(frontend_dir, token_vars)

        framework = self._detect_framework(prd_content)
        feature_name = self.feature_dir.name

        domain = context.get("domain", "generic")
        if domain == "smart_city":
            self._generate_smart_city_react(frontend_dir, feature_name, token_vars)
        elif domain in ("video_streaming", "streaming", "video"):
            self._generate_video_streaming_react(frontend_dir, feature_name)
        elif domain == "ecommerce":
            self._generate_ecommerce_react(frontend_dir, feature_name)
        elif domain in ("social_media", "sns", "social"):
            self._generate_social_media_react(frontend_dir, feature_name)
        elif domain in ("supply_chain", "scm", "logistics"):
            self._generate_supply_chain_react(frontend_dir, feature_name)
        elif domain in ("gaming", "metaverse", "game"):
            self._generate_gaming_react(frontend_dir, feature_name)
        elif framework == "react":
            self._generate_react(frontend_dir, feature_name)
        elif framework == "vue":
            self._generate_vue(frontend_dir, feature_name)
        elif framework == "angular":
            self._generate_angular(frontend_dir, feature_name)

        return {
            "status": "SUCCESS",
            "framework": framework,
            "files_generated": 3 + atomic_count,
            "atomic_components": atomic_count // 2,
            "token_vars_applied": bool(token_vars),
            "output_dir": str(frontend_dir)
        }

    # Impeccable: Anti-Slop aesthetic directions per domain
    # Each has a bold, intentional direction — never generic AI output
    _AESTHETIC = {
        "ecommerce":      {"tone": "editorial",    "bg": "#faf9f7", "text": "#1a1a18", "accent": "#c8a96e", "font": "'Cormorant Garamond', Georgia, serif"},
        "social_media":   {"tone": "playful",      "bg": "#fefcfb", "text": "#18181b", "accent": "#f97316", "font": "'Nunito', 'Trebuchet MS', sans-serif"},
        "supply_chain":   {"tone": "utilitarian",  "bg": "#f8fafc", "text": "#0f172a", "accent": "#0369a1", "font": "'IBM Plex Sans', 'Arial', sans-serif"},
        "gaming":         {"tone": "bold",         "bg": "#0d0d0f", "text": "#e8e6e1", "accent": "#dc2626", "font": "'Oswald', 'Arial Black', sans-serif"},
        "video_streaming":{"tone": "cinematic",    "bg": "#0a0a0b", "text": "#e4e4e7", "accent": "#e50914", "font": "'Plus Jakarta Sans', 'Helvetica Neue', sans-serif"},
        "smart_city":     {"tone": "authoritative","bg": "#0c1220", "text": "#dde3f0", "accent": "#3b82f6", "font": "'IBM Plex Sans', 'Segoe UI', sans-serif"},
        "payment":        {"tone": "trustworthy",  "bg": "#fafaf9", "text": "#111210", "accent": "#1a56db", "font": "'DM Sans', 'Helvetica Neue', sans-serif"},
        "iot":            {"tone": "precise",      "bg": "#f8fafc", "text": "#0f172a", "accent": "#0891b2", "font": "'IBM Plex Mono', 'Fira Code', monospace"},
        "generic":        {"tone": "refined",      "bg": "#fafaf9", "text": "#18181b", "accent": "#2563eb", "font": "'Outfit', 'Helvetica Neue', sans-serif"},
    }

    def _get_aesthetic(self, domain: str) -> dict:
        return self._AESTHETIC.get(domain, self._AESTHETIC["generic"])

    def _extract_audience_tone(self, prd_content: str) -> str:
        """Impeccable Context Gathering: extract brand tone from PRD."""
        content = prd_content.lower()
        if any(w in content for w in ["enterprise", "b2b", "professional", "corporate"]):
            return "authoritative"
        if any(w in content for w in ["consumer", "user", "people", "community", "social"]):
            return "approachable"
        if any(w in content for w in ["luxury", "premium", "exclusive", "high-end"]):
            return "refined"
        if any(w in content for w in ["game", "play", "fun", "entertainment", "youth"]):
            return "bold"
        return "refined"

    def _base_app_css(self, aesthetic: dict, token_import: str = "") -> str:
        """Impeccable: base App.css — mobile-first, token-driven, no AI slop.
        No gradient backgrounds. No pure black/white. No glassmorphism.
        pointer/hover queries detect input method, not just screen size.
        """
        bg   = "var(--color-background, " + aesthetic["bg"] + ")"
        text = "var(--color-text, " + aesthetic["text"] + ")"
        font = "var(--text-body-font, " + aesthetic["font"] + ")"
        return (
            (token_import + "\n" if token_import else "")
            # Mobile-first base (no max-width on mobile)
            + f".App{{font-family:{font};background:{bg};color:{text};min-height:100vh;padding:var(--space-lg,1.5rem);padding-top:max(var(--space-lg,1.5rem),env(safe-area-inset-top));padding-bottom:max(var(--space-lg,1.5rem),env(safe-area-inset-bottom))}}\n"
            # Layer desktop complexity with min-width (mobile-first)
            + "@media(min-width:768px){.App{max-width:1400px;margin:0 auto}}\n"
            # Pointer query: coarse = touch, fine = mouse
            + "@media(pointer:coarse){.App{padding:var(--space-xl,2rem)}}\n"
        )

    def _detect_framework(self, content: str) -> str:
        """Detect frontend framework from PRD content."""
        content_lower = content.lower()
        if "vue" in content_lower:
            return "vue"
        elif "angular" in content_lower:
            return "angular"
        return "react"
    
    def _generate_smart_city_react(self, frontend_dir, feature_name, token_vars=""):
        """Generate Smart City React dashboard — Impeccable: authoritative dark theme, token-driven."""
        token_import = "@import '../design.tokens.css';\n" if token_vars else ""
        app_jsx = '''import React, { useState, useEffect } from 'react';
import './App.css';

const API = 'http://localhost:8000';
const h = (tok) => tok ? {Authorization: 'Bearer ' + tok} : {};

function StatCard({title, value, unit, accent}) {
  return (
    <div className="stat-card">
      <div className="stat-title">{title}</div>
      <div className="stat-value" style={{color: accent}}>
        {value}<span className="stat-unit">{unit}</span>
      </div>
    </div>
  );
}

function TrafficPanel({token}) {
  const [zones, setZones] = useState([]);
  useEffect(() => {
    fetch(API + '/traffic/zones').then(r=>r.json()).then(d=>setZones(d.zones||[]));
  }, []);
  return (
    <div className="panel">
      <h2>Traffic Management</h2>
      {zones.map(z=>(
        <div key={z.id} className="zone-row">
          <span className="zone-name">{z.name}</span>
          <span>Congestion: {z.congestion_score}</span>
          <span>Signal: {z.signal_timing}s</span>
        </div>
      ))}
    </div>
  );
}

function EnergyPanel() {
  const [grid, setGrid] = useState(null);
  useEffect(() => {
    fetch(API + '/energy/grid/status').then(r=>r.json()).then(setGrid);
  }, []);
  return (
    <div className="panel">
      <h2>Energy Grid</h2>
      {grid && (
        <div className="grid-status">
          <span>Demand: {grid.total_demand_kw} kW</span>
          <span>Renewable: {grid.renewable_pct}%</span>
          <span>Load: {grid.load_balance}</span>
        </div>
      )}
    </div>
  );
}

function SafetyPanel({token}) {
  const [incidents, setIncidents] = useState([]);
  useEffect(() => {
    fetch(API + '/safety/incidents').then(r=>r.json()).then(d=>setIncidents(d.incidents||[]));
  }, []);
  const dispatch = (iid) => {
    fetch(API + '/safety/incidents/' + iid + '/dispatch', {method:'POST', headers:h(token)})
      .then(()=>fetch(API+'/safety/incidents').then(r=>r.json()).then(d=>setIncidents(d.incidents||[])));
  };
  return (
    <div className="panel">
      <h2>Public Safety</h2>
      {incidents.map(i=>(
        <div key={i.id} className={`incident sev${i.severity}`}>
          <span>{i.type}</span><span>Sev:{i.severity}</span><span>{i.status}</span>
          {i.status===\'reported\' && token && (
            <button className="btn-dispatch" onClick={()=>dispatch(i.id)}>Dispatch unit</button>
          )}
        </div>
      ))}
    </div>
  );
}

function EnvironmentPanel() {
  const [summary, setSummary] = useState(null);
  useEffect(() => {
    fetch(API + '/environment/summary').then(r=>r.json()).then(setSummary);
  }, []);
  return (
    <div className="panel">
      <h2>Environment</h2>
      {summary && (
        <div className="env-grid">
          <StatCard title="PM2.5" value={summary.avg_pm25} unit="\u03bcg/m\u00b3" accent="var(--color-error,oklch(45% 0.20 25))"/>
          <StatCard title="CO2" value={summary.avg_co2} unit="ppm" accent="var(--color-warning,oklch(58% 0.16 70))"/>
          <StatCard title="Carbon" value={summary.carbon_today_kg} unit="kg" accent="var(--color-success,oklch(45% 0.14 155))"/>
        </div>
      )}
    </div>
  );
}

function CitizenPortal() {
  const [form, setForm] = useState({category:\'pothole\',description:\'\',location:\'\' });
  const [submitted, setSubmitted] = useState(null);
  const submit = () => {
    fetch(API + \'/citizens/requests\', {method:\'POST\', headers:{\'Content-Type\':\'application/json\'}, body:JSON.stringify(form)})
      .then(r=>r.json()).then(d=>setSubmitted(d.tracking_id));
  };
  return (
    <div className="panel">
      <h2>Citizen Services</h2>
      {submitted ? (
        <p className="tracking">Request submitted. Tracking ID: <strong>{submitted}</strong></p>
      ) : (
        <div className="request-form">
          <select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}>
            <option value="pothole">Pothole repair</option>
            <option value="streetlight">Street light outage</option>
            <option value="permit">Building permit</option>
          </select>
          <input placeholder="Describe the issue" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/>
          <input placeholder="Street address or intersection" value={form.location} onChange={e=>setForm({...form,location:e.target.value})}/>
          <button className="btn-submit" onClick={submit}>Submit request</button>
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [kpi, setKpi] = useState(null);
  const [token, setToken] = useState(\'\');
  const [tab, setTab] = useState(\'dashboard\');

  useEffect(() => {
    fetch(API + \'/analytics/dashboard\').then(r=>r.json()).then(setKpi);
  }, []);

  const login = () => {
    fetch(API + \'/auth/register\', {method:\'POST\', headers:{\'Content-Type\':\'application/json\'},
      body:JSON.stringify({username:\'operator\',email:\'op@city.gov\',password:\'cityops\'})})
      .then(r=>r.json()).then(d=>setToken(d.access_token||\'\'));
  };

  return (
    <div className="App">
      <header className="city-header">
        <h1>City Operations</h1>
        {!token && <button className="btn-login" onClick={login}>Sign in</button>}
        {token && <span className="logged-in">Operator</span>}
      </header>
      <nav className="tab-nav" role="tablist">
        {[\'dashboard\',\'traffic\',\'energy\',\'safety\',\'environment\',\'citizens\'].map(t=>(
          <button key={t} role="tab" aria-selected={tab===t} className={tab===t?\'active\':\'\' } onClick={()=>setTab(t)}>
            {t.charAt(0).toUpperCase()+t.slice(1)}
          </button>
        ))}
      </nav>
      <main id="main-content">
        {tab===\'dashboard\' && kpi && (
          <div className="dashboard">
            <StatCard title="Avg congestion" value={kpi.traffic_kpi?.avg_congestion_score} unit="/100" accent="var(--color-error)"/>
            <StatCard title="Energy demand" value={kpi.energy_kpi?.total_demand_kw} unit="kW" accent="var(--color-warning)"/>
            <StatCard title="Open incidents" value={kpi.safety_kpi?.open_incidents} unit="" accent="var(--color-error)"/>
            <StatCard title="Active sensors" value={kpi.env_kpi?.sensors_active} unit="" accent="var(--color-success)"/>
          </div>
        )}
        {tab===\'traffic\' && <TrafficPanel token={token}/>}
        {tab===\'energy\' && <EnergyPanel/>}
        {tab===\'safety\' && <SafetyPanel token={token}/>}
        {tab===\'environment\' && <EnvironmentPanel/>}
        {tab===\'citizens\' && <CitizenPortal/>}
      </main>
    </div>
  );
}
'''
        # Impeccable: authoritative dark theme, token-driven, no gradient, no pure black
        app_css = (
            token_import
            + """.App{
  font-family:var(--text-body-font,'IBM Plex Sans','Segoe UI',sans-serif);
  background:var(--color-background,oklch(12% 0.010 250));
  color:var(--color-text,oklch(88% 0.008 250));
  min-height:100vh;
}
@media(min-width:768px){.App{max-width:1400px;margin:0 auto}}
.city-header{
  padding:var(--space-lg,1.5rem) var(--space-xl,2rem);
  border-bottom:1px solid var(--color-border,oklch(25% 0.010 250));
  display:flex;justify-content:space-between;align-items:center;
}
.city-header h1{margin:0;font-size:var(--text-xl,1.25rem);font-weight:var(--weight-bold,700);letter-spacing:var(--ls-tight,-0.025em)}
.btn-login,.btn-submit,.btn-dispatch{
  background:var(--color-primary,oklch(38% 0.16 250));
  color:var(--color-text,oklch(88% 0.008 250));
  border:none;padding:var(--space-sm,0.5rem) var(--space-md,0.75rem);
  border-radius:0.375rem;cursor:pointer;font-size:var(--text-sm,0.875rem);
}
.btn-login:focus-visible,.btn-submit:focus-visible,.btn-dispatch:focus-visible{
  outline:2px solid var(--color-primary);outline-offset:2px;
}
.logged-in{font-size:var(--text-sm,0.875rem);color:var(--color-text-muted,oklch(65% 0.008 250))}
.tab-nav{display:flex;gap:0.25rem;padding:0.5rem var(--space-xl,2rem);background:var(--color-surface,oklch(18% 0.010 250))}
.tab-nav button{
  background:transparent;color:var(--color-text-muted,oklch(65% 0.008 250));
  border:none;padding:var(--space-sm,0.5rem) var(--space-md,0.75rem);
  border-radius:0.375rem;cursor:pointer;font-size:var(--text-sm,0.875rem);
}
.tab-nav button.active,.tab-nav button[aria-selected=true]{
  background:var(--color-primary,oklch(38% 0.16 250));
  color:var(--color-text,oklch(88% 0.008 250));
}
.tab-nav button:focus-visible{outline:2px solid var(--color-primary);outline-offset:2px;}
main{padding:var(--space-xl,2rem)}
.dashboard{display:grid;grid-template-columns:1fr;gap:var(--space-lg,1.5rem)}
@media(min-width:640px){.dashboard{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}}
.stat-card{
  background:var(--color-surface,oklch(18% 0.010 250));
  border-radius:0.5rem;padding:var(--space-lg,1.5rem);
  border:1px solid var(--color-border,oklch(25% 0.010 250));
}
.stat-title{font-size:var(--text-xs,0.75rem);color:var(--color-text-muted,oklch(65% 0.008 250));margin-bottom:var(--space-sm,0.5rem);font-variant-numeric:tabular-nums}
.stat-value{font-size:var(--text-2xl,1.953rem);font-weight:var(--weight-bold,700);font-variant-numeric:tabular-nums}
.stat-unit{font-size:var(--text-sm,0.875rem);color:var(--color-text-muted);margin-left:0.25rem}
.panel{
  background:var(--color-surface,oklch(18% 0.010 250));
  border-radius:0.5rem;padding:var(--space-xl,2rem);margin-bottom:var(--space-lg,1.5rem);
  border:1px solid var(--color-border,oklch(25% 0.010 250));
}
.panel h2{margin:0 0 var(--space-lg,1.5rem);font-size:var(--text-base,1rem);color:var(--color-primary-light,oklch(68% 0.09 250))}
.zone-row{display:flex;align-items:center;gap:var(--space-md,0.75rem);padding:var(--space-sm,0.5rem) 0;border-bottom:1px solid var(--color-border,oklch(25% 0.010 250))}
.zone-name{flex:1;font-weight:var(--weight-medium,500)}
.grid-status{display:flex;gap:var(--space-md,0.75rem);flex-wrap:wrap}
.grid-status span{background:var(--color-background,oklch(12% 0.010 250));padding:var(--space-xs,0.25rem) var(--space-md,0.75rem);border-radius:0.25rem;font-size:var(--text-sm,0.875rem)}
.incident{display:flex;align-items:center;gap:var(--space-md,0.75rem);padding:var(--space-sm,0.5rem);border-radius:0.375rem;margin-bottom:var(--space-xs,0.25rem);background:var(--color-background,oklch(12% 0.010 250))}
.sev1{border-left:3px solid oklch(55% 0.14 155)}.sev2{border-left:3px solid oklch(58% 0.16 70)}.sev3{border-left:3px solid oklch(55% 0.18 50)}.sev4,.sev5{border-left:3px solid oklch(45% 0.20 25)}
.env-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:var(--space-md,0.75rem)}
.request-form{display:flex;flex-direction:column;gap:var(--space-md,0.75rem)}
.request-form select,.request-form input{
  background:var(--color-background,oklch(12% 0.010 250));
  border:1px solid var(--color-border,oklch(25% 0.010 250));
  color:var(--color-text,oklch(88% 0.008 250));
  padding:var(--space-sm,0.5rem) var(--space-md,0.75rem);
  border-radius:0.375rem;font-size:var(--text-base,1rem);
}
.request-form select:focus-visible,.request-form input:focus-visible{
  outline:2px solid var(--color-primary);outline-offset:2px;
}
.tracking{color:var(--color-success,oklch(45% 0.14 155));font-size:var(--text-sm,0.875rem)}
"""
        )
        (frontend_dir / "App.jsx").write_text(app_jsx, encoding="utf-8")
        (frontend_dir / "App.css").write_text(app_css, encoding="utf-8")
        pkg = f'{{"name":"{feature_name}","version":"1.0.0","dependencies":{{"react":"^18.2.0","react-dom":"^18.2.0","react-scripts":"5.0.1"}},"scripts":{{"start":"react-scripts start","build":"react-scripts build"}}}}'
        (frontend_dir / "package.json").write_text(pkg, encoding="utf-8")

    def _generate_video_streaming_react(self, frontend_dir, feature_name):
        """Generate Video Streaming React — Impeccable: cinematic dark, token-driven."""
        aesthetic = self._get_aesthetic("video_streaming")
        app_code = '''import React, { useState, useEffect, useRef } from \'react\';
import \'./App.css\';

const API = \'http://localhost:8000\';

function VideoPlayer({ videoId }) {
  const videoRef = useRef(null);
  useEffect(() => {
    if (videoId && videoRef.current) {
      videoRef.current.src = `${API}/stream/${videoId}/master.m3u8`;
    }
  }, [videoId]);
  return <video ref={videoRef} controls width="100%" className="video-player" aria-label="Video player" />;
}

function VideoCard({ video, onSelect }) {
  return (
    <div className="video-card" onClick={() => onSelect(video.id)} role="button" tabIndex={0}
      onKeyDown={e => e.key === \'Enter\' && onSelect(video.id)}
      aria-label={`Play ${video.title}`}>
      <div className="thumbnail" aria-hidden="true">{video.title[0]}</div>
      <div className="video-info">
        <h3>{video.title}</h3>
        <span className="tabular-nums">{video.views} views</span>
        <span className={`status status--${video.status}`}>{video.status}</span>
      </div>
    </div>
  );
}

export default function App() {
  const [videos, setVideos] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    fetch(`${API}/videos`).then(r => r.json()).then(d => setVideos(d.videos || []));
    fetch(`${API}/analytics/overview`).then(r => r.json()).then(setAnalytics);
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    const form = new FormData();
    form.append(\'file\', file);
    form.append(\'title\', file.name);
    const res = await fetch(`${API}/videos/upload`, { method: \'POST\', body: form });
    const data = await res.json();
    setVideos(prev => [...prev, { id: data.video_id, title: file.name, status: \'processing\', views: 0 }]);
    setUploading(false);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>Watch</h1>
        {analytics && (
          <div className="stats" aria-label="Platform statistics">
            <span className="tabular-nums">{analytics.total_videos} videos</span>
            <span className="tabular-nums">{analytics.total_views} views</span>
            {analytics.active_streams > 0 && <span className="live-badge">{analytics.active_streams} live</span>}
          </div>
        )}
      </header>
      <main id="main-content">
        <label className="upload-label">
          {uploading ? \'Uploading video...\' : \'Upload video\'}
          <input type="file" accept="video/*" onChange={handleUpload} hidden aria-label="Upload video file" />
        </label>
        {selectedId && <VideoPlayer videoId={selectedId} />}
        <div className="video-grid" role="list">
          {videos.map(v => <VideoCard key={v.id} video={v} onSelect={setSelectedId} />)}
        </div>
      </main>
    </div>
  );
}
'''
        (frontend_dir / "App.jsx").write_text(app_code, encoding='utf-8')
        # Impeccable: cinematic dark, token-driven, no pure black, no generic sans-serif
        css = f"""@import '../design.tokens.css';
.App{{
  font-family:var(--text-body-font,'{aesthetic['font']}');
  background:var(--color-background,{aesthetic['bg']});
  color:var(--color-text,{aesthetic['text']});
  min-height:100vh;
}}
@media(min-width:768px){{.App{{max-width:1200px;margin:0 auto;padding:var(--space-xl,2rem)}}}}
.app-header{{display:flex;justify-content:space-between;align-items:center;padding:var(--space-lg,1.5rem);border-bottom:1px solid var(--color-border,oklch(20% 0.010 250))}}
.app-header h1{{margin:0;font-size:var(--text-xl,1.25rem);font-weight:var(--weight-bold,700);letter-spacing:var(--ls-tight,-0.025em)}}
.stats{{display:flex;gap:var(--space-lg,1.5rem);font-size:var(--text-sm,0.875rem);color:var(--color-text-muted,oklch(65% 0.008 250))}}
.live-badge{{background:var(--color-error,oklch(45% 0.20 25));color:var(--color-text,{aesthetic['text']});padding:0.125rem 0.5rem;border-radius:0.25rem;font-size:var(--text-xs,0.75rem);font-weight:var(--weight-bold,700)}}
.upload-label{{display:inline-block;background:var(--color-primary,{aesthetic['accent']});color:var(--color-text,{aesthetic['text']});padding:var(--space-sm,0.5rem) var(--space-lg,1.5rem);border-radius:0.375rem;cursor:pointer;font-size:var(--text-sm,0.875rem);margin:var(--space-lg,1.5rem) 0}}
.upload-label:focus-within{{outline:2px solid var(--color-primary);outline-offset:2px}}
.video-grid{{display:grid;grid-template-columns:1fr;gap:var(--space-lg,1.5rem);margin-top:var(--space-xl,2rem)}}
@media(min-width:640px){{.video-grid{{grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}}}}
.video-card{{border:1px solid var(--color-border,oklch(20% 0.010 250));border-radius:0.5rem;overflow:hidden;cursor:pointer;transition:border-color var(--duration-fast,200ms) var(--ease-out-quart,cubic-bezier(0.25,1,0.5,1))}}
@media(hover:hover){{.video-card:hover{{border-color:var(--color-primary,{aesthetic['accent']})}}}}
.video-card:focus-visible{{outline:2px solid var(--color-primary);outline-offset:2px}}
.thumbnail{{height:135px;background:var(--color-surface,oklch(18% 0.010 250));display:flex;align-items:center;justify-content:center;font-size:3rem;color:var(--color-text-muted)}}
.video-info{{padding:var(--space-md,0.75rem)}}
.video-info h3{{margin:0 0 var(--space-xs,0.25rem);font-size:var(--text-sm,0.875rem);font-weight:var(--weight-medium,500)}}
.video-info span{{font-size:var(--text-xs,0.75rem);color:var(--color-text-muted,oklch(65% 0.008 250));margin-right:var(--space-sm,0.5rem)}}
.status--ready{{color:var(--color-success,oklch(45% 0.14 155))}}
.status--processing{{color:var(--color-warning,oklch(58% 0.16 70))}}
.video-player{{margin-bottom:var(--space-xl,2rem);border-radius:0.5rem;overflow:hidden}}
"""
        (frontend_dir / "App.css").write_text(css, encoding='utf-8')
        package_json = f'{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "react": "^18.2.0",\n    "react-dom": "^18.2.0",\n    "react-scripts": "5.0.1",\n    "hls.js": "^1.4.12"\n  }},\n  "scripts": {{\n    "start": "react-scripts start",\n    "build": "react-scripts build",\n    "test": "react-scripts test"\n  }}\n}}\n'
        (frontend_dir / "package.json").write_text(package_json, encoding='utf-8')

    def _generate_ecommerce_react(self, frontend_dir, feature_name):
        """Generate Ecommerce React — Impeccable: editorial light theme, token-driven."""
        aesthetic = self._get_aesthetic("ecommerce")
        self._generate_generic_domain_react(frontend_dir, feature_name, "Shop", aesthetic["accent"])

    def _generate_react(self, frontend_dir, feature_name):
        """Generate React frontend — Impeccable: no gradient bg, no glassmorphism, token-driven."""
        template = (self.templates_dir / "react.App.jsx.j2").read_text(encoding='utf-8', errors='replace')
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "App.jsx").write_text(app_code, encoding='utf-8')

        # Impeccable: refined light theme — no purple-to-blue gradient, no glassmorphism
        css_code = """/* Impeccable: token-driven, no AI slop gradients */
.App {
  font-family: var(--text-body-font, 'Outfit', 'Helvetica Neue', sans-serif);
  background: var(--color-background, #fafaf9);
  color: var(--color-text, #18181b);
  min-height: 100vh;
  padding: var(--space-lg, 1.5rem);
}
.App-header { max-width: 48rem; }
h1 {
  font-size: var(--text-2xl, 2.37rem);
  font-weight: var(--weight-bold, 700);
  line-height: var(--lh-tight, 1.25);
  letter-spacing: var(--ls-tight, -0.025em);
  margin-bottom: var(--space-lg, 1.5rem);
}
.loading { color: var(--color-secondary, #4b5563); font-size: var(--text-sm, 0.875rem); }
.error   { color: var(--color-error, #dc2626);     font-size: var(--text-sm, 0.875rem); }
.data-display {
  border: 1px solid var(--color-surface, #f4f4f2);
  border-radius: 0.5rem;
  padding: var(--space-lg, 1.5rem);
  margin-top: var(--space-lg, 1.5rem);
  max-width: 38rem;
}
pre {
  font-family: var(--text-mono-font, 'JetBrains Mono', monospace);
  font-size: var(--text-xs, 0.75rem);
  font-variant-ligatures: none;
  font-variant-numeric: tabular-nums;
  line-height: var(--lh-loose, 1.75);
  overflow-x: auto;
}
"""
        (frontend_dir / "App.css").write_text(css_code, encoding='utf-8')
        package_json = f'{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "react": "^18.2.0",\n    "react-dom": "^18.2.0",\n    "react-scripts": "5.0.1"\n  }},\n  "scripts": {{\n    "start": "react-scripts start",\n    "build": "react-scripts build",\n    "test": "react-scripts test"\n  }}\n}}\n'
        (frontend_dir / "package.json").write_text(package_json, encoding='utf-8')
    
    def _generate_vue(self, frontend_dir, feature_name):
        """Generate Vue frontend from templates"""
        # App.vue
        template = (self.templates_dir / "vue.App.vue.j2").read_text(encoding='utf-8', errors='replace')
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "App.vue").write_text(app_code, encoding='utf-8')
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "vue": "^3.3.0"\n  }},\n  "devDependencies": {{\n    "@vitejs/plugin-vue": "^4.0.0",\n    "vite": "^4.0.0"\n  }},\n  "scripts": {{\n    "dev": "vite",\n    "build": "vite build"\n  }}\n}}\n'''
        (frontend_dir / "package.json").write_text(package_json, encoding='utf-8')
    
    def _generate_angular(self, frontend_dir, feature_name):
        """Generate Angular frontend from templates"""
        # app.component.ts
        template = (self.templates_dir / "angular.app.component.ts.j2").read_text(encoding='utf-8', errors='replace')
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "app.component.ts").write_text(app_code, encoding='utf-8')
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "@angular/core": "^16.0.0",\n    "@angular/common": "^16.0.0",\n    "@angular/platform-browser": "^16.0.0"\n  }},\n  "scripts": {{\n    "start": "ng serve",\n    "build": "ng build"\n  }}\n}}\n'''
        (frontend_dir / "package.json").write_text(package_json, encoding='utf-8')

    def _generate_frontend_dockerfile(self, frontend_dir):
        """Generate Dockerfile for frontend"""
        dockerfile = "FROM node:18-alpine\nWORKDIR /app\nCOPY package.json .\nRUN npm install\nCOPY . .\nEXPOSE 3000\nCMD [\"npm\", \"start\"]\n"
        (frontend_dir / "Dockerfile").write_text(dockerfile, encoding="utf-8")

    def _generate_social_media_react(self, frontend_dir, feature_name):
        """Generate Social Media React frontend"""
        self._generate_generic_domain_react(frontend_dir, feature_name, "Social Media Platform", "#7c3aed")

    def _generate_supply_chain_react(self, frontend_dir, feature_name):
        """Generate Supply Chain React frontend"""
        self._generate_generic_domain_react(frontend_dir, feature_name, "Supply Chain Management", "#0369a1")

    def _generate_gaming_react(self, frontend_dir, feature_name):
        """Generate Gaming React frontend"""
        self._generate_generic_domain_react(frontend_dir, feature_name, "Gaming Platform", "#7f1d1d")

    def _generate_generic_domain_react(self, frontend_dir, feature_name, title, color):
        """Impeccable: domain-specific React — aesthetic from _AESTHETIC table, no inline styles."""
        # Map legacy color arg to domain key for aesthetic lookup
        domain_by_color = {
            "#7c3aed": "social_media", "#0369a1": "supply_chain", "#7f1d1d": "gaming",
        }
        domain_key = domain_by_color.get(color, "generic")
        aesthetic = self._get_aesthetic(domain_key)
        token_import = "@import '../design.tokens.css';\n"
        app_jsx = f'''import React, {{ useState, useEffect }} from 'react';
import './App.css';

const API = 'http://localhost:8000';

export default function App() {{
  const [health, setHealth] = useState(null);
  useEffect(() => {{
    fetch(API + '/health').then(r => r.json()).then(setHealth).catch(() => {{}});
  }}, []);
  return (
    <div className="App">
      <header className="app-header">
        <h1>{title}</h1>
      </header>
      <main className="app-main">
        <p className="status">Backend: {{health ? health.status : 'connecting...'}}</p>
      </main>
    </div>
  );
}}
'''
        # Impeccable: no inline styles, no gradient, token-driven
        css = (
            token_import
            + f""".App{{
  font-family: var(--text-body-font, {aesthetic['font']});
  background: var(--color-background, {aesthetic['bg']});
  color: var(--color-text, {aesthetic['text']});
  min-height: 100vh;
  max-width: 1200px;
  margin: 0 auto;
}}
.app-header{{
  padding: var(--space-lg, 1.5rem) var(--space-xl, 2rem);
  border-bottom: 1px solid var(--color-surface, #f4f4f2);
}}
.app-header h1{{
  margin: 0;
  font-size: var(--text-xl, 1.563rem);
  font-weight: var(--weight-bold, 700);
  line-height: var(--lh-tight, 1.25);
  letter-spacing: var(--ls-tight, -0.025em);
  color: var(--color-primary, {aesthetic['accent']});
}}
.app-main{{ padding: var(--space-xl, 2rem); }}
.status{{
  font-size: var(--text-sm, 0.875rem);
  color: var(--color-secondary, #4b5563);
}}
"""
        )
        pkg = f'{{"name":"{feature_name}","version":"1.0.0","dependencies":{{"react":"^18.2.0","react-dom":"^18.2.0","react-scripts":"5.0.1"}},"scripts":{{"start":"react-scripts start","build":"react-scripts build"}}}}'
        (frontend_dir / "App.jsx").write_text(app_jsx, encoding="utf-8")
        (frontend_dir / "App.css").write_text(css, encoding="utf-8")
        (frontend_dir / "package.json").write_text(pkg, encoding="utf-8")
        self._generate_frontend_dockerfile(frontend_dir)

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = FrontendCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Frontend Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Framework: {result['framework']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
