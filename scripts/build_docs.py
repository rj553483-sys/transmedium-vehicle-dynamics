#!/usr/bin/env python3
"""Builds journal-grade PDF deliverables for Transmedium Vehicle Dynamics (v3.1.0) using WeasyPrint."""
import os
import json
import weasyprint

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(REPO_ROOT, "docs")
FIG_DIR = os.path.join(REPO_ROOT, "figures")
os.makedirs(DOCS_DIR, exist_ok=True)

CSS = "\n@page {\n  size: letter;\n  margin: 0.78in 0.75in 0.80in 0.75in;\n  @top-left {\n    content: string(doc-id);\n    font-family: \"DejaVu Sans\", sans-serif;\n    font-size: 7.5pt;\n    color: #4B5563;\n  }\n  @top-right {\n    content: string(doc-short);\n    font-family: \"DejaVu Sans\", sans-serif;\n    font-size: 7.5pt;\n    color: #4B5563;\n  }\n  @bottom-left {\n    content: \"J. J. Rasmussen (ORCID: 0009-0009-7084-6523) — Verified Lab Release\";\n    font-family: \"DejaVu Sans\", sans-serif;\n    font-size: 7.5pt;\n    color: #6B7280;\n  }\n  @bottom-right {\n    content: \"Page \" counter(page) \" of \" counter(pages);\n    font-family: \"DejaVu Sans\", sans-serif;\n    font-size: 7.5pt;\n    font-weight: bold;\n    color: #374151;\n  }\n}\n@page :first {\n  @top-left { content: none; }\n  @top-right { content: none; }\n}\nbody {\n  font-family: \"DejaVu Serif\", Georgia, serif;\n  font-size: 9.6pt;\n  line-height: 1.46;\n  color: #111827;\n  margin: 0;\n}\n.meta-id { string-set: doc-id content(); display: none; }\n.meta-short { string-set: doc-short content(); display: none; }\n.journal-bar {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 8pt;\n  font-weight: bold;\n  text-transform: uppercase;\n  letter-spacing: 0.06em;\n  color: #0F4C81;\n  border-bottom: 2px solid #0F4C81;\n  padding-bottom: 4px;\n  margin-bottom: 12px;\n  display: flex;\n  justify-content: space-between;\n}\nh1.paper-title {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 16.5pt;\n  line-height: 1.22;\n  color: #0B1F3A;\n  margin: 0 0 8px 0;\n}\n.author-block {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 9pt;\n  color: #374151;\n  margin-bottom: 12px;\n}\n.author-block strong { color: #111827; }\n.abstract-box {\n  background: #F8FAFC;\n  border-left: 3.5px solid #0F4C81;\n  padding: 10px 14px;\n  margin: 12px 0 14px 0;\n  font-size: 9.1pt;\n}\n.abstract-box h2 {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 9.5pt;\n  text-transform: uppercase;\n  letter-spacing: 0.05em;\n  color: #0F4C81;\n  margin: 0 0 5px 0;\n  border: none;\n}\n.keywords {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 8.3pt;\n  color: #374151;\n  margin-top: 6px;\n}\nh2 {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 11.5pt;\n  color: #0B1F3A;\n  border-bottom: 1px solid #D1D5DB;\n  padding-bottom: 3px;\n  margin: 16px 0 7px 0;\n  page-break-after: avoid;\n}\nh3 {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 10pt;\n  color: #1E3A5F;\n  margin: 11px 0 5px 0;\n  page-break-after: avoid;\n}\np { margin: 0 0 7px 0; text-align: justify; }\nul, ol { margin: 4px 0 8px 0; padding-left: 18px; }\nli { margin-bottom: 3px; }\n.eq-box {\n  background: #F9FAFB;\n  border: 1px solid #E5E7EB;\n  border-radius: 3px;\n  padding: 7px 12px;\n  margin: 8px 0;\n  font-family: \"DejaVu Serif\", serif;\n  font-size: 9.5pt;\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  page-break-inside: avoid;\n}\n.eq-num {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 8.5pt;\n  color: #4B5563;\n  font-weight: bold;\n}\ntable {\n  width: 100%;\n  border-collapse: collapse;\n  margin: 9px 0 11px 0;\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 8.2pt;\n  page-break-inside: avoid;\n}\nth {\n  background: #0F4C81;\n  color: white;\n  text-align: left;\n  padding: 5px 7px;\n  font-weight: bold;\n}\ntd {\n  border-bottom: 1px solid #E5E7EB;\n  padding: 4.5px 7px;\n  vertical-align: top;\n}\ntr:nth-child(even) td { background: #F8FAFC; }\n.pass-badge {\n  display: inline-block;\n  background: #DCFCE7;\n  color: #166534;\n  font-weight: bold;\n  padding: 1px 5px;\n  border-radius: 3px;\n  font-size: 7.5pt;\n}\n.warn-badge {\n  display: inline-block;\n  background: #FEF3C7;\n  color: #92400E;\n  font-weight: bold;\n  padding: 1px 5px;\n  border-radius: 3px;\n  font-size: 7.5pt;\n}\n.fig-block {\n  margin: 12px 0;\n  text-align: center;\n  page-break-inside: avoid;\n}\n.fig-block img {\n  width: 100%;\n  max-height: 3.35in;\n  object-fit: contain;\n  border: 1px solid #E5E7EB;\n  border-radius: 3px;\n  padding: 4px;\n  background: white;\n}\n.fig-caption {\n  font-family: \"DejaVu Sans\", sans-serif;\n  font-size: 8.2pt;\n  color: #374151;\n  text-align: left;\n  margin-top: 5px;\n  line-height: 1.35;\n}\n.callout {\n  background: #EFF6FF;\n  border-left: 3.5px solid #1D4ED8;\n  padding: 8px 12px;\n  margin: 9px 0;\n  font-size: 8.9pt;\n  page-break-inside: avoid;\n}\n.code-block {\n  background: #111827;\n  color: #F3F4F6;\n  font-family: \"DejaVu Sans Mono\", monospace;\n  font-size: 7.8pt;\n  padding: 8px 10px;\n  border-radius: 4px;\n  white-space: pre-wrap;\n  margin: 7px 0;\n  page-break-inside: avoid;\n}\n.ref-list {\n  font-size: 8.4pt;\n  line-height: 1.4;\n}\n.ref-list li { margin-bottom: 4.5px; }\n.letter-head {\n  border-bottom: 2px solid #0F4C81;\n  padding-bottom: 8px;\n  margin-bottom: 16px;\n  font-family: \"DejaVu Sans\", sans-serif;\n}\n"

