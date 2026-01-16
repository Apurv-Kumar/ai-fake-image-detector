'use client'

interface ConfidenceMeterProps {
  score: number // 0-1
}

export default function ConfidenceMeter({ score }: ConfidenceMeterProps) {
  const percentage = Math.round(score * 100)

  // Color gradient from green (real) to red (AI)
  const getColor = () => {
    if (score < 0.3) return '#22c55e' // green-500
    if (score < 0.6) return '#eab308' // yellow-500
    if (score < 0.85) return '#f97316' // orange-500
    return '#ef4444' // red-500
  }

  return (
    <div className="relative">
      {/* Semi-circular meter */}
      <div className="relative w-48 h-24 mx-auto overflow-hidden">
        <svg
          className="w-48 h-48"
          viewBox="0 0 200 100"
          style={{ transform: 'rotate(-90deg)', transformOrigin: 'center center' }}
        >
          {/* Background arc */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="16"
            strokeLinecap="round"
          />
          {/* Colored arc based on score */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke={getColor()}
            strokeWidth="16"
            strokeLinecap="round"
            strokeDasharray={`${score * 251.2} 251.2`}
            className="transition-all duration-1000 ease-out"
          />
        </svg>

        {/* Center text */}
        <div className="absolute inset-0 flex items-end justify-center pb-2">
          <span className="text-3xl font-bold" style={{ color: getColor() }}>
            {percentage}%
          </span>
        </div>
      </div>

      {/* Labels */}
      <div className="flex justify-between px-2 mt-1">
        <span className="text-xs text-green-600">Real</span>
        <span className="text-xs text-red-600">AI Generated</span>
      </div>
    </div>
  )
}
