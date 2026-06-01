"""
GigTax AI - Layer 2: Conversational WhatsApp Flow State Machine
Manages conversational state for individual phone numbers, orchestrating data fetches,
numerical computations (Layer 2 Tax Engine), and e-filing submissions (Layer 3 compliance APIs).
"""
from typing import Dict, Any, Tuple
from mock_gov_services import NSDLService, UIDAIService, ITDService
from tax_engine import TaxEngine

# Stores live WhatsApp sessions: phone_number -> session_dict
SESSIONS: Dict[str, Dict[str, Any]] = {}

class WhatsAppFlowManager:
    """Manages the 7-step interactive tax filing conversation workflow"""
    
    @staticmethod
    def get_or_create_session(phone: str) -> Dict[str, Any]:
        if phone not in SESSIONS:
            SESSIONS[phone] = {
                "step": "WELCOME",
                "pan": None,
                "name": None,
                "aadhaar": None,
                "aadhaar_verified": False,
                "tax_data": None,
                "computation": None,
                "filing_result": None
            }
        return SESSIONS[phone]

    @classmethod
    def handle_message(cls, phone: str, message_text: str) -> str:
        """Processes an incoming message and transition states, returning the conversational response"""
        session = cls.get_or_create_session(phone)
        msg = message_text.strip().upper()
        current_step = session["step"]

        if msg == "RESET":
            SESSIONS[phone] = {
                "step": "WELCOME",
                "pan": None,
                "name": None,
                "aadhaar": None,
                "aadhaar_verified": False,
                "tax_data": None,
                "computation": None,
                "filing_result": None
            }
            return (
                "🔄 *Session Reset Successful!*\n\n"
                "To start your one-click income tax return filing, reply with *'FILE TAX'*."
            )

        if current_step == "WELCOME":
            if "FILE TAX" in msg:
                session["step"] = "AWAITING_PAN"
                return (
                    "👋 Welcome to *GigTax AI*! Let's file your Income Tax Return (ITR) in under 10 minutes.\n\n"
                    "Step 1️⃣: Please enter your *10-digit Permanent Account Number (PAN)*:"
                )
            else:
                return (
                    "🤖 *GigTax AI* - Automated ITR Filing for India's Gig Economy Workers.\n\n"
                    "Reply with *'FILE TAX'* to start your guided filing journey."
                )

        elif current_step == "AWAITING_PAN":
            # Simple check for 10-char alphanumeric PAN
            if len(msg) == 10 and msg.isalnum():
                pan_data = NSDLService.verify_pan(msg)
                if pan_data:
                    session["pan"] = msg
                    session["name"] = pan_data["name"]
                    session["step"] = "AWAITING_AADHAAR"
                    return (
                        f"✅ *PAN Verified via NSDL!*\n"
                        f"👤 *Name*: {pan_data['name']}\n"
                        f"📂 *Category*: {pan_data['category']}\n\n"
                        f"Step 2️⃣: Please enter your *12-digit Aadhaar Number* associated with this PAN for verification:"
                    )
                else:
                    return (
                        "❌ No record found for this PAN. Let's try again.\n\n"
                        "Please enter a valid *10-digit PAN* (or reply *'RESET'*):"
                    )
            else:
                return "⚠️ Invalid format. A PAN must be a 10-character alphanumeric code. Please re-enter:"

        elif current_step == "AWAITING_AADHAAR":
            if len(msg) == 12 and msg.isdigit():
                session["aadhaar"] = msg
                # Send OTP via mock UIDAI
                UIDAIService.send_otp(msg)
                session["step"] = "AWAITING_AADHAAR_OTP"
                return (
                    f"💬 An Aadhaar OTP has been sent to the mobile number linked with Aadhaar XXXX-XXXX-{msg[-4:]}.\n\n"
                    f"Step 3️⃣: Please enter the *6-digit OTP* (use *123456* for simulation):"
                )
            else:
                return "⚠️ Invalid Aadhaar number. Must be exactly 12 digits. Please re-enter:"

        elif current_step == "AWAITING_AADHAAR_OTP":
            if UIDAIService.verify_otp(session["aadhaar"], msg):
                session["aadhaar_verified"] = True
                
                # Fetch Form 26AS & AIS details (Layer 3 mock database fetch)
                tax_data = ITDService.fetch_26as_and_ais(session["pan"])
                session["tax_data"] = tax_data
                
                # Reconcile business payments
                business_receipts = sum(item["amount_paid"] for item in tax_data["tds_records"] if item["section"] == "194C")
                professional_receipts = sum(item["amount_paid"] for item in tax_data["tds_records"] if item["section"] == "194J")
                other_income = sum(txn["amount"] for txn in tax_data["ais_transactions"] if txn["type"] == "INTEREST")
                tds_deducted = sum(item["tds_deducted"] for item in tax_data["tds_records"])
                
                # Default assumptions for deductions
                deductions_80c = 45000.0 # e.g. Insurance / PF
                deductions_80d = 10000.0 # e.g. Health Insurance
                
                # Run Layer 2 Tax Engine calculations
                computation = TaxEngine.run_full_computation(
                    business_receipts=business_receipts,
                    professional_receipts=professional_receipts,
                    other_income=other_income,
                    deductions_80c=deductions_80c,
                    deductions_80d=deductions_80d,
                    tds_deducted=tds_deducted
                )
                session["computation"] = computation
                session["step"] = "AWAITING_FILING_CONFIRMATION"
                
                rec = computation["recommendation"]
                best_regime_label = "New Simplified regime" if rec["best_regime"] == "NEW" else "Old tax regime"
                
                tds_summary = ""
                for record in tax_data["tds_records"]:
                    tds_summary += f"• {record['deductor_name']}: Income Rs.{record['amount_paid']:,} (TDS Deducted Rs.{record['tds_deducted']:,})\n"
                
                return (
                    f"✅ *Aadhaar OTP Verified Successfully!*\n\n"
                    f"📂 *Income & TDS Reconciled via 26AS + AIS API*:\n"
                    f"{tds_summary}"
                    f"• Bank Savings Interest: Rs.{other_income:,}\n\n"
                    f"📊 *Deterministic Calculation Engine Summary (AY 2025-26)*:\n"
                    f"• Applied Tax Form: *ITR-4 (Sugam)* (Presumptive Business Taxation)\n"
                    f"• Gross Total Income: Rs.{computation['gross_total_income']:,}\n"
                    f"• Total TDS Credits: Rs.{computation['tds_credits_applied']:,}\n"
                    f"• Recommended Regime: *{best_regime_label}*\n"
                    f"• Final Tax Liability: Rs.{rec['total_tax_liability']:,}\n\n"
                    f"⚡ *{'🎉 Refund Amount' if rec['is_refund'] else '💵 Balance Payable'}: Rs.{rec['balance_payable_or_refund']:,}*\n\n"
                    f"Step 4️⃣: Ready to e-file and submit your tax return? Reply *'SUBMIT'* to complete your Aadhaar e-verification filing:"
                )
            else:
                return "❌ Invalid OTP. Please re-enter the 6-digit OTP (or reply *'RESET'*):"

        elif current_step == "AWAITING_FILING_CONFIRMATION":
            if "SUBMIT" in msg:
                # Build ITD compliance return payload
                comp = session["computation"]
                rec = comp["recommendation"]
                
                itr_payload = {
                    "pan": session["pan"],
                    "assessment_year": "2025-26",
                    "itr_form": "ITR-4",
                    "personal_information": {
                        "name": session["name"],
                        "phone": phone,
                        "aadhaar": session["aadhaar"]
                    },
                    "tax_computation": {
                        "gross_total_income": comp["gross_total_income"],
                        "deductions": comp["deductions_applied"],
                        "tax_payable": rec["total_tax_liability"],
                        "tds_claimed": comp["tds_credits_applied"],
                        "refund_or_payable": rec["balance_payable_or_refund"],
                        "is_refund": rec["is_refund"]
                    }
                }
                
                # File to mock portal (Layer 3 e-filing submission)
                result = ITDService.submit_itr(itr_payload)
                session["filing_result"] = result
                session["step"] = "COMPLETED"
                
                return (
                    f"🚀 *ITR Filed Successfully!* 🚀\n\n"
                    f"📄 *Acknowledgment Number*: `{result['acknowledgment_no']}`\n"
                    f"⚙️ *Filing ID*: `{result['filing_id']}`\n"
                    f"📢 *Filing Status*: `FILED_AND_E_VERIFIED`\n\n"
                    f"Thank you for choosing *GigTax AI*. Your official tax computation copy will be emailed shortly. Reply *'RESET'* to start a new return."
                )
            else:
                return "⚠️ Confirmation pending. Please reply with *'SUBMIT'* to file your return (or *'RESET'* to cancel):"

        elif current_step == "COMPLETED":
            return "🎯 Your filing has been successfully completed. Reply *'RESET'* if you want to start a new session."

        return "🤖 Unrecognized state. Reply *'RESET'* to start over."
