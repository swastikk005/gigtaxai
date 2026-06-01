# GigTax AI - Three-Tier Automated ITR-4 Filing Sandbox

GigTax AI is a conversational, automated income tax return (ITR) filing platform engineered specifically for India's 44 million gig economy workers. 

This repository contains the complete local MVP, structured strictly as a **Three-Tier Architecture** sandbox to model, compute, and e-file tax returns.

---

## 🏛️ Three-Tier Architecture

### 1. **Presentation Layer (Layer 1 - Interface)**
* **Meta WhatsApp Conversational Flow Simulation**: Interprets incoming messages from users and renders interactive, guided filing questions.
* **Embedded Interactive UI Playground**: A premium glassmorphic dark-theme dashboard that allows users to chat via simulated inputs and watch the internal tax state parse and execute in real-time.
* **FastAPI Server (`backend/main.py`)**: Exposes public webhooks and UI routing.

### 2. **Application & Tax Logic Layer (Layer 2 - Core Engine)**
* **Deterministic Rules Engine (`backend/tax_engine.py`)**: Handles Income Tax Act 1961 (AY 2025-26) rules. Performs digital/cash presumptive profit allocations under **Section 44AD/44ADA**, optimizes standard deductions, and compares Old vs. New Tax Regimes to recommend the most cost-efficient choice.
* **Conversational State Machine (`backend/whatsapp_flow.py`)**: Directs the 7-step user journey, parsing input parameters (PAN, Aadhaar) and maintaining context.

### 3. **Database & Integration Layer (Layer 3 - Compliance)**
* **Federal APIs (`backend/mock_gov_services.py`)**: Mock implementations of federal compliance systems:
  * **NSDL API**: Simulates PAN verification and name-matching.
  * **UIDAI Aadhaar API**: Generates and verifies Aadhaar OTPs for e-signing.
  * **Income Tax Department Portal API v2**: Simulates fetching official Form 26AS/AIS records and validating tax schemas upon direct JSON submission.
* **Filing Database (`backend/mock_gov_services.py -> FILING_DB`)**: In-memory repository saving finalized, Aadhaar-verified ITR records.

---

## 🚀 Running the Sandbox

To launch the local sandbox playground, perform the following commands in your terminal:

1. **Install Dependencies**:
   Ensure `fastapi` and `uvicorn` are installed:
   ```bash
   pip install fastapi uvicorn
   ```

2. **Launch the Server**:
   Run the FastAPI dev server from the `gigtaxai` directory:
   ```bash
   python -m uvicorn backend.main:app --reload --port 8000
   ```

3. **Open the Playground**:
   Navigate to `http://localhost:8000` in your web browser. 

---

## 🧪 Simulation Walkthrough
1. Select a simulated user profile (e.g. *Swastik Kishore*) from the top dropdown.
2. Click **Guide Chip 1** (`"FILE TAX"`) to greet the bot.
3. Click **Guide Chip 2** (`"Send PAN"`) to verify the mock PAN against NSDL records.
4. Click **Guide Chip 3** (`"Send Aadhaar"`) to initiate Aadhaar association.
5. Click **Guide Chip 4** (`"Verification OTP"`) with code `123456` to authorize data pull. Reconciled 26AS & AIS TDS details will fetch instantly, and Layer 2 Tax Engine will render a side-by-side computation.
6. Click **Guide Chip 5** (`"Submit Filing Return"`) to e-sign and submit the verified ITR return to the mock e-Filing registry!
