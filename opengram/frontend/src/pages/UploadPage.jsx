import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { createPost } from '../api/posts'
import ImageUploader from '../components/upload/ImageUploader'

export default function UploadPage() {
  const [file, setFile] = useState(null)
  const [aspectRatio, setAspectRatio] = useState('SQUARE')
  const [caption, setCaption] = useState('')
  const [progress, setProgress] = useState(0)
  const [submitting, setSubmitting] = useState(false)
  const navigate = useNavigate()

  const handleReady = useCallback((f, ratio) => {
    setFile(f)
    setAspectRatio(ratio)
  }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    if (!file || submitting) return
    setSubmitting(true)
    setProgress(10)

    // Simulate smooth progress up to 90% while upload happens
    const interval = setInterval(() => {
      setProgress(p => Math.min(p + Math.random() * 15, 90))
    }, 300)

    try {
      const post = await createPost(file, caption, aspectRatio)
      clearInterval(interval)
      setProgress(100)
      setTimeout(() => navigate(`/p/${post.id}`), 400)
    } catch (err) {
      clearInterval(interval)
      setProgress(0)
      alert(err.response?.data?.error ?? 'Upload failed. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-lg mx-auto px-4 py-6">
      <h2 className="text-lg font-semibold mb-4">New Post</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <ImageUploader onReady={handleReady} />

        <textarea
          value={caption}
          onChange={e => setCaption(e.target.value)}
          maxLength={2200}
          rows={3}
          placeholder="Write a caption…"
          className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:border-gray-400 resize-none"
        />

        {submitting && (
          <div className="w-full bg-gray-200 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-blue-500 h-full rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        )}

        <button
          type="submit"
          disabled={!file || submitting}
          className="w-full py-2.5 rounded bg-blue-500 text-white font-semibold text-sm hover:bg-blue-600 disabled:opacity-50"
        >
          {submitting ? 'Sharing…' : 'Share'}
        </button>
      </form>
    </div>
  )
}
