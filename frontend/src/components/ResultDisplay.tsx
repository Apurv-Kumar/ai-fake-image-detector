'use client'

import ConfidenceMeter from './ConfidenceMeter'

interface DetectionResult {
  request_id: string
  is_ai_generated: boolean
  confidence: number
  risk_level: 'low' | 'medium' | 'high' | 'critical'
  scores: {
    hive_score: number | null
    aiornot_score: number | null
    forensic_score: number | null
    aggregated: number
  }
  recommendation: 'approve' | 'review' | 'reject'
  processing_time_ms: number
  analyzed_at: string
  error?: string
}

interface ResultDisplayProps {
  result: DetectionResult
  previewUrl: string | null
}

export default function ResultDisplay({ result, previewUrl }: ResultDisplayProps) {
  const getRiskColor = (level: string) => {
    switch (level) {
      case 'low': return 'text-green-600 bg-green-100'
      case 'medium': return 'text-yellow-600 bg-yellow-100'
      case 'high': return 'text-orange-600 bg-orange-100'
      case 'critical': return 'text-red-600 bg-red-100'
      default: return 'text-gray-600 bg-gray-100'
    }
  }

  const getRecommendationStyle = (rec: string) => {
    switch (rec) {
      case 'approve': return 'text-green-700 bg-green-50 border-green-200'
      case 'review': return 'text-yellow-700 bg-yellow-50 border-yellow-200'
      case 'reject': return 'text-red-700 bg-red-50 border-red-200'
      default: return 'text-gray-700 bg-gray-50 border-gray-200'
    }
  }

  const getRecommendationText = (rec: string) => {
    switch (rec) {
      case 'approve': return 'Auto-Approve - Likely a real image'
      case 'review': return 'Human Review Recommended'
      case 'reject': return 'Auto-Reject - Likely AI-generated'
      default: return rec
    }
  }

  return (
    <div className="bg-white rounded-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div className={`px-6 py-4 border-b ${getRecommendationStyle(result.recommendation)}`}>
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold">
              {getRecommendationText(result.recommendation)}
            </h2>
            <p className="text-sm opacity-75">
              Processed in {result.processing_time_ms}ms
            </p>
          </div>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${getRiskColor(result.risk_level)}`}>
            {result.risk_level.toUpperCase()} RISK
          </span>
        </div>
      </div>

      {/* Content */}
      <div className="p-6">
        <div className="grid md:grid-cols-2 gap-6">
          {/* Image Preview */}
          {previewUrl && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Analyzed Image</h3>
              <div className="rounded-lg overflow-hidden border border-gray-200">
                <img
                  src={previewUrl}
                  alt="Analyzed image"
                  className="w-full h-48 object-cover"
                />
              </div>
            </div>
          )}

          {/* Confidence Meter */}
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">AI Detection Score</h3>
            <ConfidenceMeter score={result.scores.aggregated} />
            <p className="text-center mt-2 text-sm text-gray-600">
              {result.is_ai_generated
                ? 'Likely AI-generated'
                : 'Likely a real image'}
            </p>
          </div>
        </div>

        {/* Detailed Scores */}
        <div className="mt-6">
          <h3 className="text-sm font-medium text-gray-500 mb-3">Detection Sources</h3>
          <div className="grid grid-cols-3 gap-4">
            <ScoreCard
              label="Hive AI"
              score={result.scores.hive_score}
            />
            <ScoreCard
              label="AI or Not"
              score={result.scores.aiornot_score}
            />
            <ScoreCard
              label="Forensic"
              score={result.scores.forensic_score}
            />
          </div>
        </div>

        {/* Error Message */}
        {result.error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-700">{result.error}</p>
          </div>
        )}

        {/* Request ID */}
        <div className="mt-6 pt-4 border-t border-gray-100">
          <p className="text-xs text-gray-400">
            Request ID: {result.request_id}
          </p>
        </div>
      </div>
    </div>
  )
}

function ScoreCard({ label, score }: { label: string; score: number | null }) {
  const displayScore = score !== null ? (score * 100).toFixed(1) : '--'
  const barWidth = score !== null ? score * 100 : 0

  return (
    <div className="bg-gray-50 rounded-lg p-3">
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p className="text-lg font-semibold text-gray-900">
        {score !== null ? `${displayScore}%` : 'N/A'}
      </p>
      <div className="mt-1 h-1 bg-gray-200 rounded-full overflow-hidden">
        <div
          className="h-full bg-blue-500 transition-all duration-500"
          style={{ width: `${barWidth}%` }}
        />
      </div>
    </div>
  )
}
