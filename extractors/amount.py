"""
Amount extractor - extracts principal/claim amount from legal documents.

Strategies:
1. Principal amount/sum label patterns (highest priority)
2. Statement of claim amount
3. Judgment amount (excluding fees)
4. Semantic anchor patterns
5. Largest reasonable amount in body
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType
from config.negative_patterns import is_negative_amount_context


class AmountExtractor(BaseExtractor):
    """
    Extracts claim/principal amount from legal documents.
    
    Returns amount as float.
    Distinguishes principal from fees, costs, interest.
    """
    
    field_name = "amount"
    
    # Minimum amount threshold (under $100 likely a fee)
    MIN_AMOUNT = 100.0
    
    # Maximum reasonable amount (over $1M unusual for collection cases)
    MAX_AMOUNT = 1_000_000.0
    
    # Priority keywords that indicate principal amount
    PRINCIPAL_KEYWORDS = [
        'principal', 'principal sum', 'principal amount', 'principal balance',
        'sum of', 'amount of', 'damages', 'indebtedness',
        'owes', 'owed', 'claims', 'claimed',
    ]
    
    # Keywords that indicate the type of amount (use for context)
    CLAIM_KEYWORDS = [
        'statement of claim', 'claims damages', 'prays for judgment',
        'judgment in the amount', 'judgment against', 'recover',
    ]
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract claim amount from document text."""
        self.reset()
        
        # Get body zone if available
        body_text = text
        if zones and hasattr(zones, 'body_zone'):
            body_text = zones.body_zone or text
        
        # Strategy 1: Principal amount labels
        self._strategy_principal_label(text)
        
        # Strategy 2: Statement of claim
        self._strategy_statement_of_claim(text)
        
        # Strategy 3: Judgment amount
        self._strategy_judgment_amount(text)
        
        # Strategy 4: Semantic anchors (sum of, amount of, etc.)
        self._strategy_semantic_anchors(body_text)
        
        # Strategy 5: Dollar amounts with claim context
        self._strategy_contextual_amounts(text)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Validate
        warnings = []
        if best_value is not None:
            if best_value < self.MIN_AMOUNT:
                warnings.append(f"Amount ${best_value:,.2f} is unusually low")
            elif best_value > self.MAX_AMOUNT:
                warnings.append(f"Amount ${best_value:,.2f} is unusually high")
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="body",
            zone_correct=True,
            warnings=warnings
        )
    
    def _strategy_principal_label(self, text: str):
        """Strategy 1: Extract amount from principal/sum labels."""
        patterns = [
            r'principal\s+sum\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'principal\s+amount\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'principal\s+balance\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'principal\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'principal\s*:\s*\$?\s*([\d,]+\.?\d*)',
            r'indebtedness\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'damages\s+of\s*:?\s*\$?\s*([\d,]+\.?\d*)',
            r'damages\s+in\s+the\s+amount\s+of\s*:?\s*\$?\s*([\d,]+\.?\d*)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                amount = self._parse_amount(match.group(1))
                
                if amount and self._is_valid_amount(amount, text, match.start()):
                    self._add_candidate(
                        value=amount,
                        score=95,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="body",
                        pattern="Principal label",
                        context=match.group(0)[:50]
                    )
    
    def _strategy_statement_of_claim(self, text: str):
        """Strategy 2: Extract from statement of claim."""
        patterns = [
            r'statement\s+of\s+claim\s*:?\s*[^$]*\$\s*([\d,]+\.?\d*)',
            r'claims\s+damages\s+in\s+the\s+amount\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'claim(?:s|ed)?\s+(?:the\s+)?(?:sum|amount)\s+of\s+\$?\s*([\d,]+\.?\d*)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                amount = self._parse_amount(match.group(1))
                
                if amount and self._is_valid_amount(amount, text, match.start()):
                    self._add_candidate(
                        value=amount,
                        score=90,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="body",
                        pattern="Statement of claim",
                        context=match.group(0)[:50]
                    )
    
    def _strategy_judgment_amount(self, text: str):
        """Strategy 3: Extract from judgment amount (excluding fees)."""
        patterns = [
            r'judgment\s+(?:in\s+the\s+)?(?:sum|amount)\s+of\s+\$?\s*([\d,]+\.?\d*)',
            r'prays\s+for\s+judgment[^$]*\$\s*([\d,]+\.?\d*)',
            r'recover\s+(?:the\s+)?(?:sum|amount)\s+of\s+\$?\s*([\d,]+\.?\d*)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                amount = self._parse_amount(match.group(1))
                
                if amount and self._is_valid_amount(amount, text, match.start()):
                    # Check it's not followed by fee indicators
                    end_pos = match.end()
                    context_after = text[end_pos:min(len(text), end_pos + 100)]
                    
                    # Lower score if "plus" fees mentioned
                    score = 85
                    if re.search(r'plus\s+(?:interest|fees|costs)', context_after, re.IGNORECASE):
                        score = 80  # Still good, this is probably the principal
                    
                    self._add_candidate(
                        value=amount,
                        score=score,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="body",
                        pattern="Judgment amount",
                        context=match.group(0)[:50]
                    )
    
    def _strategy_semantic_anchors(self, text: str):
        """Strategy 4: Dollar amounts near semantic anchors."""
        # Find dollar amounts
        amount_pattern = r'\$\s*([\d,]+\.?\d*)'
        
        for match in re.finditer(amount_pattern, text):
            amount = self._parse_amount(match.group(1))
            
            if not amount or amount < self.MIN_AMOUNT:
                continue
            
            # Get context window
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 50)
            context = text[start:end].lower()
            
            # Check for negative context (fees, caps, etc.) but allow strong claim language to override.
            if is_negative_amount_context(context):
                strong_positive = any(k in context for k in [
                    'damages', 'balance', 'indebted', 'there is now due', 'owed', 'owes', 'prays for judgment'
                ])
                if not strong_positive:
                    continue
            
            # Score based on keyword proximity
            score = 50
            
            for keyword in self.PRINCIPAL_KEYWORDS:
                if keyword in context:
                    score = max(score, 75)
                    break
            
            for keyword in self.CLAIM_KEYWORDS:
                if keyword in context:
                    score = max(score, 70)
                    break

            # Extra boost for strong claim sections; mild penalty for jurisdiction blocks
            if any(k in context for k in ['wherefore', 'prayer for relief', 'prays for judgment', 'damages', 'balance due', 'balance is', 'there is now due']):
                score += 10
            if any(k in context for k in ['jurisdiction', 'limited civil', 'does not exceed', 'amount demanded']):
                score -= 20
            
            # Bonus for position in document (later = more likely actual claim)
            if match.start() > len(text) // 3:
                score += 5
            
            self._add_candidate(
                value=amount,
                score=score,
                strategy=StrategyType.SEMANTIC,
                position=match.start(),
                zone="body",
                pattern="Dollar amount with context",
                context=context[:50]
            )
    
    def _strategy_contextual_amounts(self, text: str):
        """Strategy 5: Amounts in specific claim contexts."""
        # Look for specific patterns
        patterns = [
            r'(?:defendant|debtor)\s+is\s+indebted[^$]*\$\s*([\d,]+\.?\d*)',
            r'(?:owes?|owed)\s+(?:plaintiff|creditor)[^$]*\$\s*([\d,]+\.?\d*)',
            r'balance\s+(?:due|owing|of)\s*:?\s*\$?\s*([\d,]+\.?\d*)',
            r'(?:current\s+)?account\s+balance\s+(?:is|of)\s*:?\s*\$?\s*([\d,]+\.?\d*)',
            r'there\s+is\s+now\s+due[^$]*\$\s*([\d,]+\.?\d*)',
            r'damages\s+of\s*:?\s*\$?\s*([\d,]+\.?\d*)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                amount = self._parse_amount(match.group(1))
                
                if amount and self._is_valid_amount(amount, text, match.start()):
                    self._add_candidate(
                        value=amount,
                        score=85,
                        strategy=StrategyType.SEMANTIC,
                        position=match.start(),
                        zone="body",
                        pattern="Contextual claim",
                        context=match.group(0)[:50]
                    )
    
    def _parse_amount(self, amount_str: str) -> Optional[float]:
        """Parse amount string to float."""
        if not amount_str:
            return None
        
        try:
            # Remove commas and spaces
            clean = amount_str.replace(',', '').replace(' ', '').strip()
            
            # Handle cases like "12345.00" or "12345"
            amount = float(clean)
            
            # Round to 2 decimal places
            return round(amount, 2)
            
        except (ValueError, AttributeError):
            return None
    
    def _is_valid_amount(self, amount: float, text: str, position: int) -> bool:
        """Check if amount is valid and reasonable."""
        if amount is None:
            return False
        
        # Must be positive
        if amount <= 0:
            return False
        
        # Check range (allow lower threshold)
        if amount < 50:  # Very low amounts are likely fees
            return False
        
        if amount > self.MAX_AMOUNT * 10:  # Way too high
            return False
        
        # Check context for fee indicators
        start = max(0, position - 100)
        end = min(len(text), position + 100)
        context = text[start:end]

        # Allow strong claim language to override generic negative boilerplate in the same window.
        # This prevents false rejections when a real claim amount appears near jurisdiction text.
        if is_negative_amount_context(context):
            context_lower = context.lower()
            strong_positive = any(k in context_lower for k in [
                'damages', 'balance', 'indebted', 'there is now due', 'owed', 'owes', 'prays for judgment'
            ])
            if not strong_positive:
                return False
        
        return True
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize amount for voting comparison."""
        if value is None:
            return ""
        
        try:
            # Round to nearest cent
            amount = round(float(value), 2)
            return f"{amount:.2f}"
        except (ValueError, TypeError):
            return str(value)

