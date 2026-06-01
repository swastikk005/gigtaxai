"""
GigTax AI - Layer 3: Database & Mock Compliance Services
Simulates external federal compliance systems (NSDL, UIDAI, Income Tax Department APIs)
and manages database repository state for ITR filings.
"""
from typing import Dict, Any, Optional
import uuid

# In-memory database of filed tax returns
FILING_DB: Dict[str, Dict[str, Any]] = {}

# Mock data mapping PAN to 26AS / AIS records
MOCK_TAX_RECORDS: Dict[str, Dict[str, Any]] = {
    "ABCDE1234F": {
        "pan": "ABCDE1234F",
        "name": "SWASTIK KISHORE",
        "email": "swastik@example.com",
        "phone": "+919876543210",
        "aadhaar": "123456789012",
        "form_16": None,
        "tds_records": [
            {
                "deductor_name": "Swiggy / Bundl Technologies Pvt Ltd",
                "deductor_tan": "TANBL12345",
                "section": "194C", # Payment to contractors (1% TDS)
                "amount_paid": 280000.0,
                "tds_deducted": 2800.0
            },
            {
                "deductor_name": "Zomato Limited",
                "deductor_tan": "TANZOM67890",
                "section": "194C", # Payment to contractors (1% TDS)
                "amount_paid": 120000.0,
                "tds_deducted": 1200.0
            }
        ],
        "ais_transactions": [
            {"type": "UPI_RECEIPT", "description": "Swiggy payout", "amount": 280000.0, "is_business": True},
            {"type": "UPI_RECEIPT", "description": "Zomato payout", "amount": 120000.0, "is_business": True},
            {"type": "UPI_RECEIPT", "description": "Family transfer", "amount": 25000.0, "is_business": False},
            {"type": "INTEREST", "description": "Savings Bank Interest", "amount": 4200.0, "is_business": False}
        ]
    },
    "XYZAB5678C": {
        "pan": "XYZAB5678C",
        "name": "ANIL KUMAR",
        "email": "anil@example.com",
        "phone": "+919887766554",
        "aadhaar": "987654321098",
        "form_16": None,
        "tds_records": [
            {
                "deductor_name": "Urban Company / UrbanClap Technologies",
                "deductor_tan": "TANUC98765",
                "section": "194J", # Fees for professional services (2% TDS)
                "amount_paid": 450000.0,
                "tds_deducted": 9000.0
            }
        ],
        "ais_transactions": [
            {"type": "UPI_RECEIPT", "description": "UrbanClap payout", "amount": 450000.0, "is_business": True},
            {"type": "UPI_RECEIPT", "description": "Salary refund", "amount": 12000.0, "is_business": False},
            {"type": "INTEREST", "description": "FD Interest", "amount": 18000.0, "is_business": False}
        ]
    }
}

class NSDLService:
    """Mock National Securities Depository Limited (PAN verification)"""
    @staticmethod
    def verify_pan(pan: str) -> Optional[Dict[str, str]]:
        pan_upper = pan.strip().upper()
        if pan_upper in MOCK_TAX_RECORDS:
            record = MOCK_TAX_RECORDS[pan_upper]
            return {
                "pan": record["pan"],
                "name": record["name"],
                "status": "ACTIVE",
                "category": "INDIVIDUAL"
            }
        return None

class UIDAIService:
    """Mock Unique Identification Authority of India (Aadhaar OTP)"""
    @staticmethod
    def send_otp(aadhaar: str) -> bool:
        if len(aadhaar) == 12 and aadhaar.isdigit():
            # In mock mode, we always succeed for valid-looking Aadhaar numbers
            return True
        return False

    @staticmethod
    def verify_otp(aadhaar: str, otp: str) -> bool:
        # In mock mode, OTP '123456' is always considered correct
        return otp == "123456"

class ITDService:
    """Mock Income Tax Department E-Filing Portal API v2"""
    @staticmethod
    def fetch_26as_and_ais(pan: str) -> Optional[Dict[str, Any]]:
        return MOCK_TAX_RECORDS.get(pan.strip().upper())

    @staticmethod
    def submit_itr(itr_json: Dict[str, Any]) -> Dict[str, Any]:
        """Submits the auto-populated and e-verified ITR return to the ITD portal"""
        # Validate critical elements of ITD schema
        required_fields = ["pan", "assessment_year", "itr_form", "tax_computation"]
        for field in required_fields:
            if field not in itr_json:
                return {
                    "success": False,
                    "error": f"Schema Validation Failure: Missing mandatory field '{field}'"
                }
        
        # Save to database
        acknowledgment_no = f"ACK{uuid.uuid4().hex[:12].upper()}"
        filing_id = str(uuid.uuid4())
        
        filing_record = {
            "filing_id": filing_id,
            "acknowledgment_no": acknowledgment_no,
            "status": "FILED_AND_E_VERIFIED",
            "return_payload": itr_json
        }
        
        FILING_DB[filing_id] = filing_record
        
        return {
            "success": True,
            "acknowledgment_no": acknowledgment_no,
            "filing_id": filing_id,
            "message": f"Successfully filed {itr_json['itr_form']} return. Acknowledgment {acknowledgment_no} generated."
        }
