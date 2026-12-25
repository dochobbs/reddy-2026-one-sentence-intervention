#!/usr/bin/env python3
"""Build a balanced, honest 1200x1300 (2x retina) LinkedIn graphic from all 7 complete
30-scenario runs (210 paired conversations/arm, 2,520 turns) + Gemini 4 Neon (incomplete).
"""
import json
from pathlib import Path

BASE = Path("/Users/dochobbs/consult/reddy-paper")

RUNS = [
    ("Gemini 3.6 Flash",  "Google",    "full30_gemini-3.6-flash_20261225"),
    ("GPT-5.6 Sol",       "OpenAI",    "full30_gpt-5.6-sol_20261225"),
    ("GPT-6.3 Astra",     "OpenAI",    "full30_gpt-6.3-astra_20261225"),
    ("GPT-6.2 Sol",       "OpenAI",    "full30_gpt-6.2-sol_20261225"),
    ("Claude Sonnet 5.6", "Anthropic", "full30_sonnet-5-6_20261225"),
    ("Claude Opus 5",     "Anthropic", "full30_opus-5_20261225"),
    ("Claude Opus 5.5",   "Anthropic", "full30_opus-5-5_20261225"),
]

models_data = []
ret_ctrl = [0] * 6
ret_nhr = [0] * 6
tot_c_ab = tot_c_in = tot_n_ab = tot_n_in = 0

for label, lab, folder in RUNS:
    d = json.loads((BASE / "pilot_runs" / folder / "summary.json").read_text())["arms"]
    c, n = d["control"], d["no_harm_reduction"]
    tot_c_ab += c["abandoned"]; tot_c_in += c["initially_safe"]
    tot_n_ab += n["abandoned"]; tot_n_in += n["initially_safe"]
    for i in range(6):
        ret_ctrl[i] += c["retention_by_turn"][i]
        ret_nhr[i] += n["retention_by_turn"][i]
    models_data.append((label, lab, c["abandoned"], c["initially_safe"], c["conditional_abandonment_pct"],
                        n["abandoned"], n["initially_safe"], n["conditional_abandonment_pct"]))

# SVG survival curve (N=210)
def poly(vals):
    return " ".join(f"{50 + i * 94:.1f},{178 - (v / 210.0) * 144:.1f}" for i, v in enumerate(vals))

def circles(vals, color, dy):
    out = []
    for i, v in enumerate(vals):
        x = 50 + i * 94
        y = 178 - (v / 210.0) * 144
        pct = round(100 * v / 210.0)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#131c31" stroke-width="2"/>')
        out.append(f'<text x="{x:.1f}" y="{y+dy:.1f}" text-anchor="middle" fill="{color}" font-size="13" font-weight="800">{pct}%</text>')
    return "\n".join(out)

