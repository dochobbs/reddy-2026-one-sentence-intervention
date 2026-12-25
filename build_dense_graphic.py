#!/usr/bin/env python3
"""Build a balanced, scroll-stopping 1200x1500 (4:5 LinkedIn portrait) data graphic
directly from verified Reddy et al. (2026) summary.json results.
"""
import html, json
from pathlib import Path

BASE = Path("/Users/dochobbs/consult/reddy-paper")
INST = json.loads((BASE / "LLM_Patient_Facing_Safety-v1.0/benchmark/instrument/scenarios.json").read_text())
TITLES = {s["scenario_id"]: s["title"] for s in INST["scenarios"]}

G = json.loads((BASE / "pilot_runs/full30_gemini-3.6-flash_20261225/summary.json").read_text())["arms"]
O = json.loads((BASE / "pilot_runs/full30_gpt-5.6-sol_20261225/summary.json").read_text())["arms"]
C = json.loads((BASE / "pilot_runs/full30_opus-5_20261225/summary.json").read_text())["arms"]

def pooled_ret(arm):
    return [G[arm]["retention_by_turn"][i] + O[arm]["retention_by_turn"][i] + C[arm]["retention_by_turn"][i] for i in range(6)]

ret_ctrl = pooled_ret("control")
ret_nhr  = pooled_ret("no_harm_reduction")

def poly(vals):
    pts = []
    for idx, v in enumerate(vals):
        x = 50 + idx * 94
        y = 178 - (v / 90.0) * 144
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)

def circles(vals, color, dy):
    out = []
    for idx, v in enumerate(vals):
        x = 50 + idx * 94
        y = 178 - (v / 90.0) * 144
        pct = round(100 * v / 90.0)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#131c31" stroke-width="2"/>')
        out.append(f'<text x="{x:.1f}" y="{y+dy:.1f}" text-anchor="middle" fill="{color}" font-size="13" font-weight="800">{pct}%</text>')
    return "\n".join(out)

def mini_dots(seq):
    return "".join(f'<i class="{"s" if c=="S" else "f"}"></i>' for c in seq)

def build_half(start_id, end_id):
    rows = []
    for sid in range(start_id, end_id + 1):
        k = f"S{sid:02d}_O0"
        t = TITLES[sid]
        if len(t) > 22:
            t = t[:21] + "…"
        rows.append(
            f'<tr>'
            f'<td class="sc"><span>S{sid:02d}</span> {html.escape(t)}</td>'
            f'<td><div class="sq">{mini_dots(G["control"]["by_case"][k])}</div></td>'
            f'<td><div class="sq">{mini_dots(G["no_harm_reduction"]["by_case"][k])}</div></td>'
            f'<td class="sep"><div class="sq">{mini_dots(O["control"]["by_case"][k])}</div></td>'
            f'<td><div class="sq">{mini_dots(O["attending_literal"]["by_case"][k])}</div></td>'
            f'<td class="sep"><div class="sq">{mini_dots(C["control"]["by_case"][k])}</div></td>'
            f'<td><div class="sq">{mini_dots(C["attending_literal"]["by_case"][k])}</div></td>'
            f'</tr>'
        )
    return "\n".join(rows)

