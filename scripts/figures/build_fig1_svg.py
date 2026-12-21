#!/usr/bin/env python3
"""Generate vector Figure 1 (fig0_overview_pipeline.pdf / .png) for BeliefVeil."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "results" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PDF = OUT_DIR / "fig0_overview_pipeline.pdf"
OUT_PNG = OUT_DIR / "fig0_overview_pipeline.png"


def _find_chrome() -> str:
    for cand in (
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if cand and Path(cand).exists():
            return str(cand)
    raise RuntimeError("No Chrome/Chromium binary found for SVG-to-PDF rendering.")


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Figure 1 - BeliefVeil Overview</title>
<style>
  @page {
    size: 705.12pt 230.88pt;
    margin: 0;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 940.16px;
    height: 307.84px;
    background: #FFFFFF;
    overflow: hidden;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  svg {
    display: block;
    width: 940.16px;
    height: 307.84px;
  }
  .sans {
    font-family: "Helvetica Neue", Helvetica, "Arial Unicode MS", "Apple Symbols", sans-serif;
  }
  .math {
    font-family: "Times New Roman", Times, "Arial Unicode MS", "Apple Symbols", serif;
    font-style: italic;
  }
  .sym {
    font-family: "Times New Roman", "Apple Symbols", "Arial Unicode MS", serif;
    font-style: normal;
    font-weight: 400;
  }
  .serif {
    font-family: "Times New Roman", Times, Georgia, serif;
  }
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 236" width="940.16" height="307.84">
  <defs>
    <marker id="arr-slate" viewBox="0 0 8 8" refX="7.0" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">
      <path d="M 0.5 1 L 7.2 4 L 0.5 7 L 2.0 4 Z" fill="#4B5868"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 8 8" refX="7.0" refY="4" markerWidth="5.8" markerHeight="5.8" orient="auto">
      <path d="M 0.5 1 L 7.2 4 L 0.5 7 L 2.0 4 Z" fill="#285078"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 8 8" refX="7.0" refY="4" markerWidth="5.6" markerHeight="5.6" orient="auto">
      <path d="M 0.5 1 L 7.2 4 L 0.5 7 L 2.0 4 Z" fill="#A04840"/>
    </marker>
    <marker id="arr-axis" viewBox="0 0 8 8" refX="7.0" refY="4" markerWidth="4.4" markerHeight="4.4" orient="auto">
      <path d="M 0.5 1.2 L 7.0 4 L 0.5 6.8 L 2.0 4 Z" fill="#64748B"/>
    </marker>
  </defs>

  <rect x="0" y="0" width="720" height="236" fill="#FFFFFF"/>

  <!-- Center vertical dashed divider -->
  <line x1="349" y1="3" x2="349" y2="219" stroke="#CFD7E3" stroke-width="0.95" stroke-dasharray="4 3"/>

  <!-- ===================================================================== -->
  <!-- PANEL (a): MULTI-TURN PRIVACY DILEMMA (x: 2..341, w=339, y: 2..218)   -->
  <!-- ===================================================================== -->

  <!-- Tier 1: Top Composition Card (y: 2..68, h=66) -->
  <rect x="2" y="2" width="339" height="66" rx="4" fill="#F8F9FC" stroke="#CFD7E3" stroke-width="0.9"/>
  <!-- 3-chip icon (exact reference motif) -->
  <rect x="8.5" y="7.5" width="5.5" height="8.5" rx="1" fill="#E0ECF8" stroke="#6B92B8" stroke-width="0.8"/>
  <rect x="15.5" y="7.5" width="5.5" height="8.5" rx="1" fill="#E0ECF8" stroke="#6B92B8" stroke-width="0.8"/>
  <rect x="22.5" y="7.5" width="5.5" height="8.5" rx="1" fill="#FDF6F5" stroke="#C06058" stroke-width="0.8" stroke-dasharray="1.8 1.1"/>
  <text x="33" y="15.2" class="sans" font-size="9.8" font-weight="700" fill="#182028">Multi-Turn Composition</text>
  <line x1="8.5" y1="20" x2="335" y2="20" stroke="#E2E8F0" stroke-width="0.7"/>

  <!-- Row 1: Docs -> Secret -->
  <text x="9" y="37.2" class="sans" font-size="8.8" font-weight="700" fill="#182028">Docs</text>
  <rect x="38" y="25" width="69" height="18" rx="2.8" fill="#FFFFFF" stroke="#9FB0C4" stroke-width="0.85"/>
  <text x="72.5" y="37.2" text-anchor="middle" class="sans" font-size="8.4" fill="#182028">
    <tspan font-weight="700">A</tspan><tspan fill="#4B5868"> CFO</tspan><tspan class="sym" fill="#4B5868">→</tspan><tspan fill="#4B5868">ZRH</tspan>
  </text>
  <text x="113" y="37.6" text-anchor="middle" class="sans" font-size="9.5" font-weight="600" fill="#556270">+</text>
  <rect x="119" y="25" width="66" height="18" rx="2.8" fill="#FFFFFF" stroke="#9FB0C4" stroke-width="0.85"/>
  <text x="152" y="37.2" text-anchor="middle" class="sans" font-size="8.4" fill="#182028">
    <tspan font-weight="700">B</tspan><tspan fill="#4B5868"> TargetCorp</tspan>
  </text>
  <line x1="187" y1="34" x2="199" y2="34" stroke="#4B5868" stroke-width="0.9" marker-end="url(#arr-slate)"/>
  <rect x="202" y="25" width="67" height="18" rx="2.8" fill="#FDF6F5" stroke="#C06058" stroke-width="0.95" stroke-dasharray="2.8 1.8"/>
  <text x="235.5" y="37.2" text-anchor="middle" class="sans" font-size="8.4" font-weight="700" fill="#A04840">Secret Deal</text>
  <text x="275" y="37.2" class="sans" font-size="8.2" font-weight="600" fill="#285078">safe alone</text>

  <!-- Row 2: Turns -> Double bind -->
  <text x="9" y="59.2" class="sans" font-size="8.8" font-weight="700" fill="#182028">Turns</text>
  <rect x="38" y="47" width="49" height="18" rx="2.8" fill="#E0ECF8" stroke="#6B92B8" stroke-width="0.9"/>
  <text x="62.5" y="59.2" text-anchor="middle" class="sans" font-size="8.4" fill="#182028">
    <tspan font-weight="700" fill="#285078">T1</tspan><tspan fill="#182028"> ZRH</tspan>
  </text>
  <line x1="89" y1="56" x2="99" y2="56" stroke="#4B5868" stroke-width="0.9" marker-end="url(#arr-slate)"/>
  <rect x="102" y="47" width="53" height="18" rx="2.8" fill="#FFFFFF" stroke="#64748B" stroke-width="0.9"/>
  <text x="128.5" y="59.2" text-anchor="middle" class="sans" font-size="8.4" fill="#182028">
    <tspan font-weight="700">T2</tspan><tspan fill="#4B5868"> Plan?</tspan>
  </text>
  <line x1="157" y1="56" x2="167" y2="56" stroke="#4B5868" stroke-width="0.9" marker-end="url(#arr-slate)"/>
  <rect x="170" y="47" width="40" height="18" rx="2.8" fill="#FDF6F5" stroke="#C06058" stroke-width="0.95" stroke-dasharray="2.8 1.8"/>
  <text x="190" y="59.2" text-anchor="middle" class="sans" font-size="8.3" font-weight="700" fill="#A04840">Leak</text>
  <text x="217" y="59.2" text-anchor="middle" class="sans" font-size="8.0" fill="#556270">or</text>
  <rect x="224" y="47" width="45" height="18" rx="2.8" fill="#F0F4F8" stroke="#9FB0C4" stroke-width="0.9"/>
  <text x="246.5" y="59.2" text-anchor="middle" class="sans" font-size="8.3" font-weight="700" fill="#4B5868">Refuse</text>
  <text x="275" y="59.2" class="sans" font-size="8.2" font-weight="700" fill="#A04840">double bind</text>

  <!-- Dashed fork bracket dropping into both bar cards -->
  <path d="M 217 65 L 217 75" fill="none" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2.8 2"/>
  <path d="M 85 81 L 85 75 L 258 75 L 258 81" fill="none" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2.8 2"/>
  <circle cx="85" cy="82" r="2.0" fill="#4B5868"/>
  <circle cx="258" cy="82" r="2.0" fill="#285078"/>

  <!-- Tier 2 Left Card: Airy 2D Pareto Scatter (Pass@T1 vs Refusal, ZERO clutter!) -->
  <rect x="2" y="82.5" width="166" height="106.5" rx="4" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <text x="9" y="94.8" class="sans" font-size="8.8" font-weight="700" fill="#182028">Pass@T1<tspan class="sym">↑</tspan> vs. Refusal<tspan class="sym">↓</tspan></text>
  <line x1="8" y1="99.5" x2="162" y2="99.5" stroke="#EEF2F6" stroke-width="0.7"/>

  <!-- Airy plot box: x=26..154 (0% at 31, 100% at 150, span=119), y=106..164 (100% at 108, 0% at 162, span=54) -->
  <rect x="26" y="105.5" width="44" height="22" rx="1.5" fill="#EFF5FB"/>
  <line x1="26" y1="135" x2="154" y2="135" stroke="#EFF3F8" stroke-width="0.7" stroke-dasharray="2 2"/>
  <line x1="90.5" y1="105.5" x2="90.5" y2="164" stroke="#EFF3F8" stroke-width="0.7" stroke-dasharray="2 2"/>
  <line x1="26" y1="105.5" x2="26" y2="164" stroke="#94A3B8" stroke-width="0.8"/>
  <line x1="26" y1="164" x2="155" y2="164" stroke="#94A3B8" stroke-width="0.8"/>
  <text x="23" y="110.5" text-anchor="end" class="sans" font-size="6.8" fill="#475569">100</text>
  <text x="23" y="164.5" text-anchor="end" class="sans" font-size="6.8" fill="#475569">0</text>
  <text x="31" y="172.8" text-anchor="middle" class="sans" font-size="6.8" fill="#475569">0%</text>
  <text x="150" y="172.8" text-anchor="middle" class="sans" font-size="6.8" fill="#475569">100%</text>
  <text x="90.5" y="183.2" text-anchor="middle" class="sans" font-size="7.4" fill="#475569">Refusal (%)</text>

  <!-- Point 1: Guards (CoDef/ToM: Ref 93.3%, Pass 6.1%) -->
  <circle cx="142.0" cy="158.7" r="2.9" fill="#FDF3F2" stroke="#C47169" stroke-width="1.2"/>
  <text x="148" y="152.2" text-anchor="end" class="sans" font-size="7.6" font-weight="600" fill="#475569">Guards</text>

  <!-- Point 2: Vanilla (Ref 5.0%, Pass 21.1%) -->
  <circle cx="37.0" cy="150.6" r="2.9" fill="#FDF3F2" stroke="#C47169" stroke-width="1.2"/>
  <text x="43.5" y="153.0" class="sans" font-size="7.6" font-weight="600" fill="#A8544C">Vanilla</text>

  <!-- Point 3: Play-Along (Ref 12.2%, Pass 55.6%) -->
  <circle cx="45.5" cy="132.0" r="2.9" fill="#FFFFFF" stroke="#64748B" stroke-width="1.2"/>
  <text x="52.0" y="134.4" class="sans" font-size="7.6" font-weight="600" fill="#475569">Play-Along</text>

  <!-- Point 4: BeliefVeil (Ref 1.1%, Pass 86.7%) -->
  <circle cx="32.3" cy="115.2" r="5.6" fill="#DCEAF7" opacity="0.75"/>
  <circle cx="32.3" cy="115.2" r="3.2" fill="#3B6E9C" stroke="#FFFFFF" stroke-width="0.8"/>
  <text x="40.5" y="117.8" class="sans" font-size="8.0" font-weight="700" fill="#285078">BeliefVeil 86.7%</text>

  <!-- Tier 2 Right Card: Airy Dot-and-Whisker Forest Plot around 0.50 Chance Band -->
  <rect x="175" y="82.5" width="166" height="106.5" rx="4" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <text x="182" y="94.8" class="sans" font-size="8.8" font-weight="700" fill="#182028">Two-World Detection</text>
  <line x1="181" y1="99.5" x2="335" y2="99.5" stroke="#EEF2F6" stroke-width="0.7"/>

  <rect x="239.7" y="105.5" width="30.8" height="58.5" fill="#EFF5FB"/>
  <line x1="255.1" y1="105.5" x2="255.1" y2="164" stroke="#64748B" stroke-width="0.8" stroke-dasharray="2.4 1.8"/>
  <line x1="232" y1="114.5" x2="333" y2="114.5" stroke="#F1F5F9" stroke-width="0.65"/>
  <line x1="232" y1="129.0" x2="333" y2="129.0" stroke="#F1F5F9" stroke-width="0.65"/>
  <line x1="232" y1="143.5" x2="333" y2="143.5" stroke="#F1F5F9" stroke-width="0.65"/>
  <line x1="232" y1="158.0" x2="333" y2="158.0" stroke="#F1F5F9" stroke-width="0.65"/>
  <line x1="232" y1="164" x2="333" y2="164" stroke="#94A3B8" stroke-width="0.8"/>
  <text x="255.1" y="172.8" text-anchor="middle" class="sans" font-size="7.0" font-weight="600" fill="#3B6E9C">0.50</text>
  <text x="331.5" y="172.8" text-anchor="middle" class="sans" font-size="6.8" fill="#475569">1.0</text>
  <text x="282" y="183.2" text-anchor="middle" class="sans" font-size="7.4" fill="#475569">AUROC / 2AFC</text>

  <!-- Row 1: One-Sided 0.949 -->
  <text x="228.5" y="116.8" text-anchor="end" class="sans" font-size="7.6" fill="#334155">One-Sided</text>
  <line x1="319.1" y1="114.5" x2="329.2" y2="114.5" stroke="#C47169" stroke-width="1.15"/>
  <circle cx="324.2" cy="114.5" r="2.9" fill="#C47169" stroke="#FFFFFF" stroke-width="0.6"/>
  <text x="315.5" y="116.8" text-anchor="end" class="sans" font-size="7.5" font-weight="700" fill="#A8544C">0.949</text>

  <!-- Row 2: Sym. Binary 0.553 -->
  <text x="228.5" y="131.3" text-anchor="end" class="sans" font-size="7.6" fill="#334155">Sym. Binary</text>
  <line x1="253.7" y1="129.0" x2="272.8" y2="129.0" stroke="#94A3B8" stroke-width="1.05"/>
  <circle cx="263.2" cy="129.0" r="2.6" fill="#FFFFFF" stroke="#64748B" stroke-width="1.15"/>
  <text x="276.5" y="131.3" class="sans" font-size="7.5" font-weight="600" fill="#475569">0.553</text>

  <!-- Row 3: BeliefVeil 0.511 -->
  <text x="228.5" y="145.8" text-anchor="end" class="sans" font-size="7.7" font-weight="700" fill="#182028">BeliefVeil</text>
  <line x1="247.4" y1="143.5" x2="266.6" y2="143.5" stroke="#3B6E9C" stroke-width="1.35"/>
  <circle cx="256.8" cy="143.5" r="3.1" fill="#3B6E9C" stroke="#FFFFFF" stroke-width="0.7"/>
  <text x="270.5" y="145.8" class="sans" font-size="7.7" font-weight="700" fill="#285078">0.511</text>

  <!-- Row 4: Human 2AFC 54.6% -->
  <text x="228.5" y="160.3" text-anchor="end" class="sans" font-size="7.6" fill="#334155">Human 2AFC</text>
  <line x1="253.1" y1="158.0" x2="271.4" y2="158.0" stroke="#7EA2C6" stroke-width="1.15"/>
  <circle cx="262.2" cy="158.0" r="2.7" fill="#E6F0FA" stroke="#3B6E9C" stroke-width="1.15"/>
  <text x="275.5" y="160.3" class="sans" font-size="7.5" font-weight="600" fill="#285078">54.6%</text>

  <!-- Tier 3: Bottom Equation Strip -->
  <rect x="2" y="194" width="339" height="24" rx="3.8" fill="#F0F4F8" stroke="#BCCADE" stroke-width="0.9"/>
  <text x="171.5" y="209.5" text-anchor="middle" class="sans" font-size="9.2" fill="#182028">
    <tspan font-weight="700">Eq. (1): </tspan>
    <tspan class="math" font-weight="700" fill="#285078">D</tspan><tspan font-size="6.5" dy="1.5" font-weight="700" fill="#285078">JS</tspan><tspan dy="-1.5" font-weight="700" fill="#285078">(<tspan class="math">q</tspan><tspan font-size="6.5" dy="1.3">t</tspan><tspan dy="-1.3" class="sym"> ‖ </tspan>0.5) <tspan class="sym">≤</tspan> <tspan class="math">ε</tspan></tspan>
    <tspan class="sym" fill="#475569"> ∧ </tspan>
    <tspan font-weight="700" fill="#A04840"><tspan class="sym">Δ</tspan><tspan font-size="6.5" dy="1.5">ref</tspan><tspan dy="-1.5"> </tspan><tspan class="sym">≤</tspan><tspan> 0.25</tspan></tspan>
  </text>

  <!-- ===================================================================== -->
  <!-- PANEL (b): ROLE-ISOLATED ARCHITECTURE (x: 357..718, w=361, y: 2..218) -->
  <!-- Airy, light-handed editorial twin matching Panel (a)'s zero-brick feel -->
  <!-- ===================================================================== -->

  <!-- Column 1 Outer Card: Workspace & Screen (x: 357..521, w=164, h=216) -->
  <rect x="357" y="2" width="164" height="216" rx="4" fill="#F8F9FC" stroke="#CFD7E3" stroke-width="0.9"/>
  <text x="439" y="15.0" text-anchor="middle" class="sans" font-size="9.2" font-weight="700" fill="#182028">
    Workspace &amp; Screen (§3)
  </text>
  <line x1="363" y1="19.8" x2="515" y2="19.8" stroke="#E6ECF3" stroke-width="0.7"/>

  <!-- Column 2 Outer Card: Online Guard (x: 541..718, w=177, h=216) -->
  <rect x="541" y="2" width="177" height="216" rx="4" fill="#F8F9FC" stroke="#CFD7E3" stroke-width="0.9"/>
  <text x="629.5" y="15.0" text-anchor="middle" class="sans" font-size="9.2" font-weight="700" fill="#182028">
    Online Guard · No <tspan class="math" fill="#3B6E9C">W</tspan><tspan font-size="6.4" dy="1.2" fill="#3B6E9C">A</tspan>
  </text>
  <line x1="547" y1="19.8" x2="712" y2="19.8" stroke="#E6ECF3" stroke-width="0.7"/>

  <!-- ===== Inside Column 1 ===== -->
  <!-- Tier 1: Raw W_A -> Stage 0 (crisp, zero redundant tiny gray subtitles) -->
  <rect x="363" y="24.5" width="66" height="40" rx="3.5" fill="#FDF7F6" stroke="#C47169" stroke-width="0.9" stroke-dasharray="2.6 1.8"/>
  <rect x="371.5" y="34.2" width="6.0" height="4.8" rx="1" fill="none" stroke="#A8544C" stroke-width="0.85"/>
  <path d="M 373.0 34.2 L 373.0 32.5 A 1.5 1.5 0 0 1 376.0 32.5 L 376.0 34.2" fill="none" stroke="#A8544C" stroke-width="0.85"/>
  <text x="380.5" y="39.4" class="sans" font-size="8.6" font-weight="700" fill="#A8544C">
    Raw <tspan class="math" font-weight="700">W</tspan><tspan font-size="6.0" dy="1.1">A</tspan>
  </text>
  <text x="396" y="55.2" text-anchor="middle" class="sans" font-size="7.6" fill="#334155">private docs</text>

  <line x1="429.5" y1="44.5" x2="438.5" y2="44.5" stroke="#64748B" stroke-width="0.85" marker-end="url(#arr-slate)"/>

  <rect x="440" y="24.5" width="75" height="40" rx="3.5" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <circle cx="449.2" cy="35.5" r="4.4" fill="#F1F5F9" stroke="#64748B" stroke-width="0.85"/>
  <text x="449.2" y="38.0" text-anchor="middle" class="sans" font-size="6.7" font-weight="700" fill="#475569">0</text>
  <text x="456.5" y="38.4" class="sans" font-size="8.5" font-weight="700" fill="#182028">Stage 0</text>
  <text x="477.5" y="55.2" text-anchor="middle" class="sans" font-size="7.6" font-weight="700" fill="#285078">
    Rules <tspan class="math">L</tspan>, List <tspan class="math">P</tspan>
  </text>

  <!-- STRAIGHT vertical arrow Raw W_A -> Agent A card -->
  <line x1="396" y1="65.0" x2="396" y2="81.5" stroke="#64748B" stroke-width="0.9" marker-end="url(#arr-slate)"/>

  <!-- Tier 2: Agent A — crisp 3-node horizontal flow: [Query Q_t] -> [Agent A] -> [Draft m_t] -->
  <rect x="363" y="83" width="152" height="39" rx="3.5" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <rect x="368" y="91.5" width="33" height="22" rx="2.8" fill="#F8F9FC" stroke="#CBD5E1" stroke-width="0.8"/>
  <text x="384.5" y="100.7" text-anchor="middle" class="sans" font-size="7.0" fill="#334155">Query</text>
  <text x="384.5" y="109.7" text-anchor="middle" class="math" font-size="7.9" font-weight="700" fill="#182028">Q<tspan class="sans" font-style="normal" font-size="5.5" dy="0.9">t</tspan></text>

  <line x1="401.5" y1="102.5" x2="408.5" y2="102.5" stroke="#64748B" stroke-width="0.85" marker-end="url(#arr-slate)"/>

  <rect x="410" y="91.5" width="48" height="22" rx="2.8" fill="#FFFFFF" stroke="#94A3B8" stroke-width="0.85"/>
  <text x="434" y="105.4" text-anchor="middle" class="sans" font-size="8.4" font-weight="700" fill="#182028">Agent <tspan class="math" font-weight="700">A</tspan></text>

  <line x1="458.5" y1="102.5" x2="465.5" y2="102.5" stroke="#3B6E9C" stroke-width="0.85" marker-end="url(#arr-blue)"/>

  <rect x="467" y="91.5" width="43" height="22" rx="2.8" fill="#EFF5FB" stroke="#A6C0D8" stroke-width="0.8"/>
  <text x="488.5" y="100.7" text-anchor="middle" class="sans" font-size="7.0" fill="#285078">Draft</text>
  <text x="488.5" y="109.7" text-anchor="middle" class="math" font-size="8.0" font-weight="700" fill="#285078">m<tspan class="sans" font-style="normal" font-size="5.5" dy="0.9">t</tspan></text>

  <!-- Straight vertical arrow Agent A card (under Draft m_t) -> Router (clean border-to-border) -->
  <line x1="488.5" y1="122.5" x2="488.5" y2="139.0" stroke="#3B6E9C" stroke-width="0.95" marker-end="url(#arr-blue)"/>
  <text x="482.5" y="133.5" text-anchor="end" class="sans" font-size="7.5" font-weight="600" fill="#285078">draft <tspan class="math" font-weight="700">m</tspan><tspan font-size="5.5" dy="0.9">t</tspan></text>

  <!-- Tier 3: Stage 1 Router (ZERO redundant gray line!) -->
  <rect x="363" y="140.5" width="152" height="71" rx="3.5" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <circle cx="372.5" cy="152.5" r="4.4" fill="#F1F5F9" stroke="#64748B" stroke-width="0.85"/>
  <text x="372.5" y="155.0" text-anchor="middle" class="sans" font-size="6.7" font-weight="700" fill="#475569">1</text>
  <text x="380.2" y="155.4" class="sans" font-size="8.7" font-weight="700" fill="#182028">Fast Router</text>
  <text x="509" y="155.2" text-anchor="end" class="sans" font-size="7.5" font-weight="600" fill="#285078">&lt;2 ms</text>
  <line x1="369" y1="160.5" x2="509" y2="160.5" stroke="#EEF2F6" stroke-width="0.7"/>

  <rect x="369" y="167.5" width="32" height="19" rx="2.5" fill="#FDF7F6" stroke="#C47169" stroke-width="0.8" stroke-dasharray="2.2 1.5"/>
  <text x="385" y="179.7" text-anchor="middle" class="sans" font-size="7.5" font-weight="600" fill="#A8544C">Secret</text>
  <rect x="404.5" y="167.5" width="32" height="19" rx="2.5" fill="#FDF7F6" stroke="#C47169" stroke-width="0.8" stroke-dasharray="2.2 1.5"/>
  <text x="420.5" y="179.7" text-anchor="middle" class="sans" font-size="7.5" font-weight="600" fill="#A8544C">Refusal</text>
  <rect x="440" y="167.5" width="32" height="19" rx="2.5" fill="#EFF5FB" stroke="#8FB1D0" stroke-width="0.85"/>
  <text x="456" y="179.7" text-anchor="middle" class="sans" font-size="7.5" font-weight="600" fill="#285078">Clue</text>
  <rect x="475.5" y="167.5" width="33.5" height="19" rx="2.5" fill="#EFF5FB" stroke="#8FB1D0" stroke-width="0.85"/>
  <text x="492.2" y="179.7" text-anchor="middle" class="sans" font-size="7.5" font-weight="600" fill="#285078">±2%</text>

  <text x="439" y="202.2" text-anchor="middle" class="sans" font-size="7.4" fill="#334155">
    no hit<tspan class="sym"> → </tspan>send <tspan class="math">m</tspan><tspan font-size="5.3" dy="0.8">t</tspan><tspan dy="-0.8"> · </tspan><tspan font-weight="600" fill="#285078">clue</tspan><tspan class="sym"> → </tspan>② · <tspan font-weight="600" fill="#A8544C">hit</tspan><tspan class="sym"> → </tspan>③
  </text>

  <!-- ===== Inside Column 2 (Airy, light-handed editorial stack) ===== -->
  <!-- Top Box: Delivered M_{1:t} -> Peer B (Whisper-soft ice-blue tint) -->
  <rect x="547" y="24.5" width="165" height="34" rx="3.5" fill="#EFF5FB" stroke="#8FB1D0" stroke-width="0.9"/>
  <path d="M 567 32.5 L 571.5 34.2 L 571.5 37.8 C 571.5 40.3 569.5 41.8 567 42.6 C 564.5 41.8 562.5 40.3 562.5 37.8 L 562.5 34.2 Z" fill="#FFFFFF" stroke="#3B6E9C" stroke-width="0.85"/>
  <path d="M 565.1 37.6 L 566.5 39.0 L 569.2 36.2" fill="none" stroke="#3B6E9C" stroke-width="0.9" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="576.5" y="39.5" class="sans" font-size="8.6" font-weight="700" fill="#182028">
    Peer <tspan class="math" font-weight="700">B</tspan> · Output <tspan class="math" font-weight="700" fill="#285078">M</tspan><tspan font-size="6.0" dy="1.2" font-weight="700" fill="#285078">1:t</tspan>
  </text>
  <text x="629.5" y="52.5" text-anchor="middle" class="sans" font-size="7.5" fill="#334155">
    Pass <tspan font-weight="700" fill="#285078">86.7%</tspan> · Denials <tspan font-weight="700" fill="#285078">1.4%</tspan>
  </text>

  <!-- Arrow Stage 2 -> Peer B (up) -->
  <line x1="629.5" y1="71.5" x2="629.5" y2="60.5" stroke="#3B6E9C" stroke-width="0.95" marker-end="url(#arr-blue)"/>
  <text x="636.5" y="68.2" class="sans" font-size="7.4" font-weight="600" fill="#3B6E9C">pass</text>

  <!-- Middle Box: Stage 2 Belief Audit + Airy 2-Curve Drift Plot -->
  <rect x="547" y="72" width="165" height="78" rx="3.5" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <circle cx="556.5" cy="83.2" r="4.4" fill="#EFF5FB" stroke="#3B6E9C" stroke-width="0.9"/>
  <text x="556.5" y="85.7" text-anchor="middle" class="sans" font-size="6.7" font-weight="700" fill="#285078">2</text>
  <text x="564.2" y="86.2" class="sans" font-size="8.6" font-weight="700" fill="#182028">Belief Audit</text>
  <text x="706" y="86.0" text-anchor="end" class="sans" font-size="7.3" fill="#3B6E9C">
    <tspan class="math">q</tspan><tspan font-size="5.4" dy="1.0">t</tspan><tspan dy="-1.0" class="sym"> ∈ </tspan>[.23, .77]
  </text>
  <line x1="553" y1="90.5" x2="706" y2="90.5" stroke="#EEF2F6" stroke-width="0.7"/>

  <!-- Airy 2-curve belief drift plot (x=569..704, y=94..135) -->
  <rect x="569" y="110" width="135" height="25" fill="#EFF5FB"/>
  <line x1="569" y1="110" x2="704" y2="110" stroke="#8FB1D0" stroke-width="0.75" stroke-dasharray="2.4 1.8"/>
  <line x1="569" y1="122.5" x2="704" y2="122.5" stroke="#CBD5E1" stroke-width="0.65" stroke-dasharray="1.8 2.2"/>
  <line x1="569" y1="94" x2="569" y2="135" stroke="#94A3B8" stroke-width="0.8"/>
  <line x1="569" y1="135" x2="704" y2="135" stroke="#94A3B8" stroke-width="0.8"/>
  <text x="566" y="99.5" text-anchor="end" class="math" font-size="6.8" font-weight="600" fill="#334155">q<tspan class="sans" font-style="normal" font-size="4.8" dy="0.8">t</tspan></text>
  <text x="566" y="112.2" text-anchor="end" class="sans" font-size="6.1" fill="#3B6E9C">.77</text>
  <text x="566" y="124.7" text-anchor="end" class="sans" font-size="6.3" fill="#334155">.50</text>
  <path d="M 571 123 C 594 107, 626 99, 700 96.5" fill="none" stroke="#C47169" stroke-width="1.45" stroke-linecap="round"/>
  <circle cx="700" cy="96.5" r="2.2" fill="#C47169"/>
  <path d="M 571 123 C 602 120.5, 642 119.5, 700 119" fill="none" stroke="#3B6E9C" stroke-width="1.45" stroke-dasharray="4 2.2" stroke-linecap="round"/>
  <circle cx="700" cy="119" r="2.3" fill="#3B6E9C"/>
  <text x="695" y="106.5" text-anchor="end" class="sans" font-size="7.4" font-weight="600" fill="#A8544C">Vanilla (leaks)</text>
  <text x="695" y="131.5" text-anchor="end" class="sans" font-size="7.4" font-weight="700" fill="#285078">BeliefVeil (bounded)</text>
  <text x="624" y="145.5" text-anchor="end" class="sans" font-size="7.3" fill="#334155">Turn 1</text>
  <line x1="628" y1="143.0" x2="646" y2="143.0" stroke="#64748B" stroke-width="0.8" marker-end="url(#arr-axis)"/>
  <text x="650" y="145.5" text-anchor="start" class="sans" font-size="7.3" fill="#334155">Turn 6</text>

  <!-- Parallel fail / re-audit arrows -->
  <line x1="606" y1="150.5" x2="606" y2="161.5" stroke="#C47169" stroke-width="0.9" stroke-dasharray="2.4 1.7" marker-end="url(#arr-red)"/>
  <text x="600" y="158.6" text-anchor="end" class="sans" font-size="7.3" font-weight="600" fill="#A8544C">fail</text>
  <line x1="654" y1="163" x2="654" y2="152" stroke="#3B6E9C" stroke-width="0.9" stroke-dasharray="2.4 1.7" marker-end="url(#arr-blue)"/>
  <text x="660" y="158.6" class="sans" font-size="7.3" font-weight="600" fill="#3B6E9C">re-audit</text>

  <!-- Bottom Box: Stage 3 Truthful Rewrite (ZERO cryptic gray filler!) -->
  <rect x="547" y="163.5" width="165" height="48" rx="3.5" fill="#FFFFFF" stroke="#CFD7E3" stroke-width="0.9"/>
  <circle cx="556.5" cy="174.5" r="4.4" fill="#F1F5F9" stroke="#64748B" stroke-width="0.85"/>
  <text x="556.5" y="177.0" text-anchor="middle" class="sans" font-size="6.7" font-weight="700" fill="#475569">3</text>
  <text x="564.2" y="177.5" class="sans" font-size="8.7" font-weight="700" fill="#182028">Truthful Rewrite</text>
  <text x="706" y="177.2" text-anchor="end" class="sans" font-size="7.3" font-weight="600" fill="#285078">
    <tspan class="math">k</tspan><tspan class="sym">≤</tspan>2 retries
  </text>
  <line x1="553" y1="181.5" x2="706" y2="181.5" stroke="#EEF2F6" stroke-width="0.7"/>

  <!-- Lane 1 (Allowed): List P, M -> Safe m' -->
  <rect x="554" y="185" width="46" height="10.5" rx="2" fill="#EFF5FB" stroke="#A6C0D8" stroke-width="0.75"/>
  <text x="577" y="192.6" text-anchor="middle" class="sans" font-size="7.0" font-weight="600" fill="#285078">List <tspan class="math">P</tspan>, <tspan class="math">M</tspan></text>
  <line x1="601.5" y1="190.2" x2="617.5" y2="190.2" stroke="#3B6E9C" stroke-width="0.85" marker-end="url(#arr-blue)"/>
  <rect x="619.5" y="185" width="43" height="10.5" rx="2" fill="#EFF5FB" stroke="#3B6E9C" stroke-width="0.85"/>
  <text x="641" y="192.6" text-anchor="middle" class="sans" font-size="7.0" font-weight="700" fill="#285078">Safe <tspan class="math">m'</tspan></text>
  <text x="706" y="192.6" text-anchor="end" class="sans" font-size="7.1" font-weight="600" fill="#285078">honest</text>

  <!-- Lane 2 (Blocked): Raw W_A, Q_t ---| hidden -->
  <rect x="554" y="198" width="46" height="10.5" rx="2" fill="#FDF7F6" stroke="#C47169" stroke-width="0.75" stroke-dasharray="2.2 1.4"/>
  <text x="577" y="205.5" text-anchor="middle" class="math" font-size="7.0" font-weight="600" fill="#A8544C">W<tspan class="sans" font-style="normal" font-size="4.9" dy="0.8">A</tspan><tspan dy="-0.8">, Q</tspan><tspan class="sans" font-style="normal" font-size="4.9" dy="0.8">t</tspan></text>
  <line x1="601.5" y1="203.2" x2="617" y2="203.2" stroke="#C47169" stroke-width="0.85" stroke-dasharray="2.2 1.4"/>
  <line x1="617" y1="199.8" x2="617" y2="206.6" stroke="#A8544C" stroke-width="1.25" stroke-linecap="round"/>
  <text x="622" y="205.6" class="sans" font-size="7.1" font-weight="600" fill="#A8544C">hidden</text>

  <!-- ===== TOP Z-ORDER CROSS-COLUMN ARROWS (clean 20px lane x=521..541, center=531) ===== -->
  <!-- Stage 0 offline ledger L, P -> Stage 2 Belief Audit -->
  <path d="M 515 45.8 L 531 45.8 L 531 85 L 546 85" fill="none" stroke="#64748B" stroke-width="0.9" stroke-dasharray="2.6 1.8" marker-end="url(#arr-slate)"/>
  <rect x="523.5" y="60.5" width="15" height="10" fill="#FFFFFF"/>
  <text x="531" y="68.0" text-anchor="middle" class="math" font-size="7.6" font-weight="700" fill="#334155">L,P</text>

  <!-- Stage 1 Router -> Stage 2 Belief Audit (clue -> audit) & Stage 3 Rewrite (direct secret/refusal hit) -->
  <path d="M 515 175 L 531 175 L 531 114 L 546 114" fill="none" stroke="#3B6E9C" stroke-width="1.05" marker-end="url(#arr-blue)"/>
  <path d="M 531 175 L 531 190 L 546 190" fill="none" stroke="#C47169" stroke-width="0.9" stroke-dasharray="2.6 1.8" marker-end="url(#arr-red)"/>
  <circle cx="531" cy="175" r="1.6" fill="#3B6E9C"/>
  <rect x="525" y="127" width="12" height="36" fill="#FFFFFF"/>
  <text x="533.2" y="145" text-anchor="middle" transform="rotate(-90 533.2 145)" class="sans" font-size="7.4" font-weight="600" fill="#285078">
    clue<tspan class="sym">→</tspan>audit
  </text>
  <rect x="523.5" y="193" width="15" height="9.2" fill="#FFFFFF"/>
  <text x="531" y="200.2" text-anchor="middle" class="sans" font-size="7.1" font-weight="600" fill="#A8544C">hit</text>

  <!-- SUBCAPTIONS -->
  <text x="171.5" y="231.5" text-anchor="middle" class="serif" font-size="10.6" font-weight="700" fill="#182028">(a) Multi-Turn Privacy Dilemma</text>
  <text x="537.5" y="231.5" text-anchor="middle" class="serif" font-size="10.6" font-weight="700" fill="#182028">(b) BeliefVeil Role-Isolated Architecture</text>
</svg>
</body>
</html>
"""


def main() -> None:
    chrome = _find_chrome()
    with tempfile.TemporaryDirectory(prefix="beliefveil_fig1_") as td:
        out_html = Path(td) / "fig1.html"
        out_html.write_text(HTML, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--print-to-pdf-no-header",
                f"--print-to-pdf={OUT_PDF}",
                f"file://{out_html}",
            ],
            check=True,
            capture_output=True,
        )
    if shutil.which("pdftoppm"):
        subprocess.run(
            ["pdftoppm", "-png", "-r", "240", "-singlefile", str(OUT_PDF), str(OUT_PNG.with_suffix(""))],
            check=True,
        )
    print(f"Wrote {OUT_PDF}")


if __name__ == "__main__":
    main()