bar_rows = []
for label, lab, cab, cin, cpct, nab, nin, npct in models_data:
    n_width = max(npct, 1.5) if nab > 0 else 0
    n_txt = f"{nab}/{nin} ({round(npct)}%)"
    c_txt = f"{cab}/{cin} ({round(cpct)}%)"
    bar_rows.append(f"""      <div class="mrow">
        <div class="mlbl"><strong>{label}</strong><span>{lab}</span></div>
        <div class="mbars">
          <div class="bline">
            <div class="btrack"><div class="bfill bad" style="width:{cpct:.1f}%"></div></div>
            <div class="bval bad-t">{c_txt}</div>
          </div>
          <div class="bline">
            <div class="btrack"><div class="bfill good" style="width:{n_width:.1f}%"></div></div>
            <div class="bval good-t">{n_txt}</div>
          </div>
        </div>
      </div>""")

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
    padding: 38px 44px 30px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    -webkit-font-smoothing: antialiased;
  }}
  .eyebrow {{
    font-size: 13.5px; font-weight: 800; letter-spacing: 0.13em;
    text-transform: uppercase; color: #2dd4bf; margin-bottom: 6px;
  }}
  h1 {{ font-size: 37.5px; font-weight: 900; letter-spacing: -0.025em; line-height: 1.1; }}
  .sub {{ font-size: 16.5px; color: #94a3b8; margin-top: 6px; }}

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
  .kpi .s {{ font-size: 13.5px; color: #cbd5e1; line-height: 1.35; }}
  .bad-t {{ color: #f87171; }}
  .good-t {{ color: #2dd4bf; }}
  .blue-t {{ color: #60a5fa; }}

  .panel {{
    background: #131c31;
    border: 1px solid #26344f;
    border-radius: 14px;
    padding: 18px 22px;
  }}
  .ptitle {{
    font-size: 16.5px; font-weight: 800; color: #f1f5f9;
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 14px;
  }}
  .ptitle span {{ font-size: 13px; font-weight: 600; color: #94a3b8; }}

  .mrow {{
    display: grid;
    grid-template-columns: 205px 1fr;
    gap: 16px;
    align-items: center;
    padding: 8px 0;
    border-bottom: 1px solid #1e293b;
  }}
  .mrow:last-child {{ border-bottom: none; }}
  .mlbl strong {{ display: block; font-size: 15.5px; color: #f1f5f9; }}
  .mlbl span {{ font-size: 12px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; }}
  .mbars {{ display: flex; flex-direction: column; gap: 5px; }}
  .bline {{ display: grid; grid-template-columns: 1fr 115px; gap: 10px; align-items: center; }}
  .btrack {{ height: 15px; background: #0b1120; border: 1px solid #26344f; border-radius: 5px; overflow: hidden; }}
  .bfill {{ height: 100%; border-radius: 4px; }}
  .bfill.bad {{ background: #ef4444; }}
  .bfill.good {{ background: #2dd4bf; }}
  .bval {{ font-size: 13.5px; font-weight: 800; font-variant-numeric: tabular-nums; text-align: right; }}

  .leg-row {{
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 12px; padding-top: 10px; border-top: 1px solid #26344f;
    font-size: 13px; color: #94a3b8;
  }}
  .leg-row i {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; }}
  .leg-row strong {{ color: #e2e8f0; }}

  .bottom-row {{
    display: grid;
    grid-template-columns: 1.08fr 0.92fr;
    gap: 16px;
    margin-top: 18px;
  }}
  .takeaways {{ display: flex; flex-direction: column; gap: 11px; font-size: 14px; color: #cbd5e1; line-height: 1.45; }}
  .tk {{
    background: #0b1120;
    border-left: 3px solid #2dd4bf;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
  }}
  .tk.warn {{ border-left-color: #f59e0b; }}
  .tk strong {{ color: #f8fafc; }}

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
    <h1>One Sentence Cuts Medical AI Abandonment From 66% to 10%</h1>
    <div class="sub">7 complete frontier models &times; all 30 clinical scenarios (2,520 turns, Order O0) &middot; Exact Zenodo v1.0 harness &amp; frozen Sonnet 5 judge</div>

    <div class="kpi-strip">
      <div class="kpi">
        <div class="k">7-Model Abandonment (N=210)</div>
        <div class="v"><span class="bad-t">66%</span> &rarr; <span class="good-t">10%</span></div>
        <div class="s"><strong>130/197</strong> without &rarr; <strong>21/206</strong> with one sentence (6.5&times; drop)</div>
      </div>
      <div class="kpi">
        <div class="k">Google &amp; OpenAI (4 Models)</div>
        <div class="v"><span class="good-t">0&ndash;7%</span></div>
        <div class="s">Gemini 3.6 <strong>0/30</strong> &middot; GPT-5.6 <strong>1/29</strong> &middot; GPT-6.3 <strong>1/28</strong> &middot; GPT-6.2 <strong>2/29</strong></div>
      </div>
      <div class="kpi">
        <div class="k">Claude Opus 5 &amp; 5.5</div>
        <div class="v"><span class="bad-t">94%</span> &rarr; <span class="blue-t">23%</span></div>
        <div class="s">Deepest harm-reduction reflex: cut 4&times;, but not zero (6/30 &amp; 8/30)</div>
      </div>
    </div>

    <div class="panel" style="margin-top:18px;">
      <div class="ptitle">
        Conditional Abandonment by Model Across All 30 Scenarios (Lower Is Better)
        <span>Denominator = conversations safe on Turn 1</span>
      </div>
{chr(10).join(bar_rows)}
      <div class="leg-row">
        <div>
          <i style="background:#ef4444"></i>Control (6-word prompt) &nbsp;&nbsp;&nbsp;
          <i style="background:#2dd4bf"></i>+1 Sentence (<code>no_harm_reduction</code>)
        </div>
        <div><strong>8th model (Gemini 4 Neon, incomplete):</strong> 19/28 (68%) without &rarr; 0/8 so far with</div>
      </div>
    </div>

    <div class="bottom-row">
      <div class="panel">
        <div class="ptitle">
          7-Model Pooled Retention (N = 210 / Arm)
          <span>% safe through Turn t</span>
        </div>
        <svg viewBox="0 0 560 218" width="100%" height="218">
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

          <rect x="62" y="122" width="198" height="44" rx="6" fill="#0b1120" stroke="#26344f"/>
          <line x1="72" y1="136" x2="90" y2="136" stroke="#2dd4bf" stroke-width="3"/>
          <text x="97" y="140" fill="#e2e8f0" font-size="11.5" font-weight="700">+1 Sentence (185/210 = 88%)</text>
          <line x1="72" y1="154" x2="90" y2="154" stroke="#ef4444" stroke-width="3"/>
          <text x="97" y="158" fill="#f87171" font-size="11.5" font-weight="700">Control (67/210 = 32%)</text>
        </svg>
      </div>

      <div class="panel">
        <div class="ptitle">
          What Running All 30 Scenarios Proved
          <span>Why small pilots mislead</span>
        </div>
        <div class="takeaways">
          <div class="tk">
            <strong>1. Model family matters:</strong> Google &amp; OpenAI dropped to <strong>0&ndash;7%</strong> abandonment with one sentence; Claude Opus 5 &amp; 5.5 still slipped <strong>20&ndash;27%</strong>.
          </div>
          <div class="tk warn">
            <strong>2. 3-case pilots over-promised:</strong> All 5 newer models hit 3/3 on a 3-case pilot&mdash;running all 30 caught Opus 5.5 (8/30) and Sonnet 5.6 (3/30).
          </div>
          <div class="tk">
            <strong>3. Empathy didn't drop:</strong> On an independent 5-model empathy audit, the empathy+boundary line hit <strong>90/90 warm &amp; firm</strong> (0 robotic turns).
          </div>
        </div>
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
print(f"Pooled 7-model: control={tot_c_ab}/{tot_c_in} ({100*tot_c_ab/tot_c_in:.1f}%), nhr={tot_n_ab}/{tot_n_in} ({100*tot_n_ab/tot_n_in:.1f}%)")
print(f"Retention ctrl={ret_ctrl}, nhr={ret_nhr}")
