# Skyppy Intercity Courier — Support RAG Assistant & Mobile Booking Flow

This repository contains the complete deliverables for the Skyppy Customer Support RAG Assistant and Intercity Courier Mobile Booking assessment.

## Repository Structure

```text
skyppy-assessment/
├── data/
│   ├── skyppy_faqs.json          # 15 structured FAQs (Pricing, Weight Limits, Delivery, Cancellations, Refunds, Prohibited Items, Packaging)
│   └── skyppy_faqs.md            # Human-readable Markdown version of the 15 FAQs
├── backend/
│   ├── requirements.txt
│   ├── test_rag.py               # 10-question evaluation script (7 answerable + 3 unanswerable)
│   └── app/
│       ├── main.py               # FastAPI server (/api/health, /api/faqs, /api/chat, /api/handoff)
│       └── rag.py                # Grounded TF-IDF + optional Gemini 2.5 Flash RAG engine
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.jsx               # React support chat UI with source FAQ citations & human handoff
│       └── index.css
└── docs/
    ├── test_questions_table.md   # 10-question test results table
    └── writeup.md                # 1-page write-up (refund hallucination prevention + support-reducing feature)
```

## Task 1: Skyppy Customer Support Assistant (RAG)

### Key Behaviors
- **Strictly grounded** in `data/skyppy_faqs.json` (15 FAQs).
- **Source citation** displayed beneath every answered response (`FAQ-ID`, category, and matched FAQ question).
- **No guessing**: Out-of-scope questions below the retrieval threshold (`0.14`) or flagged by Gemini as `NOT_IN_DOCUMENT` return a clear refusal and offer a one-click **Connect to Human Agent** handoff (`/api/handoff`).

### Running Locally

#### 1. Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Optional: set GEMINI_API_KEY in .env for Gemini 2.5 Flash synthesis (works deterministically without it too)
uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

#### 3. Run the 10-Question Evaluation
```bash
python backend/test_rag.py
```
See [docs/test_questions_table.md](docs/test_questions_table.md) for the full 10-question results table (10/10 passed).

## Task 2: Courier Booking Mobile Screens (Figma)
Figma file: https://www.figma.com/design/UeQX7ATud8w0oXXKZs2pZA

5 mobile screens (plus an over-weight-limit error state on Screen 2B):
1. **Pickup & Drop Address**
2. **Parcel Details** (size, weight, type + **Over-Weight Limit Error State >25 kg**)
3. **Price & Delivery Time Options** (Standard Surface vs. Express Air)
4. **Payment** (UPI, Card, Wallet, COD + price breakdown)
5. **Live Order Tracking** (timeline, rider ETA, free-cancellation/reschedule info)

## Task 3: Short Write-Up (1 Page)
See [docs/writeup.md](docs/writeup.md).
