"""
GigTax AI - Layer 1: Interface & API Server
FastAPI backend that exposes simulation APIs and hosts a premium-styled
interactive WhatsApp simulation playground.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
from whatsapp_flow import WhatsAppFlowManager, SESSIONS

app = FastAPI(title="GigTax AI MVP - Three-Tier Sandbox")

class MessageInput(BaseModel):
    phone: str
    text: str

@app.post("/api/message")
def send_message(data: MessageInput):
    """API endpoint to post a conversational WhatsApp message"""
    if not data.phone or not data.text:
        raise HTTPException(status_code=400, detail="Missing phone number or message text")
    response_text = WhatsAppFlowManager.handle_message(data.phone, data.text)
    return {
        "user_message": data.text,
        "bot_response": response_text,
        "session_state": SESSIONS.get(data.phone)
    }

@app.get("/api/session/{phone}")
def get_session(phone: str):
    """API endpoint to retrieve the current internal session state of a user"""
    session = SESSIONS.get(phone)
    if not session:
        return {"status": "NEW", "message": "No session active. Start by sending 'FILE TAX'."}
    return session

@app.get("/", response_class=HTMLResponse)
def index_playground():
    """Serves the premium-styled interactive WhatsApp and Tax Engine playground"""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GigTax AI - Interactive Filing Sandbox</title>
    <!-- Modern Premium Typography -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0f111a;
            --panel-bg: rgba(22, 28, 45, 0.4);
            --border-glow: rgba(34, 197, 94, 0.2);
            --green-primary: #22c55e;
            --green-hover: #16a34a;
            --text-main: #f8fafc;
            --text-secondary: #94a3b8;
            --whatsapp-bg: #075e54;
            --glass-border: rgba(255, 255, 255, 0.08);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', sans-serif;
            scroll-behavior: smooth;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-main);
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(34, 197, 94, 0.08) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(99, 102, 241, 0.08) 0%, transparent 40%);
        }

        header {
            padding: 1.5rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--glass-border);
            backdrop-filter: blur(10px);
            background: rgba(15, 17, 26, 0.8);
            position: sticky;
            top: 0;
            z-index: 10;
        }

        .logo-container {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .logo-dot {
            width: 14px;
            height: 14px;
            background-color: var(--green-primary);
            border-radius: 50%;
            box-shadow: 0 0 12px var(--green-primary);
        }

        .logo-text {
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: -0.5px;
        }

        .logo-text span {
            color: var(--green-primary);
        }

        .subtitle {
            font-size: 0.875rem;
            color: var(--text-secondary);
            border: 1px solid var(--glass-border);
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            background: rgba(255, 255, 255, 0.03);
        }

        .main-container {
            flex: 1;
            display: grid;
            grid-template-columns: 420px 1fr;
            gap: 1.5rem;
            padding: 1.5rem;
            max-width: 1600px;
            margin: 0 auto;
            width: 100%;
        }

        /* Glassmorphism Common Class */
        .glass-panel {
            background: var(--panel-bg);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: border-color 0.3s ease;
        }

        .glass-panel:hover {
            border-color: rgba(34, 197, 94, 0.25);
        }

        .panel-header {
            padding: 1rem 1.25rem;
            background: rgba(255, 255, 255, 0.03);
            border-bottom: 1px solid var(--glass-border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .panel-title {
            font-weight: 600;
            font-size: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        /* Left Panel - Mock WhatsApp UI */
        .chat-container {
            display: flex;
            flex-direction: column;
            height: calc(100vh - 130px);
            background: rgba(10, 12, 22, 0.5);
        }

        .phone-selector {
            padding: 1rem;
            border-bottom: 1px solid var(--glass-border);
            background: rgba(255, 255, 255, 0.01);
        }

        .phone-selector label {
            display: block;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-secondary);
            margin-bottom: 0.5rem;
            font-weight: 600;
        }

        .phone-selector select {
            width: 100%;
            padding: 0.75rem;
            background: rgba(15, 17, 26, 0.8);
            border: 1px solid var(--glass-border);
            border-radius: 10px;
            color: var(--text-main);
            outline: none;
            font-weight: 500;
            font-size: 0.9rem;
            cursor: pointer;
        }

        .chat-history {
            flex: 1;
            padding: 1.25rem;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 1rem;
            background-image: radial-gradient(rgba(34, 197, 94, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
        }

        .msg-bubble {
            max-width: 85%;
            padding: 0.875rem 1rem;
            border-radius: 15px;
            font-size: 0.9rem;
            line-height: 1.5;
            position: relative;
            animation: popIn 0.3s ease forwards;
        }

        @keyframes popIn {
            from { opacity: 0; transform: translateY(10px) scale(0.95); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }

        .msg-bubble.bot {
            align-self: flex-start;
            background: rgba(255, 255, 255, 0.05);
            border-top-left-radius: 2px;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }

        .msg-bubble.user {
            align-self: flex-end;
            background: var(--whatsapp-bg);
            border-top-right-radius: 2px;
            box-shadow: 0 4px 12px rgba(7, 94, 84, 0.2);
        }

        .msg-bubble p {
            white-space: pre-wrap;
        }

        .chat-input-area {
            padding: 1rem;
            background: rgba(15, 17, 26, 0.9);
            border-top: 1px solid var(--glass-border);
            display: flex;
            gap: 0.5rem;
        }

        .chat-input-area input {
            flex: 1;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            padding: 0.875rem 1rem;
            color: var(--text-main);
            outline: none;
            font-size: 0.9rem;
            transition: all 0.2s ease;
        }

        .chat-input-area input:focus {
            border-color: var(--green-primary);
            box-shadow: 0 0 10px rgba(34, 197, 94, 0.15);
        }

        .btn {
            background: var(--green-primary);
            color: #000;
            border: none;
            border-radius: 12px;
            padding: 0.75rem 1.25rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            font-size: 0.9rem;
        }

        .btn:hover {
            background: var(--green-hover);
            transform: translateY(-1px);
        }

        .btn-reset {
            background: rgba(239, 68, 68, 0.15);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #ef4444;
            padding: 0.5rem 1rem;
            font-size: 0.8rem;
            border-radius: 8px;
        }

        .btn-reset:hover {
            background: rgba(239, 68, 68, 0.25);
            color: #f87171;
        }

        /* Right Panel - Dashboard */
        .dashboard-container {
            display: grid;
            grid-template-rows: auto 1fr;
            gap: 1.5rem;
            height: calc(100vh - 130px);
            overflow-y: auto;
            padding-right: 0.5rem;
        }

        .interactive-helpers {
            display: flex;
            gap: 0.75rem;
            flex-wrap: wrap;
        }

        .helper-chip {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--glass-border);
            padding: 0.5rem 1rem;
            border-radius: 10px;
            font-size: 0.85rem;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }

        .helper-chip:hover {
            background: rgba(34, 197, 94, 0.1);
            border-color: var(--green-primary);
            color: var(--green-primary);
        }

        .dashboard-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.5rem;
        }

        /* Monitor Cards */
        .monitor-card {
            background: rgba(20, 24, 38, 0.6);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        .monitor-card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            padding-bottom: 0.75rem;
        }

        .monitor-card-title {
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-secondary);
            font-weight: 600;
        }

        .monitor-state-badge {
            background: rgba(34, 197, 94, 0.1);
            color: var(--green-primary);
            border: 1px solid rgba(34, 197, 94, 0.2);
            padding: 0.2rem 0.6rem;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
        }

        .json-code {
            font-family: 'JetBrains Mono', monospace;
            background: rgba(10, 11, 18, 0.8);
            border: 1px solid var(--glass-border);
            border-radius: 10px;
            padding: 1rem;
            font-size: 0.85rem;
            line-height: 1.5;
            color: #a78bfa;
            overflow-x: auto;
            flex: 1;
            max-height: 400px;
        }

        .regime-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
        }

        .regime-table th, .regime-table td {
            text-align: left;
            padding: 0.75rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }

        .regime-table th {
            color: var(--text-secondary);
            font-weight: 500;
        }

        .highlight-green {
            color: var(--green-primary);
            font-weight: 600;
        }

        .reconciled-box {
            background: rgba(34, 197, 94, 0.04);
            border: 1px border var(--green-primary);
            border-radius: 12px;
            padding: 1rem;
            border: 1px solid rgba(34, 197, 94, 0.15);
        }

        .reconciled-item {
            display: flex;
            justify-content: space-between;
            margin-bottom: 0.5rem;
            font-size: 0.875rem;
        }

        .reconciled-item:last-child {
            margin-bottom: 0;
        }

        /* Scrollbar styles */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: transparent;
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 9999px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(255, 255, 255, 0.2);
        }
    </style>
</head>
<body>
    <header>
        <div class="logo-container">
            <div class="logo-dot"></div>
            <div class="logo-text">GigTax<span>.AI</span></div>
            <div class="subtitle">MVP Sandbox Playground</div>
        </div>
        <button class="btn btn-reset" onclick="resetFilingSession()">Reset Session</button>
    </header>

    <div class="main-container">
        <!-- Layer 1: WhatsApp Conversational Thread Panel -->
        <div class="glass-panel chat-container">
            <div class="phone-selector">
                <label>Select Simulated User</label>
                <select id="userSelector" onchange="switchUser()">
                    <option value="+919876543210">Swastik Kishore (Delivery Partner - Swiggy/Zomato)</option>
                    <option value="+919887766554">Anil Kumar (Freelance Professional - Urban Company)</option>
                </select>
            </div>
            
            <div class="chat-history" id="chatHistory">
                <!-- Chat bubbles go here -->
            </div>

            <div class="chat-input-area">
                <input type="text" id="chatInput" placeholder="Type a message or select a guide below..." onkeydown="if(event.key === 'Enter') sendMessage()">
                <button class="btn" onclick="sendMessage()">Send</button>
            </div>
        </div>

        <!-- Layer 2 & 3: Tax Engine & Compliance Monitor -->
        <div class="dashboard-container">
            <div class="glass-panel" style="padding: 1.25rem; gap: 1rem;">
                <div class="panel-title">💡 Conversational Interactive Quick Guides</div>
                <div class="interactive-helpers">
                    <div class="helper-chip" onclick="applyPreset('FILE TAX')">🏁 1. Start: "FILE TAX"</div>
                    <div class="helper-chip" onclick="applyPresetFromState('pan')">🔑 2. Send PAN</div>
                    <div class="helper-chip" onclick="applyPresetFromState('aadhaar')">🆔 3. Send Aadhaar</div>
                    <div class="helper-chip" onclick="applyPreset('123456')">📲 4. Verification OTP (123456)</div>
                    <div class="helper-chip" onclick="applyPreset('SUBMIT')">🚀 5. Submit Filing Return</div>
                </div>
            </div>

            <div class="dashboard-grid">
                <!-- Card 1: Reconciled income & TDS Credits fetched from 26AS/AIS -->
                <div class="monitor-card">
                    <div class="monitor-card-header">
                        <div class="monitor-card-title">Layer 3: 26AS & AIS API Reconciled Data</div>
                        <span class="monitor-state-badge" id="reconcileState">Offline</span>
                    </div>
                    <div class="reconciled-box" id="reconciledOutput">
                        <p style="color: var(--text-secondary); text-align: center; padding: 2rem 0;">Awaiting PAN verification to query CBDT/TRACES databases...</p>
                    </div>
                </div>

                <!-- Card 2: Deterministic Tax Engine computations (AY 2025-26) -->
                <div class="monitor-card">
                    <div class="monitor-card-header">
                        <div class="monitor-card-title">Layer 2: Deterministic Tax Rule Engine (ITR-4)</div>
                        <span class="monitor-state-badge" id="computationState">Inactive</span>
                    </div>
                    <div id="computationOutput" style="display: flex; flex-direction: column; gap: 0.75rem;">
                        <p style="color: var(--text-secondary); text-align: center; padding: 2rem 0;">Awaiting data accumulation to run tax bracket matching rules...</p>
                    </div>
                </div>

                <!-- Card 3: Generated official ITR JSON Compliance return payload -->
                <div class="monitor-card" style="grid-column: span 2;">
                    <div class="monitor-card-header">
                        <div class="monitor-card-title">Layer 3: E-Filing Compliance JSON Payload (ITD Schema v2025)</div>
                        <span class="monitor-state-badge" id="complianceState" style="background: rgba(99, 102, 241, 0.1); color: #818cf8; border-color: rgba(99, 102, 241, 0.2);">Pending Verify</span>
                    </div>
                    <pre class="json-code" id="jsonOutput">{ "status": "Awaiting Aadhaar e-verification confirmation..." }</pre>
                </div>
            </div>
        </div>
    </div>

    <script>
        const API_BASE = "/api";
        let activePhone = "+919876543210";

        // Predefined user profiles matching mock db
        const USER_PROFILES = {
            "+919876543210": { pan: "ABCDE1234F", aadhaar: "123456789012" },
            "+919887766554": { pan: "XYZAB5678C", aadhaar: "987654321098" }
        };

        // Initialize sandbox
        window.onload = function() {
            resetFilingSession();
        };

        function switchUser() {
            activePhone = document.getElementById("userSelector").value;
            resetFilingSession();
        }

        async function resetFilingSession() {
            const chatHistory = document.getElementById("chatHistory");
            chatHistory.innerHTML = "";
            
            // Send reset to API
            const res = await fetch(`${API_BASE}/message`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ phone: activePhone, text: "RESET" })
            });
            const data = await res.json();
            
            appendMessage("bot", data.bot_response);
            updateDashboard(data.session_state);
        }

        async function sendMessage() {
            const chatInput = document.getElementById("chatInput");
            const text = chatInput.value.trim();
            if (!text) return;

            appendMessage("user", text);
            chatInput.value = "";

            const res = await fetch(`${API_BASE}/message`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ phone: activePhone, text: text })
            });
            const data = await res.json();
            
            setTimeout(() => {
                appendMessage("bot", data.bot_response);
                updateDashboard(data.session_state);
            }, 300);
        }

        function appendMessage(sender, text) {
            const chatHistory = document.getElementById("chatHistory");
            const bubble = document.createElement("div");
            bubble.className = `msg-bubble ${sender}`;
            bubble.innerHTML = `<p>${formatMarkdown(text)}</p>`;
            chatHistory.appendChild(bubble);
            chatHistory.scrollTop = chatHistory.scrollHeight;
        }

        function formatMarkdown(text) {
            return text
                .replace(/\\n/g, '<br>')
                .replace(/\*(.*?)\*/g, '<strong>$1</strong>')
                .replace(/`([^`]+)`/g, '<code style="font-family: monospace; background: rgba(255,255,255,0.08); padding: 0.1rem 0.3rem; border-radius: 4px;">$1</code>');
        }

        function applyPreset(text) {
            document.getElementById("chatInput").value = text;
            sendMessage();
        }

        function applyPresetFromState(type) {
            const activeProfile = USER_PROFILES[activePhone];
            if (type === 'pan') {
                applyPreset(activeProfile.pan);
            } else if (type === 'aadhaar') {
                applyPreset(activeProfile.aadhaar);
            }
        }

        function updateDashboard(state) {
            const reconcileState = document.getElementById("reconcileState");
            const reconciledOutput = document.getElementById("reconciledOutput");
            const computationState = document.getElementById("computationState");
            const computationOutput = document.getElementById("computationOutput");
            const complianceState = document.getElementById("complianceState");
            const jsonOutput = document.getElementById("jsonOutput");

            if (!state || state.step === "WELCOME" || state.step === "AWAITING_PAN") {
                reconcileState.innerText = "Offline";
                reconciledOutput.innerHTML = `<p style="color: var(--text-secondary); text-align: center; padding: 2rem 0;">Awaiting PAN verification to query CBDT/TRACES databases...</p>`;
                computationState.innerText = "Inactive";
                computationOutput.innerHTML = `<p style="color: var(--text-secondary); text-align: center; padding: 2rem 0;">Awaiting data accumulation to run tax bracket matching rules...</p>`;
                complianceState.innerText = "Pending Verify";
                jsonOutput.innerText = JSON.stringify({ "status": "Awaiting Aadhaar e-verification..." }, null, 2);
                return;
            }

            // PAN is provided/verified
            if (state.pan) {
                reconcileState.innerText = "API Connected";
                if (state.tax_data) {
                    let recordsHtml = `<h4 style="margin-bottom: 0.5rem; font-size: 0.95rem;">Fetched 26AS & AIS Records:</h4>`;
                    state.tax_data.tds_records.forEach(r => {
                        recordsHtml += `
                            <div style="background: rgba(255,255,255,0.03); border: 1px solid var(--glass-border); padding: 0.75rem; border-radius: 8px; margin-bottom: 0.5rem;">
                                <p style="font-weight: 500; font-size: 0.85rem; color: var(--green-primary);">${r.deductor_name}</p>
                                <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-top: 0.25rem;">
                                    <span>Section: ${r.section}</span>
                                    <span>TDS: Rs.${r.tds_deducted.toLocaleString()}</span>
                                </div>
                            </div>
                        `;
                    });
                    reconciledOutput.innerHTML = recordsHtml;
                } else {
                    reconciledOutput.innerHTML = `<p style="color: var(--text-secondary); text-align: center; padding: 2rem 0;">Querying TRACES database for active TDS records under ${state.pan}...</p>`;
                }
            }

            // Calculations are present
            if (state.computation) {
                computationState.innerText = "Reconciled";
                const c = state.computation;
                const rec = c.recommendation;
                
                computationOutput.innerHTML = `
                    <div style="display: flex; justify-content: space-between; font-size: 0.9rem;">
                        <span style="color: var(--text-secondary);">Gross Total Receipts</span>
                        <span style="font-weight: 600;">Rs.${c.gross_total_income.toLocaleString()}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.9rem;">
                        <span style="color: var(--text-secondary);">TDS Credits Reclaimed</span>
                        <span style="font-weight: 600; color: var(--green-primary);">Rs.${c.tds_credits_applied.toLocaleString()}</span>
                    </div>
                    <table class="regime-table" style="margin-top: 0.5rem;">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Old Regime</th>
                                <th>New Regime</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Taxable Income</td>
                                <td>Rs.${c.taxable_income.old_regime.toLocaleString()}</td>
                                <td>Rs.${c.taxable_income.new_regime.toLocaleString()}</td>
                            </tr>
                            <tr class="${rec.best_regime === 'OLD' ? 'highlight-green' : ''}">
                                <td>Total Liability</td>
                                <td>Rs.${c.tax_breakdown.old_regime.total.toLocaleString()}</td>
                                <td>Rs.${c.tax_breakdown.new_regime.total.toLocaleString()}</td>
                            </tr>
                        </tbody>
                    </table>
                    <div style="margin-top: 0.5rem; text-align: center; background: rgba(34, 197, 94, 0.08); padding: 0.5rem; border-radius: 8px; font-weight: 500; font-size: 0.85rem;">
                        💡 Recommended Regime: <span style="color: var(--green-primary); font-weight: bold;">${rec.best_regime === 'NEW' ? 'New regime (Sec 115BAC)' : 'Old regime'}</span>
                    </div>
                `;
            }

            // Submit step / Payload output
            if (state.step === "COMPLETED" && state.filing_result) {
                complianceState.innerText = "Successfully Filed";
                complianceState.style.background = "rgba(34, 197, 94, 0.1)";
                complianceState.style.color = "var(--green-primary)";
                jsonOutput.innerText = JSON.stringify(state.filing_result.return_payload, null, 2);
            } else if (state.computation) {
                complianceState.innerText = "Ready to File";
                const c = state.computation;
                const rec = c.recommendation;
                const activeProfile = USER_PROFILES[activePhone];
                const mockPayload = {
                    "pan": state.pan,
                    "assessment_year": "2025-26",
                    "itr_form": "ITR-4",
                    "personal_information": {
                        "name": state.name,
                        "phone": activePhone,
                        "aadhaar": state.aadhaar
                    },
                    "tax_computation": {
                        "gross_total_income": c.gross_total_income,
                        "deductions": c.deductions_applied,
                        "tax_payable": rec.total_tax_liability,
                        "tds_claimed": c.tds_credits_applied,
                        "refund_or_payable": rec.balance_payable_or_refund,
                        "is_refund": rec.is_refund
                    }
                };
                jsonOutput.innerText = JSON.stringify(mockPayload, null, 2);
            }
        }
    </script>
</body>
</html>
"""
    return html_content
