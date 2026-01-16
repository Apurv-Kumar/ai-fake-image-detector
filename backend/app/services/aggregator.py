from typing import Dict, Optional
from dataclasses import dataclass
from ..config import get_settings
from ..models.response import RiskLevel, Recommendation
from ..utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class AggregatedResult:
    """Result from score aggregation."""

    aggregated_score: float
    risk_level: RiskLevel
    recommendation: Recommendation
    individual_scores: Dict[str, Optional[float]]


class ScoreAggregator:
    """
    Aggregates scores from multiple detection sources using weighted ensemble.

    The aggregator combines scores from different adapters (Hive, AI or Not, forensic)
    with configurable weights and produces a final risk assessment.
    """

    def __init__(
        self,
        weight_hive: float = 0.4,
        weight_aiornot: float = 0.4,
        weight_forensic: float = 0.2,
        threshold_low: float = 0.30,
        threshold_medium: float = 0.60,
        threshold_high: float = 0.85
    ):
        """
        Initialize the aggregator with weights and thresholds.

        Args:
            weight_hive: Weight for Hive scores (0-1)
            weight_aiornot: Weight for AI or Not scores (0-1)
            weight_forensic: Weight for forensic scores (0-1)
            threshold_low: Score below this is low risk
            threshold_medium: Score below this is medium risk
            threshold_high: Score below this is high risk, above is critical
        """
        self.weights = {
            "hive": weight_hive,
            "aiornot": weight_aiornot,
            "forensic": weight_forensic
        }

        # Normalize weights to sum to 1
        total_weight = sum(self.weights.values())
        self.weights = {k: v / total_weight for k, v in self.weights.items()}

        self.threshold_low = threshold_low
        self.threshold_medium = threshold_medium
        self.threshold_high = threshold_high

    @classmethod
    def from_settings(cls) -> "ScoreAggregator":
        """Create an aggregator from application settings."""
        settings = get_settings()
        return cls(
            weight_hive=settings.weight_hive,
            weight_aiornot=settings.weight_aiornot,
            weight_forensic=settings.weight_forensic,
            threshold_low=settings.threshold_low,
            threshold_medium=settings.threshold_medium,
            threshold_high=settings.threshold_high
        )

    def aggregate(
        self,
        hive_score: Optional[float] = None,
        aiornot_score: Optional[float] = None,
        forensic_score: Optional[float] = None
    ) -> AggregatedResult:
        """
        Aggregate scores from multiple sources.

        Args:
            hive_score: Score from Hive adapter (0-1, None if unavailable)
            aiornot_score: Score from AI or Not adapter (0-1, None if unavailable)
            forensic_score: Score from forensic analysis (0-1, None if unavailable)

        Returns:
            AggregatedResult with combined score and risk assessment
        """
        scores = {
            "hive": hive_score,
            "aiornot": aiornot_score,
            "forensic": forensic_score
        }

        # Calculate weighted average, only using available scores
        total_score = 0.0
        total_weight = 0.0

        for source, score in scores.items():
            if score is not None:
                weight = self.weights.get(source, 0.0)
                total_score += score * weight
                total_weight += weight

        # If no scores available, return neutral result
        if total_weight == 0:
            logger.warning("No detection scores available")
            return AggregatedResult(
                aggregated_score=0.0,
                risk_level=RiskLevel.MEDIUM,
                recommendation=Recommendation.REVIEW,
                individual_scores=scores
            )

        # Normalize by actual weights used
        aggregated_score = total_score / total_weight

        # Determine risk level and recommendation
        risk_level = self._determine_risk_level(aggregated_score)
        recommendation = self._determine_recommendation(risk_level)

        logger.debug(
            f"Aggregated scores: {scores} -> {aggregated_score:.3f} "
            f"(risk: {risk_level.value}, rec: {recommendation.value})"
        )

        return AggregatedResult(
            aggregated_score=aggregated_score,
            risk_level=risk_level,
            recommendation=recommendation,
            individual_scores=scores
        )

    def _determine_risk_level(self, score: float) -> RiskLevel:
        """Determine risk level from aggregated score."""
        if score < self.threshold_low:
            return RiskLevel.LOW
        elif score < self.threshold_medium:
            return RiskLevel.MEDIUM
        elif score < self.threshold_high:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL

    def _determine_recommendation(self, risk_level: RiskLevel) -> Recommendation:
        """
        Determine recommendation based on risk level.

        Using accuracy-first approach:
        - LOW: Auto-approve (high confidence it's real)
        - MEDIUM/HIGH: Human review (uncertain)
        - CRITICAL: Auto-reject (high confidence it's AI)
        """
        if risk_level == RiskLevel.LOW:
            return Recommendation.APPROVE
        elif risk_level == RiskLevel.CRITICAL:
            return Recommendation.REJECT
        else:
            return Recommendation.REVIEW
