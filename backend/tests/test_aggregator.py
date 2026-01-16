import pytest
from app.services.aggregator import ScoreAggregator
from app.models.response import RiskLevel, Recommendation


class TestScoreAggregator:
    """Test cases for the ScoreAggregator."""

    def test_aggregate_all_scores_low(self):
        """Test aggregation with all low scores."""
        aggregator = ScoreAggregator()
        result = aggregator.aggregate(
            hive_score=0.1,
            aiornot_score=0.15,
            forensic_score=0.05
        )

        assert result.aggregated_score < 0.3
        assert result.risk_level == RiskLevel.LOW
        assert result.recommendation == Recommendation.APPROVE

    def test_aggregate_all_scores_high(self):
        """Test aggregation with all high scores."""
        aggregator = ScoreAggregator()
        result = aggregator.aggregate(
            hive_score=0.9,
            aiornot_score=0.85,
            forensic_score=0.8
        )

        assert result.aggregated_score > 0.85
        assert result.risk_level == RiskLevel.CRITICAL
        assert result.recommendation == Recommendation.REJECT

    def test_aggregate_mixed_scores(self):
        """Test aggregation with mixed scores."""
        aggregator = ScoreAggregator()
        result = aggregator.aggregate(
            hive_score=0.5,
            aiornot_score=0.4,
            forensic_score=0.3
        )

        assert 0.3 < result.aggregated_score < 0.6
        assert result.risk_level == RiskLevel.MEDIUM
        assert result.recommendation == Recommendation.REVIEW

    def test_aggregate_missing_scores(self):
        """Test aggregation with some missing scores."""
        aggregator = ScoreAggregator()
        result = aggregator.aggregate(
            hive_score=0.2,
            aiornot_score=None,
            forensic_score=0.1
        )

        # Should still work with available scores
        assert result.aggregated_score is not None
        assert result.risk_level == RiskLevel.LOW

    def test_aggregate_no_scores(self):
        """Test aggregation with no scores available."""
        aggregator = ScoreAggregator()
        result = aggregator.aggregate(
            hive_score=None,
            aiornot_score=None,
            forensic_score=None
        )

        # Should return neutral result
        assert result.aggregated_score == 0.0
        assert result.risk_level == RiskLevel.MEDIUM
        assert result.recommendation == Recommendation.REVIEW

    def test_custom_thresholds(self):
        """Test with custom thresholds."""
        aggregator = ScoreAggregator(
            threshold_low=0.2,
            threshold_medium=0.5,
            threshold_high=0.7
        )

        result = aggregator.aggregate(
            hive_score=0.25,
            aiornot_score=0.25,
            forensic_score=0.25
        )

        assert result.risk_level == RiskLevel.MEDIUM

    def test_weight_normalization(self):
        """Test that weights are normalized."""
        # Weights that don't sum to 1
        aggregator = ScoreAggregator(
            weight_hive=0.2,
            weight_aiornot=0.2,
            weight_forensic=0.1
        )

        # Weights should be normalized
        total = sum(aggregator.weights.values())
        assert abs(total - 1.0) < 0.001
