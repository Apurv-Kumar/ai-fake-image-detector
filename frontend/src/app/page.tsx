'use client'

import { useState } from 'react'
import ImageUploader from '@/components/ImageUploader'
import ResultDisplay from '@/components/ResultDisplay'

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

export default function Home() {
  const [result, setResult] = useState<DetectionResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)

  const handleImageSubmit = async (imageData: string | File) => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      let body: { image_url?: string; image_base64?: string }

      if (typeof imageData === 'string') {
        // URL provided
        body = { image_url: imageData }
        setPreviewUrl(imageData)
      } else {
        // File provided - convert to base64
        const base64 = await fileToBase64(imageData)
        body = { image_base64: base64 }
        setPreviewUrl(URL.createObjectURL(imageData))
      }

      const response = await fetch(`${apiUrl}/api/v1/detect`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      })

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`)
      }

      const data: DetectionResult = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const fileToBase64 = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.readAsDataURL(file)
      reader.onload = () => resolve(reader.result as string)
      reader.onerror = (error) => reject(error)
    })
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            AI Fake Image Detector
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Detect AI-generated images for food delivery platforms.
            Upload an image or provide a URL to analyze.
          </p>
        </div>

        {/* Main Content */}
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
            <ImageUploader
              onSubmit={handleImageSubmit}
              loading={loading}
            />
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
              <p className="text-red-700">{error}</p>
            </div>
          )}

          {/* Results */}
          {result && (
            <ResultDisplay
              result={result}
              previewUrl={previewUrl}
            />
          )}
        </div>

        {/* Footer */}
        <footer className="text-center mt-12 text-gray-500">
          <p>
            Built for food delivery platforms to detect fake restaurant photos.
          </p>
          <p className="mt-2">
            <a
              href="/docs"
              className="text-blue-600 hover:underline"
              target="_blank"
            >
              API Documentation
            </a>
          </p>
        </footer>
      </div>
    </main>
  )
}
