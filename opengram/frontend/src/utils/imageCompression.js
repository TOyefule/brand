import imageCompression from 'browser-image-compression'

export async function compressImage(file, aspectRatio = 'SQUARE') {
  const maxRatio = aspectRatio === 'PORTRAIT' ? 4 / 5 : 1

  const compressed = await imageCompression(file, {
    maxSizeMB: 1,
    maxWidthOrHeight: 1080,
    useWebWorker: true,
  })

  return new Promise((resolve) => {
    const url = URL.createObjectURL(compressed)
    const img = new Image()
    img.onload = () => {
      const canvas = document.createElement('canvas')
      const srcRatio = img.width / img.height
      let sx = 0, sy = 0, sw = img.width, sh = img.height

      if (srcRatio > maxRatio) {
        sw = img.height * maxRatio
        sx = (img.width - sw) / 2
      } else if (srcRatio < maxRatio) {
        sh = img.width / maxRatio
        sy = (img.height - sh) / 2
      }

      const outW = aspectRatio === 'PORTRAIT' ? 864 : 1080
      const outH = aspectRatio === 'PORTRAIT' ? 1080 : 1080
      canvas.width = outW
      canvas.height = outH
      canvas.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, outW, outH)
      URL.revokeObjectURL(url)
      canvas.toBlob(blob => resolve(new File([blob], compressed.name, { type: 'image/jpeg' })), 'image/jpeg', 0.85)
    }
    img.src = url
  })
}