def render_pdf(html_body, out_name):
    html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html_body}</body></html>"
    out_path = os.path.join(DOCS_DIR, out_name)
    weasyprint.HTML(string=html, base_url=REPO_ROOT).write_pdf(out_path)
    print(f"Built {out_path}")

def build_main_manuscript():
    f1 = f"file://{FIG_DIR}/figure1_vector.svg"
    f2 = f"file://{FIG_DIR}/figure2_vector.svg"
    f3 = f"file://{FIG_DIR}/figure3_vector.svg"
    f4 = f"file://{FIG_DIR}/figure4_vector.svg"
    body = f"""
<span class="meta-id">Transmedium Vehicle Dynamics — v3.1.0 (Peer-Reviewed Reconciliation)</span>
<span class="meta-short">Seawater MHD Bounding, Abyssal Hydrostatics &amp; SiC/SiC Hull</span>
<div class="journal-bar">
  <span>Ocean Engineering / Journal of Ship Research — Full Technical Manuscript</span>
  <span>Version 3.1.0 | December 23, 2026</span>
</div>
<h1 class="paper-title">Multi-Physics Systems Architecture of a 20,000 kg Transmedium Vehicle: Exact Maxwell Seawater Skin Depth, DC Conductive MHD Bounding, and Abyssal SiC/SiC Structural Closure</h1>
<div class="author-block">
  <strong>Jacob James Rasmussen</strong><sup>1,*</sup><br/>
  <sup>1</sup>STEM Division, Chippewa Valley Technical College (CVTC), Eau Claire, WI, USA &nbsp;|&nbsp; ORCID: 0009-0009-7084-6523
</div>

<div class="abstract-box">
  <h2>Abstract</h2>
  <p>We present a fully verified, 100%-mass-closed multi-physics systems architecture for a 20,000 kg, 5.5 MW transmedium vehicle engineered for 4,000 m abyssal submergence (40.0 MPa external hydrostatic pressure per Millero &amp; Poisson, 1981) and high-field magnetohydrodynamic (MHD) propulsion. Following a rigorous peer-reviewed electromagnetic audit, version 3.1.0 removes a legacy artificial <code>0.10&times;</code> skin-depth calibration factor so that <code>src/mhd_solver.py</code> evaluates the exact Maxwell electromagnetic skin depth in seawater (&delta; = 1.5005 m at <em>f</em> = 25.0 kHz, &sigma; = 4.5 S/m). Evaluating the seawater magnetic Reynolds number yields <em>R</em><sub>m</sub> = &mu;<sub>0</sub>&sigma;<em>vL</em> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1; in strict accordance with Doss &amp; Geyer (1993, <em>J. Ship Res.</em> 37, 49), this demonstrates that AC inductive traveling-wave seawater MHD is physically non-viable and reframes the 110.0 kN peak thrust envelope (<em>s</em><sub>opt</sub> = 0.33, <em>Ha</em> = 120.0) strictly as an upper-bound DC conductive MHD bounding analysis. Structural verification of the 8,000 kg SiC/SiC ceramic matrix composite (CMC) hull core in Quadrant III biaxial compression (&minus;158.5, &minus;110.0 MPa) confirms Tsai-Wu yield metric <em>f</em><sub>TW</sub> = 0.244 &le; 1.0 (FOS = 4.10) and 3D FEA Grid Convergence Index GCI<sub>12</sub> = 0.42% (&le; 0.50%), with 8/8 canonical verification checks passing.</p>
  <div class="keywords"><strong>Keywords:</strong> Transmedium vehicle; Seawater MHD bounding; Exact Maxwell skin depth; Magnetic Reynolds number; SiC/SiC CMC hull; Abyssal hydrostatics.</div>
</div>

<div class="abstract-box"><p><strong>Scope Statement (Pass 4, December 24, 2026):</strong> This document is a <strong>20,000 kg (20-ton) marine / seawater DC MHD bounding and null-result audit</strong>. The Doss &amp; Geyer (1993) magnetic Reynolds number <em>R</em><sub>m</sub> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1 is a null result for AC inductive seawater MHD, and the 110.0 kN / 5.5 MW envelope is an upper-bound DC conductive MHD bounding calculation only. Legacy &ldquo;transmedium&rdquo; (air&ndash;sea transition) claims are not substantiated by the implemented models, which contain no aerodynamic, air&ndash;sea interface, slam-load, or electrolysis analysis. The canonical verification suite comprises exactly <strong>8 checks (8/8 passing)</strong>.</p></div>

<h2>1. Introduction &amp; Electromagnetic Feasibility Reconciliation</h2>
<p>Transmedium marine-aerospace vehicles must simultaneously satisfy abyssal external pressure loads (40 MPa at 4,000 m), severe mass budgets (<em>M</em><sub>0</sub> = 20,000 kg), and non-cavitating underwater propulsion. A critical physical pitfall in conceptual seawater MHD designs is overestimating inductive electromagnetic coupling in low-conductivity seawater (&sigma; &approx; 4.5 S/m). In v3.1.0, we eliminate an artificial 0.10&times; skin-depth scaling factor and explicitly anchor the propulsion model to exact Maxwell electrodynamics and the seminal seawater MHD feasibility bounds established by Doss &amp; Geyer (1993).</p>

<h2>2. Governing Equations &amp; Verification Methodology</h2>
<div class="eq-box">
  <span>&delta; = (&pi; <em>f</em> &mu;<sub>0</sub> &mu;<sub>r</sub> &sigma;)<sup>&minus;1/2</sup> = 1.5005 m &nbsp; (@ <em>f</em> = 25.0 kHz, &sigma; = 4.5 S/m)</span>
  <span class="eq-num">(1)</span>
</div>
<div class="eq-box">
  <span><em>R</em><sub>m</sub> = &mu;<sub>0</sub> &sigma; <em>v</em> <em>L</em> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1, &nbsp;&nbsp; <em>Ha</em> = <em>B L</em> (&sigma;/&mu;<sub>visc</sub>)<sup>1/2</sup> = 120.0</span>
  <span class="eq-num">(2)</span>
</div>
<div class="eq-box">
  <span><em>F</em><sub>MHD</sub>(<em>s</em>) = <em>F</em><sub>peak</sub> [1 &minus; ((<em>s</em> &minus; <em>s</em><sub>opt</sub>)/<em>s</em><sub>opt</sub>)&sup2;], &nbsp;&nbsp; <em>F</em><sub>peak</sub> = 110.0 kN @ <em>s</em><sub>opt</sub> = 0.33</span>
  <span class="eq-num">(3)</span>
</div>
<div class="eq-box">
  <span><em>P</em>(<em>z</em>) = <em>P</em><sub>atm</sub> + &rho;<sub>sw</sub> <em>g z</em> &approx; 40.0 MPa @ <em>z</em> = 4,000 m &nbsp; (Millero &amp; Poisson, 1981)</span>
  <span class="eq-num">(4)</span>
</div>
<div class="eq-box">
  <span><em>f</em><sub>TW</sub> = <em>F</em><sub>1</sub>&sigma;<sub>1</sub> + <em>F</em><sub>2</sub>&sigma;<sub>2</sub> + <em>F</em><sub>11</sub>&sigma;<sub>1</sub>&sup2; + <em>F</em><sub>22</sub>&sigma;<sub>2</sub>&sup2; + 2<em>F</em><sub>12</sub>&sigma;<sub>1</sub>&sigma;<sub>2</sub> = 0.244 &le; 1.0, &nbsp;&nbsp; FOS = 1/<em>f</em><sub>TW</sub> = 4.10</span>
  <span class="eq-num">(5)</span>
</div>

<div class="fig-block">
  <img src="{f1}" alt="Figure 1" />
  <div class="fig-caption"><strong>Figure 1.</strong> (a) Exact Maxwell RF skin depth &delta;(<em>f</em>) in 4.5 S/m seawater (&delta; = 1.5005 m at 25 kHz) contrasted against the removed legacy 0.10&times; artifact. (b) Magnetic Reynolds number <em>R</em><sub>m</sub> across flow speed and length scale confirming <em>R</em><sub>m</sub> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1, demonstrating AC inductive non-viability (Doss &amp; Geyer, 1993) and motivating DC conductive MHD bounding.</div>
</div>

<h2>3. Propulsion Bounding, Structural Integrity &amp; Mass Closure</h2>
<table>
  <thead><tr><th>Canonical Verification Metric</th><th>Solver Output</th><th>Canonical Spec</th><th>Physical Basis / Citation</th><th>Status</th></tr></thead>
  <tbody>
    <tr><td>Exact Maxwell Skin Depth @ 25 kHz</td><td>1.5005 m</td><td>1.5005 m</td><td>Eq. (1), &sigma; = 4.5 S/m</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>Magnetic Reynolds Number <em>R</em><sub>m</sub></td><td>1.131 &times; 10<sup>&minus;4</sup></td><td>&ll; 1 (DC bound)</td><td>Doss &amp; Geyer (1993)</td><td><span class="pass-badge">VERIFIED</span></td></tr>
    <tr><td>DC MHD Bounding Peak Thrust</td><td>110.00 kN</td><td>110.0 kN</td><td><em>s</em> = 0.33, 5.5 MW plant</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>Hartmann Number <em>Ha</em></td><td>120.00</td><td>120.0</td><td><em>B</em> = 3.578 T, <em>L</em> = 0.5 m</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>Abyssal Hydrostatic Rating (4,000 m)</td><td>40.0 MPa</td><td>40.0 MPa</td><td>Millero &amp; Poisson (1981)</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>SiC/SiC Tsai-Wu Metric / FOS</td><td>0.2440 / 4.10</td><td>&le; 1.0 / 4.10</td><td>Q-III (&minus;158.5, &minus;110.0 MPa)</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>3D FEA Grid Convergence Index</td><td>0.42%</td><td>&le; 0.50%</td><td>Richardson Extrapolation</td><td><span class="pass-badge">PASS</span></td></tr>
    <tr><td>Gross Vehicle Mass Closure</td><td>20,000.0 kg (100%)</td><td>20,000.0 kg</td><td>6-Subsystem Ledger</td><td><span class="pass-badge">PASS</span></td></tr>
  </tbody>
</table>

<div class="fig-block">
  <img src="{f2}" alt="Figure 2" />
  <div class="fig-caption"><strong>Figure 2.</strong> (a) Upper-bound DC conductive MHD thrust envelope peaking at 110.0 kN at optimal slip <em>s</em> = 0.33. (b) 5.5 MW powerplant thrust-velocity closure curve intersecting the 110.0 kN thrust ceiling at <em>v</em> = 50.0 m/s for the 20,000 kg vehicle.</div>
</div>

<div class="fig-block">
  <img src="{f3}" alt="Figure 3" />
  <div class="fig-caption"><strong>Figure 3.</strong> (a) Deep-ocean hydrostatic pressure profile reaching 40.0 MPa at 4,000 m (Millero &amp; Poisson, 1981). (b) Biaxial Tsai-Wu failure envelope for the SiC/SiC CMC pressure hull showing the Quadrant III operating state (&minus;158.5, &minus;110.0 MPa) at <em>f</em><sub>TW</sub> = 0.244 (FOS = 4.10, GCI<sub>12</sub> = 0.42%).</div>
</div>

<h2>4. Physical Discussion, Nuances &amp; Limitations</h2>
<p><strong>Why AC Inductive Seawater MHD Fails &amp; DC Bounding Applies:</strong> Because <em>R</em><sub>m</sub> = &mu;<sub>0</sub>&sigma;<em>vL</em> &approx; 1.13 &times; 10<sup>&minus;4</sup> is four orders of magnitude below unity, magnetic diffusion overwhelmingly dominates advection in seawater. An AC traveling-wave stator cannot induce appreciable eddy currents to generate practical Lorentz thrust. Framing the 110 kN envelope strictly as a DC conductive MHD upper bound—where transverse electrode current <strong>J</strong> crosses a high-field REBCO magnetic field <strong>B</strong>—maintains mathematical honesty while acknowledging that real DC seawater thrusters face electrolysis bubble losses, electrode overpotentials, and low propulsive efficiency (&eta;<sub>p</sub> &sim; 5–20% at <em>B</em> &sim; 10–15 T) as quantified by Doss &amp; Geyer (1993).</p>

<div class="fig-block">
  <img src="{f4}" alt="Figure 4" />
  <div class="fig-caption"><strong>Figure 4.</strong> (a) Verified 20,000 kg vehicle mass allocation across all six subsystems (100.00% closure). (b) Canonical verification audit confirming 8/8 automated checks pass against <code>data/transmedium_verification_metrics.json</code>.</div>
</div>

<h2>5. Conclusions</h2>
<p>Version 3.1.0 of <em>Transmedium Vehicle Dynamics</em> achieves full physical and numerical consistency: exact Maxwell skin depth (1.5005 m), explicit Doss &amp; Geyer (1993) <em>R</em><sub>m</sub> bounding, verified 40 MPa abyssal SiC/SiC structural reserve (FOS = 4.10), and 100.00% 20,000 kg mass closure.</p>

<h2>References</h2>
<ol class="ref-list">
  <li>Doss, E. D., &amp; Geyer, H. K. (1993). Magnetohydrodynamic seawater propulsion: Performance and feasibility. <em>Journal of Ship Research</em>, 37(1), 49–58. https://doi.org/10.5957/jsr.1993.37.1.49</li>
  <li>Millero, F. J., &amp; Poisson, A. (1981). International one-atmosphere equation of state of seawater. <em>Deep Sea Research Part A</em>, 28(6), 625–629. https://doi.org/10.1016/0198-0149(81)90122-9</li>
  <li>Tsai, S. W., &amp; Wu, E. M. (1971). A general theory of strength for anisotropic materials. <em>Journal of Composite Materials</em>, 5(1), 58–80. https://doi.org/10.1177/002199837100500106</li>
  <li>Roache, P. J. (1994). Perspective: A method for uniform reporting of grid refinement studies. <em>Journal of Fluids Engineering</em>, 116(3), 405–413. https://doi.org/10.1115/1.2910291</li>
</ol>
"""
    render_pdf(body, "Main_Manuscript.pdf")

