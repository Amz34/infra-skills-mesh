---
name: ai-monetization-playbook
description: Use when hunting AI opportunities, offers, or sprints.
version: 1.0.0
author: Aamir Zameer
license: MIT
---

# AI Monetization & Opportunity-to-Client Playbook

Operationalize the 6-Model × 8-Step AI monetization workflow on top of our existing VM
infrastructure. Pair with `monetization-offer-gating` (for hard R1–R10 sellability
gates in `~/ops/monetize/`) and `gtm-signal-outreach` (draft-only / LinkedIn safety).

## 1. Choose 1 Model (Avoid Spreading Across 6)
- **Consultant (`$1.5k–$10k`)** -> fastest to cash; spot 1 repeated problem -> spin off **AI Agency (`$1.5k–$8k/mo`)**.
- **Niche Training (`$300–$5k` / `$2.5k–$15k/day`)**, **Micro-SaaS (`$50–$20k MRR`)**, **Content Creator**, **In-House Champion**.
- **Rule:** Never start an agency cold; earn the delivery system from consulting calls first.

## 2. Hunt Proven Opportunities (Skip Blank-Page Brainstorming)
1. **5 Hunting Grounds:** Dead Product Hunt (`2017–2019` high upvotes), abandoned GitHub (`1k+` stars), Chrome Web Store (`4.5+` stars, stale -> add AI layer), plateaued Indie Hackers tools, recurring Reddit/forum complaints.
2. **4 Qualification Filters:** ≥10 named public complaints · measurable time/money loss · budget + uncrowded · shippable ≤30 days.
3. Run the verbatim Market Research Prompt in `references/prompts-and-templates.md` via web search or `lean-browser` / `impfetch`, then message the exact complainers as design partners.

## 3. Package Outcomes, Never Tools
- **Formula:** `I help [specific WHO ≤20 words] get [measurable NUMBER] using [system].`
- **Hard Guardrail:** Omit tool/framework names (`Vapi`, `n8n`, `GPT`, `Hermes`, `RAG`) from buyer-facing offer titles and quotes; keep tool names strictly in internal delivery specs (`monetization-offer-gating` internal ledger).
- **4-Point Test:** Specific · Measurable · Fast (first result ≤14 days) · De-risked (48h micro-MVP demo / pilot).
- **3 Tiers:** Starter Build (1 workflow, fixed) -> Core System (3 builds + training) -> Monthly Retainer (`setup fee + monthly`).

## 4. Price by Value Fraction & Climb the Ladder
- Price = `1/2` to `1/8` of client value created (bake tool/API costs in; hourly billing for advisory calls only).
- **Stage 0:** Max **2–3 free/pilot clients** with a hard calendar deadline -> collect written testimonial + before/after number -> raise to market rate -> raise whenever close rate is near 100% or calendar fills.
- Quote the number, then stop talking.

## 5. First 5 Clients & Personal Brand Catalyst
- **Proof in 1 Weekend:** Noise-free 1-page site (6 items) + 7-slide pitch deck + 1 pre-built **sample deliverable** (e.g., `.xer` DCMA audit or site teardown before they hire you).
- **Clients 1–5:** 10–20 warm contacts (non-pitch ask + single-bubble forwardable WhatsApp intro) -> 200 targeted Google Maps / LinkedIn / directory accounts -> **2–3 min personalized Loom-hack teardown video** (`lean-browser` + `hyperframes` + `voice-studio` `:3900`).
- **Discovery Call:** 30-min free workflow audit -> 60-sec proposal prompt -> 30% retainer pitch on delivery.
- **30-Day Rhythm:** W1 Model/Niche/Offer · W2 Pricing/Site/Deck/Sample · W3 20 Warm Msgs + Intros · W4 Deliver + Metric + Testimonial.

## Production Scripts
- `python3 /home/ubuntu/ops/monetize/buyer_copy_lint.py --build` — lints outcome-only buyer copy (0 tool names) and regenerates `buyer_offer_catalog.{json,md}`.
- `python3 /home/ubuntu/ops/scripts/loom_hack_audit.py --url <URL> --niche ksa_smb_p6 --send-tg` — generates 1280×720 Loom-hack teardown video + 1-page audit + draft outreach pack.

## References
- `references/prompts-and-templates.md` — Verbatim Market Research Prompt, 60s Proposal Prompt, Warm/Cold/Breakup scripts, and 3 Objection counters.
- `references/new-ideas-and-infra-map.md` — 12 ready-to-launch product/agency/SaaS plays mapped to exact repos, MCPs, and live portals on this host.
