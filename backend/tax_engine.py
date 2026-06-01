"""
GigTax AI - Layer 2: Deterministic Tax Logic Engine
Handles all numerical tax computations, deductions, business expenses,
and tax regime choices based on the Income Tax Act 1961 (AY 2025-26).
"""
from typing import Dict, Any, List

class TaxEngine:
    """Deterministic calculation engine for Indian Gig Workers (ITR-3 / ITR-4)"""

    @staticmethod
    def calculate_presumptive_business_income(gross_receipts: float, cash_portion: float = 0.0) -> Dict[str, float]:
        """
        Section 44AD: Presumptive taxation for retail/delivery business.
        Deems profit at 6% of digital receipts and 8% of cash receipts.
        """
        digital_portion = max(0.0, gross_receipts - cash_portion)
        presumptive_profit_digital = digital_portion * 0.06
        presumptive_profit_cash = cash_portion * 0.08
        total_profit = presumptive_profit_digital + presumptive_profit_cash
        
        return {
            "gross_receipts": gross_receipts,
            "presumptive_profit": total_profit,
            "applied_rate_effective": (total_profit / gross_receipts) * 100 if gross_receipts > 0 else 0.0
        }

    @staticmethod
    def calculate_presumptive_professional_income(gross_receipts: float) -> Dict[str, float]:
        """
        Section 44ADA: Presumptive taxation for freelancers & technical services.
        Deems profit at 50% of gross professional receipts.
        """
        profit = gross_receipts * 0.50
        return {
            "gross_receipts": gross_receipts,
            "presumptive_profit": profit,
            "applied_rate_effective": 50.0
        }

    @staticmethod
    def compute_tax_slabs_new_regime(taxable_income: float) -> float:
        """
        AY 2025-26 Simplified New Tax Regime slabs:
        - Up to Rs. 3,00,000: Nil
        - Rs. 3,00,001 to Rs. 7,00,000: 5% (Rebate available up to Rs. 7L taxable income under Sec 87A)
        - Rs. 7,00,001 to Rs. 10,00,000: 10%
        - Rs. 10,00,001 to Rs. 15,00,000: 15%
        - Above Rs. 15,00,000: 30%
        Note: Rebate under Sec 87A provides zero tax if total taxable income is <= Rs. 7,00,000.
        """
        if taxable_income <= 700000:
            return 0.0 # Full rebate under 87A
            
        tax = 0.0
        # slab 1: 0 - 3L
        # slab 2: 3L - 7L @ 5% = 20,000
        # slab 3: 7L - 10L @ 10% = 30,000
        # slab 4: 10L - 15L @ 15% = 75,000
        # slab 5: > 15L @ 30%
        
        remaining = taxable_income
        
        # Slab 1
        remaining = max(0.0, remaining - 300000)
        
        # Slab 2 (3L - 7L)
        taxable_slab_2 = min(400000.0, remaining)
        tax += taxable_slab_2 * 0.05
        remaining = max(0.0, remaining - taxable_slab_2)
        
        # Slab 3 (7L - 10L)
        taxable_slab_3 = min(300000.0, remaining)
        tax += taxable_slab_3 * 0.10
        remaining = max(0.0, remaining - taxable_slab_3)
        
        # Slab 4 (10L - 15L)
        taxable_slab_4 = min(500000.0, remaining)
        tax += taxable_slab_4 * 0.15
        remaining = max(0.0, remaining - taxable_slab_4)
        
        # Slab 5 (> 15L)
        if remaining > 0:
            tax += remaining * 0.30
            
        return tax

    @staticmethod
    def compute_tax_slabs_old_regime(taxable_income: float) -> float:
        """
        AY 2025-26 Old Tax Regime slabs (Individual < 60 yrs):
        - Up to Rs. 2,50,000: Nil
        - Rs. 2,50,001 to Rs. 5,00,000: 5% (Rebate available up to Rs. 5L taxable income under Sec 87A)
        - Rs. 5,00,001 to Rs. 10,00,000: 20%
        - Above Rs. 10,00,000: 30%
        """
        if taxable_income <= 500000:
            return 0.0 # Full rebate under 87A
            
        tax = 0.0
        remaining = taxable_income
        
        # Slab 1: 0 - 2.5L
        remaining = max(0.0, remaining - 250000)
        
        # Slab 2: 2.5L - 5L @ 5% = 12,500
        taxable_slab_2 = min(250000.0, remaining)
        tax += taxable_slab_2 * 0.05
        remaining = max(0.0, remaining - taxable_slab_2)
        
        # Slab 3: 5L - 10L @ 20% = 1,00,000
        taxable_slab_3 = min(500000.0, remaining)
        tax += taxable_slab_3 * 0.20
        remaining = max(0.0, remaining - taxable_slab_3)
        
        # Slab 4: > 10L @ 30%
        if remaining > 0:
            tax += remaining * 0.30
            
        return tax

    @classmethod
    def run_full_computation(cls, 
                             business_receipts: float, 
                             professional_receipts: float,
                             other_income: float, # e.g. bank interest
                             deductions_80c: float = 0.0,
                             deductions_80d: float = 0.0,
                             tds_deducted: float = 0.0) -> Dict[str, Any]:
        """Runs comparative tax analysis and returns deterministic tax reports"""
        
        # 1. Compute Presumptive Gross Profits
        business_profile = cls.calculate_presumptive_business_income(business_receipts)
        professional_profile = cls.calculate_presumptive_professional_income(professional_receipts)
        
        gross_business_profit = business_profile["presumptive_profit"]
        gross_professional_profit = professional_profile["presumptive_profit"]
        
        # Gross Total Income (GTI)
        gti = gross_business_profit + gross_professional_profit + other_income
        
        # 2. Apply deductions (Deductions are only allowed in Old Regime)
        total_deductions = min(150000.0, deductions_80c) + min(25000.0, deductions_80d)
        
        taxable_income_old = max(0.0, gti - total_deductions)
        taxable_income_new = gti # No deductions in new regime
        
        # 3. Calculate Slab Taxes
        raw_tax_old = cls.compute_tax_slabs_old_regime(taxable_income_old)
        raw_tax_new = cls.compute_tax_slabs_new_regime(taxable_income_new)
        
        # Cess calculation (4% Health and Education Cess)
        cess_old = raw_tax_old * 0.04
        cess_new = raw_tax_new * 0.04
        
        total_tax_liability_old = raw_tax_old + cess_old
        total_tax_liability_new = raw_tax_new + cess_new
        
        # Determine best regime
        best_regime = "NEW" if total_tax_liability_new <= total_tax_liability_old else "OLD"
        final_tax_liability = total_tax_liability_new if best_regime == "NEW" else total_tax_liability_old
        
        # Net Payable / Refund calculation
        net_payable_or_refund = final_tax_liability - tds_deducted
        is_refund = net_payable_or_refund < 0
        
        return {
            "gross_total_income": gti,
            "deductions_applied": {
                "old_regime_total": total_deductions,
                "new_regime_total": 0.0
            },
            "taxable_income": {
                "old_regime": taxable_income_old,
                "new_regime": taxable_income_new
            },
            "tax_breakdown": {
                "old_regime": {
                    "base_tax": raw_tax_old,
                    "cess": cess_old,
                    "total": total_tax_liability_old
                },
                "new_regime": {
                    "base_tax": raw_tax_new,
                    "cess": cess_new,
                    "total": total_tax_liability_new
                }
            },
            "tds_credits_applied": tds_deducted,
            "recommendation": {
                "best_regime": best_regime,
                "total_tax_liability": final_tax_liability,
                "balance_payable_or_refund": abs(net_payable_or_refund),
                "is_refund": is_refund
            }
        }