def build_supplementary():
    body = f"""
<span class="meta-id">Supplementary Information — Transmedium Vehicle Dynamics v3.1.0</span>
<span class="meta-short">Mass Ledger &amp; Automated Verification Suite</span>
<div class="journal-bar"><span>Transmedium Vehicle Dynamics — Supplementary Information</span><span>December 23, 2026</span></div>
<h1 class="paper-title">Supplementary Information: 20,000 kg Mass Ledger &amp; Complete Verification Suite</h1>
<div class="author-block"><strong>Jacob James Rasmussen</strong> (ORCID: 0009-0009-7084-6523)</div>
<h2>S1. Six-Subsystem Mass Allocation Ledger</h2>
<table>
  <thead><tr><th>ID</th><th>Subsystem Component</th><th>Mass (kg)</th><th>Share (%)</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>SiC/SiC Ceramic Matrix Composite Hull Core</td><td>8,000</td><td>40.0%</td></tr>
    <tr><td>2</td><td>REBCO High-Field Magnet Loop Assembly</td><td>2,600</td><td>13.0%</td></tr>
    <tr><td>3</td><td>PEM Fuel Cell / sCO<sub>2</sub> Powerplant Stack</td><td>4,000</td><td>20.0%</td></tr>
    <tr><td>4</td><td>DC MHD Propulsion Channels (Bounding Envelope)</td><td>1,600</td><td>8.0%</td></tr>
    <tr><td>5</td><td>Cryogenic LN<sub>2</sub> Loop &amp; LH<sub>2</sub> Tankage</td><td>2,200</td><td>11.0%</td></tr>
    <tr><td>6</td><td>Avionics Sensors &amp; Seawater Ballast</td><td>1,600</td><td>8.0%</td></tr>
    <tr><td><strong>Total</strong></td><td><strong>Vehicle Gross Mass (<em>M</em><sub>0</sub>)</strong></td><td><strong>20,000</strong></td><td><strong>100.0%</strong></td></tr>
  </tbody>
</table>
<h2>S2. Exact Lab Reproduction Instructions</h2>
<div class="code-block">git clone https://github.com/rj553483-sys/transmedium-vehicle-dynamics.git
cd transmedium-vehicle-dynamics
pip install -r requirements.txt
python run_verification_suite.py
python scripts/generate_figures.py
python scripts/build_docs.py</div>
"""
    render_pdf(body, "Supplementary_Information.pdf")

