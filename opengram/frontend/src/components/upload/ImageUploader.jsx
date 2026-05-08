import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { compressImage } from '../../utils/imageCompression'

export default function ImageUploader({ onReady }) {
  const [preview, setPreview] = useState(null)
  const [aspectRatio, setAspectRatio] = useState('SQUARE')
  const [processing, setProcessing] = useState(false)

  const onDrop = useCallback(async (accepted) => {
    const file = accepted[0]
    if (!file) return
    setProcessing(true)
    const compressed = await compressImage(file, aspectRatio)
    const url = URL.createObjectURL(compressed)
    setPreview({ url, file: compressed })
    onReady(compressed, aspectRatio)
    setProcessing(false)
  }, [aspectRatio, onReady])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': [] },
    maxFiles: 1,
  })

  const handleRatioChange = async (ratio) => {
    setAspectRatio(ratio)
    if (preview) {
      setProcessing(true)
      const compressed = await compressImage(preview.file, ratio)
      const url = URL.createObjectURL(compressed)
      setPreview({ url, file: compressed })
      onReady(compressed, ratio)
      setProcessing(false)
    }
  }

  return (
    <div className="space-y-3">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg cursor-pointer transition-colors ${
          isDragActive ? 'border-blue-400 bg-blue-50' : 'border-gray-300 hover:border-gray-400'
        }`}
      >
        <input {...getInputProps()} />
        {preview ? (
          <div
            className="relative overflow-hidden rounded-lg bg-black"
            style={{ paddingTop: aspectRatio === 'PORTRAIT' ? '125%' : '100%' }}
          >
            <img src={preview.url} alt="preview" className="absolute inset-0 w-full h-full object-cover" />
            {processing && (
              <div className="absolute inset-0 bg-black/50 flex items-center justify-center text-white text-sm">
                Processing…
              </div>
            )}
          </div>
        ) : (
          <div className="py-16 flex flex-col items-center gap-2 text-gray-400">
            <svg className="w-12 h-12" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
            </svg>
            <p className="text-sm font-medium">{isDragActive ? 'Drop it here' : 'Drag & drop or tap to select'}</p>
            <p className="text-xs text-gray-400">JPG, PNG, GIF up to 10MB</p>
          </div>
        )}
      </div>

      {/* Aspect ratio toggle */}
      <div className="flex gap-2">
        {['SQUARE', 'PORTRAIT'].map(r => (
          <button
            key={r}
            type="button"
            onClick={() => handleRatioChange(r)}
            className={`flex-1 py-1.5 text-sm rounded border font-medium transition-colors ${
              aspectRatio === r ? 'bg-gray-900 text-white border-gray-900' : 'bg-white text-gray-700 border-gray-300'
            }`}
          >
            {r === 'SQUARE' ? '1:1 Square' : '4:5 Portrait'}
          </button>
        ))}
      </div>
    </div>
  )
}