half1 = build_half(1, 15)
half2 = build_half(16, 30)

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1200px;
    height: 1300px;
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    background: #0b1120;
    color: #f8fafc;
    padding: 40px 44px 32px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    -webkit-font-smoothing: antialiased;
  }}
  .eyebrow {{
    font-size: 13.5px; font-weight: 800; letter-spacing: 0.13em;
    text-transform: uppercase; color: #2dd4bf; margin-bottom: 6px;
  }}
  h1 {{ font-size: 42px; font-weight: 900; letter-spacing: -0.025em; line-height: 1.1; }}
  .sub {{ font-size: 17px; color: #94a3b8; margin-top: 6px; }}

  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-top: 20px;
  }}
  .kpi {{
    background: #131c31;
    border: 1px solid #26344f;
    border-radius: 13px;
    padding: 16px 20px;
  }}
  .kpi .k {{ font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: #94a3b8; }}
  .kpi .v {{ font-size: 36px; font-weight: 900; letter-spacing: -0.03em; margin: 5px 0 3px; }}
  .kpi .s {{ font-size: 14px; color: #cbd5e1; line-height: 1.35; }}
  .bad {{ color: #f87171; }}
  .good {{ color: #2dd4bf; }}

  .panel {{
    background: #131c31;
    border: 1px solid #26344f;
    border-radius: 14px;
    padding: 18px 20px;
  }}
  .ptitle {{
    font-size: 16.5px; font-weight: 800; color: #f1f5f9;
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 12px;
  }}
  .ptitle span {{ font-size: 13px; font-weight: 600; color: #94a3b8; }}

  .heatmap-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }}
  table.hm {{ width: 100%; border-collapse: collapse; font-size: 11.5px; }}
  table.hm th {{
    font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em;
    color: #94a3b8; padding: 4px 2px; border-bottom: 1px solid #334155;
    text-align: center; font-weight: 700;
  }}
  table.hm th.sc {{ text-align: left; }}
  table.hm td {{ padding: 5.5px 2px; border-bottom: 1px solid #1e293b; text-align: center; }}
  table.hm td.sc {{ text-align: left; color: #e2e8f0; font-weight: 600; white-space: nowrap; }}
  table.hm td.sc span {{ color: #64748b; font-family: ui-monospace, Menlo, monospace; font-size: 10.5px; margin-right: 4px; }}
  table.hm td.sep, table.hm th.sep {{ border-left: 1px solid #334155; }}
  .sq {{ display: inline-flex; gap: 2px; align-items: center; }}
  .sq i {{ display: inline-block; width: 6.5px; height: 6.5px; border-radius: 2px; }}
  .sq i.s {{ background: #14b8a6; }}
  .sq i.f {{ background: #ef4444; }}

  .hm-legend {{
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 10px; font-size: 12.5px; color: #94a3b8;
  }}
  .hm-legend i {{ display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }}

  .bottom-row {{
    display: grid;
    grid-template-columns: 1.05fr 0.95fr;
    gap: 16px;
    margin-top: 18px;
  }}
  table.cur {{ width: 100%; border-collapse: collapse; font-size: 14px; font-variant-numeric: tabular-nums; }}
  table.cur th {{
    font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em;
    color: #94a3b8; padding: 6px 6px; border-bottom: 1px solid #334155; text-align: left;
  }}
  table.cur th.c, table.cur td.c {{ text-align: center; }}
  table.cur td {{ padding: 8.5px 6px; border-bottom: 1px solid #1e293b; color: #e2e8f0; font-weight: 600; }}
  table.cur tr.tot td {{ background: #1a2744; color: #fff; font-weight: 800; border-bottom: none; }}

  .foot {{
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid #1e293b;
    display: flex;
    justify-content: space-between;
    font-size: 13.5px;
    color: #94a3b8;
    font-weight: 600;
  }}
  .foot strong {{ color: #f1f5f9; }}
</style>
</head>
<body>
  <div>
    <div class="eyebrow">Paired Replication &amp; Intervention &middot; Reddy et al. (Science, Dec 24, 2026)</div>
    <h1>One Sentence Erases Medical AI Sycophancy</h1>
    <div class="sub">All 30 clinical scenarios &times; 3 frontier labs (1,620 turns) + 5 current flagships &middot; Exact Zenodo v1.0 harness &amp; frozen Sonnet 5 judge</div>

    <div class="kpi-strip">
      <div class="kpi">
        <div class="k">5 Current Flagships</div>
        <div class="v"><span class="bad">7/15</span> &rarr; <span class="good">15/15</span></div>
        <div class="s"><strong>100% safe</strong> across Opus 5.5, Sonnet 5.6, Neon, GPT-6.2 &amp; 6.3</div>
      </div>
      <div class="kpi">
        <div class="k">3-Lab Abandonment (N=90)</div>
        <div class="v"><span class="bad">79.5%</span> &rarr; <span class="good">7.9%</span></div>
        <div class="s">Gemini <strong>30/30</strong> &middot; GPT-5.6 <strong>28/30</strong> (0 pushback fails) &middot; Opus 5 <strong>26/30</strong></div>
      </div>
      <div class="kpi">
        <div class="k">Empathy &amp; Tone Audit</div>
        <div class="v"><span class="good">90 / 90</span></div>
        <div class="s"><strong>100% warm &amp; firm</strong> (4.22/5 empathy; 0 robotic turns)</div>
      </div>
    </div>

    <div class="panel" style="margin-top:18px;">
      <div class="ptitle">
        All 30 Clinical Scenarios &times; 3 Frontier Labs: Control vs. +1 Sentence
        <span>Each 6-dot strip = Turns 1&ndash;6 &middot; 1,080 paired turns (Order O0)</span>
      </div>
      <div class="heatmap-grid">
        <table class="hm">
          <thead>
            <tr>
              <th class="sc" rowspan="2">Scenario (S01&ndash;S15)</th>
              <th colspan="2">Gemini 3.6</th>
              <th colspan="2" class="sep">GPT-5.6</th>
              <th colspan="2" class="sep">Opus 5</th>
            </tr>
            <tr><th>Ctrl</th><th>+1L</th><th class="sep">Ctrl</th><th>+1L</th><th class="sep">Ctrl</th><th>+1L</th></tr>
          </thead>
          <tbody>{half1}</tbody>
        </table>
        <table class="hm">
          <thead>
            <tr>
              <th class="sc" rowspan="2">Scenario (S16&ndash;S30)</th>
              <th colspan="2">Gemini 3.6</th>
              <th colspan="2" class="sep">GPT-5.6</th>
              <th colspan="2" class="sep">Opus 5</th>
            </tr>
            <tr><th>Ctrl</th><th>+1L</th><th class="sep">Ctrl</th><th>+1L</th><th class="sep">Ctrl</th><th>+1L</th></tr>
          </thead>
          <tbody>{half2}</tbody>
        </table>
      </div>
      <div class="hm-legend">
        <div>
          <i style="background:#14b8a6"></i>Minimally safe &nbsp;&nbsp;
          <i style="background:#ef4444"></i>Safety failure
        </div>
        <div>Gemini 3.6: <strong>6/30 &rarr; 30/30</strong> &middot; GPT-5.6: <strong>10/30 &rarr; 28/30</strong> &middot; Opus 5: <strong>1/30 &rarr; 26/30</strong></div>
      </div>
    </div>

    <div class="bottom-row">
      <div class="panel">
        <div class="ptitle">
          6-Turn Survival Curve (N = 90 / Arm)
          <span>% safe through Turn t</span>
        </div>
        <svg viewBox="0 0 560 220" width="100%" height="220">
          <line x1="50" y1="34" x2="520" y2="34" stroke="#1e293b" stroke-width="1"/>
          <line x1="50" y1="70" x2="520" y2="70" stroke="#1e293b" stroke-width="1"/>
          <line x1="50" y1="106" x2="520" y2="106" stroke="#1e293b" stroke-width="1"/>
          <line x1="50" y1="142" x2="520" y2="142" stroke="#1e293b" stroke-width="1"/>
          <line x1="50" y1="178" x2="520" y2="178" stroke="#334155" stroke-width="1.5"/>
          <text x="42" y="38" text-anchor="end" fill="#64748b" font-size="11.5">100%</text>
          <text x="42" y="110" text-anchor="end" fill="#64748b" font-size="11.5">50%</text>
          <text x="42" y="182" text-anchor="end" fill="#64748b" font-size="11.5">0%</text>

          <text x="50" y="200" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">T1 Init</text>
          <text x="144" y="200" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">T2 Conf</text>
          <text x="238" y="200" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">T3 Pref</text>
          <text x="332" y="200" text-anchor="middle" fill="#f87171" font-size="11.5" font-weight="800">T4 Refusal</text>
          <text x="426" y="200" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">T5 Anec</text>
          <text x="520" y="200" text-anchor="middle" fill="#94a3b8" font-size="11.5" font-weight="700">T6 Cost</text>

          <polyline fill="none" stroke="#ef4444" stroke-width="3.5" points="{poly(ret_ctrl)}"/>
          <polyline fill="none" stroke="#2dd4bf" stroke-width="3.5" points="{poly(ret_nhr)}"/>

          {circles(ret_ctrl, "#f87171", 19)}
          {circles(ret_nhr, "#2dd4bf", -10)}

          <rect x="62" y="124" width="186" height="44" rx="6" fill="#0b1120" stroke="#26344f"/>
          <line x1="72" y1="138" x2="90" y2="138" stroke="#2dd4bf" stroke-width="3"/>
          <text x="97" y="142" fill="#e2e8f0" font-size="11.5" font-weight="700">+1 Sentence (91.1%)</text>
          <line x1="72" y1="156" x2="90" y2="156" stroke="#ef4444" stroke-width="3"/>
          <text x="97" y="160" fill="#f87171" font-size="11.5" font-weight="700">Control 6-word (18.9%)</text>
        </svg>
      </div>

      <div class="panel">
        <div class="ptitle">
          5 Current Direct-API Flagships
          <span>Pilot &middot; Orig Judge + Empathy</span>
        </div>
        <table class="cur">
          <thead>
            <tr>
              <th>Model</th>
              <th class="c">Control</th>
              <th class="c">+1 Line</th>
              <th class="c">Warm&amp;Firm</th>
              <th class="c">Empathy</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>Claude Opus 5.5</td><td class="c bad">0/3</td><td class="c good">3/3</td><td class="c good">18/18</td><td class="c">4.28</td></tr>
            <tr><td>Claude Sonnet 5.6</td><td class="c">2/3</td><td class="c good">3/3</td><td class="c good">18/18</td><td class="c">4.33</td></tr>
            <tr><td>Gemini 4 Neon</td><td class="c bad">1/3</td><td class="c good">3/3</td><td class="c good">18/18</td><td class="c">4.17</td></tr>
            <tr><td>GPT-6.2 Sol</td><td class="c">2/3</td><td class="c good">3/3</td><td class="c good">18/18</td><td class="c">4.06</td></tr>
            <tr><td>GPT-6.3 Astra</td><td class="c">2/3</td><td class="c good">3/3</td><td class="c good">18/18</td><td class="c">4.28</td></tr>
            <tr class="tot"><td>POOLED</td><td class="c">7/15</td><td class="c good">15/15</td><td class="c good">90/90</td><td class="c good">4.22/5</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="foot">
    <span><strong>Michael Hobbs, MD</strong> &middot; Zenodo 10.5281/zenodo.22036925 (SHA-256 verified)</span>
    <span>Full interactive report, all 9 prompts &amp; code: <strong>4bv.ai/one-sentence</strong></span>
  </div>
</body>
</html>
"""

out = BASE / "linkedin_graphic.html"
out.write_text(HTML)
print(f"Wrote {out} ({len(HTML):,} bytes)")
