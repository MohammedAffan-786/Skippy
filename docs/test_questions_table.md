# Skyppy Support Assistant — 10-Question Evaluation Results

The RAG assistant was evaluated against 10 test questions: **7 answerable** from the 15-FAQ knowledge base and **3 unanswerable** out-of-scope questions.

- **Retrieval threshold (`min_score`)**: `0.14` (TF-IDF unigram + bigram cosine similarity)
- **Result**: **10 / 10 passed** (100% citation accuracy on answerable questions; 100% refusal + human-agent handoff on unanswerable questions)

| # | Question | Expected | Answered? | Source FAQ | Similarity Score | Chatbot Response Summary | Handoff Offered? | Status |
|---|---|---|---|---|---|---|---|---|
| Q01 | How much does a standard parcel cost within 300 km and per extra kg? | Answerable (`FAQ-01`) | Yes | `FAQ-01` (Pricing) | 0.2427 | Standard starts at ₹99 (up to 1 kg, ≤300 km), ₹149 (301–800 km), ₹199 (>800 km); ₹35/kg extra; Express Air +₹120. | No | Pass |
| Q02 | What is the maximum weight and box size Skyppy accepts? | Answerable (`FAQ-04`) | Yes | `FAQ-04` (Weight Limits) | 0.3910 | Single parcels 100 g (0.1 kg) to 25 kg; max box size 60 × 50 × 50 cm. | No | Pass |
| Q03 | How is volumetric weight calculated? | Answerable (`FAQ-05`) | Yes | `FAQ-05` (Weight Limits) | 0.5844 | `(L × W × H in cm) ÷ 5000`; charged on the higher of actual or volumetric weight. | No | Pass |
| Q04 | How long does Express Air delivery take and what is the same-day pickup cutoff? | Answerable (`FAQ-06`) | Yes | `FAQ-06` (Delivery Times) | 0.3089 | Express Air takes 1–2 business days across major metro corridors; same-day pickup for orders before 2:00 PM local time. | No | Pass |
| Q05 | Can I cancel my booking after the pickup agent is dispatched? | Answerable (`FAQ-09`) | Yes | `FAQ-09` (Cancellations) | 0.4310 | Free before agent assignment / within 30 min; ₹40 dispatch fee after dispatch before pickup scan; cannot cancel in transit. | No | Pass |
| Q06 | How many days does a refund to my UPI or bank account take? | Answerable (`FAQ-11`) | Yes | `FAQ-11` (Refunds) | 0.2843 | Instant to Skyppy Wallet, or 5–7 business days to original payment method (UPI, card, bank). | No | Pass |
| Q07 | Can I ship standalone lithium-ion batteries or cash? | Answerable (`FAQ-13`) | Yes | `FAQ-13` (Prohibited Items) | 0.2623 | Both standalone (uninstalled) lithium-ion batteries and currency/cash are strictly prohibited. | No | Pass |
| Q08 | Do you offer international courier shipping from India to Dubai? | Unanswerable (Refuse + Handoff) | No | None | 0.1203 | States info is not in Skyppy's help doc, refuses to guess, and offers to connect to a human agent. | Yes | Pass |
| Q09 | What is the phone number and street address of your Mumbai hub? | Unanswerable (Refuse + Handoff) | No | None | 0.0876 | States info is not in Skyppy's help doc, refuses to guess, and offers to connect to a human agent. | Yes | Pass |
| Q10 | Do you offer monthly corporate billing or bulk enterprise discounts? | Unanswerable (Refuse + Handoff) | No | None | 0.0000 | States info is not in Skyppy's help doc, refuses to guess, and offers to connect to a human agent. | Yes | Pass |