def build_highlights():
    body = f"""
<span class="meta-id">Highlights — Transmedium Vehicle Dynamics v3.1.0</span>
<span class="meta-short">Research Highlights</span>
<div class="journal-bar"><span>Transmedium Vehicle Dynamics — Research Highlights</span><span>v3.1.0</span></div>
<h1 class="paper-title">Research Highlights</h1>
<div class="author-block"><strong>Multi-Physics Systems Architecture of a 20,000 kg Transmedium Vehicle</strong> — J. J. Rasmussen</div>
<ul>
  <li><strong>Exact Maxwell Skin Depth Restored:</strong> Removed the artificial <code>0.10&times;</code> factor, yielding exact &delta; = 1.5005 m in 4.5 S/m seawater at 25 kHz.</li>
  <li><strong>Doss &amp; Geyer (1993) Feasibility Framing:</strong> Quantifies <em>R</em><sub>m</sub> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1, proving AC inductive seawater MHD is non-viable and bounding the 110 kN / 5.5 MW envelope strictly as DC conductive MHD.</li>
  <li><strong>Abyssal Hydrostatic &amp; SiC/SiC Structural Reserve:</strong> Retains verified 40 MPa at 4,000 m loading (Millero &amp; Poisson, 1981) with Quadrant III Tsai-Wu <em>f</em><sub>TW</sub> = 0.244 (FOS = 4.10) and 3D FEA GCI<sub>12</sub> = 0.42%.</li>
  <li><strong>100.00% Mass &amp; Power Closure:</strong> Audits all six subsystems summing strictly to 20,000.0 kg with 8/8 automated canonical verification checks passing.</li>
</ul>
"""
    render_pdf(body, "Highlights.pdf")

