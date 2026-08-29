"""Machine-readable option-quality assessments built on the validator."""

from __future__ import annotations

from agents.options_analyst.validator import OptionContractValidator
from core.models.analysis import ContractQualityAssessment
from core.models.options import OptionContract


class OptionQualityFilter:
    """Maps validation findings to stable codes for journals and APIs."""

    def __init__(self, validator: OptionContractValidator):
        self.validator = validator

    def assess(self, contract: OptionContract) -> ContractQualityAssessment:
        accepted, details = self.validator.validate(contract)
        codes = tuple(dict.fromkeys(self._code_for(detail) for detail in details))
        return ContractQualityAssessment(
            contract_symbol=contract.symbol,
            accepted=accepted,
            rejection_codes=codes,
            details=tuple(details),
        )

    @staticmethod
    def _code_for(detail: str) -> str:
        if "expired" in detail:
            return "EXPIRED"
        if "stale quote" in detail:
            return "STALE_QUOTE"
        if "open interest" in detail:
            return "LOW_OPEN_INTEREST"
        if "volume" in detail:
            return "LOW_VOLUME"
        if "wide spread" in detail:
            return "WIDE_SPREAD"
        if "missing bid/ask" in detail:
            return "MISSING_DATA"
        return "INVALID_PRICE"
