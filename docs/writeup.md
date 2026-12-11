# Skyppy Product & AI Engineering Write-Up

## 1. How to Prevent the Chatbot from Giving Wrong Refund Information

Refund policies are high-stakes: a hallucinated amount, wrong eligibility window, or invented timeline creates financial liability and customer frustration. To guarantee the Skyppy support assistant never fabricates refund terms, I would enforce five layered safeguards:

1. **Strict Grounding + Abstention Gate:** Retrieve only from the versioned, human-approved FAQ/policy store (`skyppy_faqs.json`) and apply a calibrated similarity threshold (`min_score = 0.14`). If retrieval confidence is low or the LLM outputs `NOT_IN_DOCUMENT`, the system immediately abstains and offers a human-agent handoff rather than generating a plausible guess.
2. **Deterministic Policy Parameters & Zero-Temperature Decoding:** Run the generator at `temperature = 0.0` with a strict system prompt forbidding extrapolation, arithmetic estimation, or external knowledge. Every answer must cite the exact `FAQ-ID` (`FAQ-11`, `FAQ-12`, `FAQ-09`) beneath the message so users and QA reviewers can verify the source in one glance.
3. **Rule-Based Post-Generation Verifier (Numeric & Entity Guard):** Before returning any response that mentions refunds, currency (`₹`), or timeframes (`days`, `hours`, `%`), run a lightweight regex/assertion check verifying that every extracted number and fee (`₹40`, `₹120`, `₹5,000`, `₹50,000`, `5–7 business days`, `48 hours`, `30 minutes`) appears verbatim in the cited source FAQ chunk. Any mismatch triggers an automatic fallback to the verbatim FAQ text or human handoff.
4. **Separate Policy Lookup from Account-Specific Adjudication:** General policy questions ("How long do refunds take?") are answered from the static FAQ, whereas account-specific refund eligibility ("Is my order #SKY123 eligible for a delay refund?") is never guessed by the LLM—it either routes to a deterministic order-status tool/API or escalates to a human agent with order context attached.
5. **Continuous Regression Testing:** Maintain a golden evaluation suite (like our 10-question test table, expanded with adversarial refund edge cases such as partial cancellations, COD refunds, and prohibited-item forfeitures) run on every prompt, model, or FAQ update.

---

## 2. One Feature to Add to the Courier Flow to Reduce Customer Support Calls

### Feature: **Live Pre-Booking Eligibility & Volumetric Weight Estimator (with Pickup Window Lock)**

**What it is:** An interactive inline check inside **Screen 2 (Parcel Details)** and **Screen 3 (Price & Delivery Time)** that:
- Automatically computes **volumetric weight** (`L × W × H ÷ 5000`) alongside dead weight, clearly showing which one is billed and flagging **over-limit parcels (>25 kg or >60×50×50 cm)** *before* checkout.
- Runs a quick **1-tap Prohibited Item & Packaging Checklist** (e.g., warning against standalone lithium-ion batteries, liquids, or unsealed boxes) before the pickup agent arrives.
- Displays the **exact guaranteed delivery date** and **free cancellation/reschedule countdown** on the live tracking screen.

**Why it reduces support calls:**
1. **Eliminates "Surprise Surcharge" & Pickup Rejection Calls:** Most courier support tickets happen when a rider rejects a parcel at the doorstep (prohibited item, unsealed box, or >25 kg) or when the customer is confused why a light, bulky box was billed at volumetric weight. Surfacing the exact billable weight and limits during booking prevents these failures upfront.
2. **Prevents "Where Is My Rider / Can I Cancel?" Calls:** Showing the live pickup-agent dispatch status alongside the exact free-cancellation cutoff (`₹0` before dispatch vs. `₹40` after dispatch) lets users self-serve reschedules or cancellations in-app instead of calling support.