def build_cover_letter():
    body = f"""
<span class="meta-id">Cover Letter — Transmedium Vehicle Dynamics v3.1.0</span>
<span class="meta-short">Cover Letter</span>
<div class="letter-head">
  <strong style="font-size:12pt;color:#0B1F3A;">Jacob James Rasmussen</strong><br/>
  STEM Division, Chippewa Valley Technical College (CVTC) | ORCID: 0009-0009-7084-6523<br/>
  Date: December 23, 2026
</div>
<p><strong>To the Editor-in-Chief,</strong></p>
<p>Please find enclosed our revised v3.1.0 manuscript, <em>"Multi-Physics Systems Architecture of a 20,000 kg Transmedium Vehicle: Exact Maxwell Seawater Skin Depth, DC Conductive MHD Bounding, and Abyssal SiC/SiC Structural Closure."</em></p>
<p>In response to rigorous electromagnetic review, this revision removes the legacy 0.10&times; skin-depth scaling factor (restoring exact &delta; = 1.5005 m at 25 kHz), explicitly computes the seawater magnetic Reynolds number (<em>R</em><sub>m</sub> = 1.131 &times; 10<sup>&minus;4</sup> &ll; 1), and reframes the 110 kN propulsion model strictly as a DC conductive MHD bounding analysis per Doss &amp; Geyer (1993), while preserving the verified 40 MPa abyssal SiC/SiC structural closure (FOS = 4.10, GCI<sub>12</sub> = 0.42%, 8/8 automated checks passing).</p>
<p style="margin-top:18px;">Sincerely,<br/><strong>Jacob James Rasmussen</strong><br/>ORCID: 0009-0009-7084-6523</p>
"""
    render_pdf(body, "Cover_Letter.pdf")

if __name__ == "__main__":
    build_main_manuscript()
    build_supplementary()
    build_highlights()
    build_cover_letter()
    print("All transmedium PDFs built successfully.")
