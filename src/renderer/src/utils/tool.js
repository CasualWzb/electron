import Compressor from 'compressorjs'
export function compression(file, size = 1024, device = 1) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const fileSize = Number((file.size / 1024).toFixed(2))
      if (fileSize <= size) {
        resolve({
          file: file,
          origin: file,
          beforeSrc: e.target.result.src,
          afterSrc: e.target.result.src,
          beforeKB: fileSize + 'KB',
          afterKB: fileSize + 'KB',
          detail: [],
          quality: null
        })
      } else {
        compressor(file, size, e, resolve)
      }
    }
    reader.readAsDataURL(file)
  })
}
const compressor = (file, size = 1024, e, resolve) => {
  const fileSize = Number((file.size / 1024).toFixed(2))
  const now = Date.now()
  const compressWithAdjustedQuality = (quality = 0.95) => {
    console.log('压缩质量：', quality)
    const maxWidth =
      size == 1024 ? 1024 : fileSize > 30 * 1024 ? Math.max(2048, size - 1024) : Infinity
    const maxHeight =
      size == 1024 ? 1024 : fileSize > 30 * 1024 ? Math.max(2048, size - 1024) : Infinity
    console.log('maxWidth', maxWidth)
    new Compressor(file, {
      quality, // 设置压缩质量，范围从 0 到 1
      maxWidth,
      maxHeight,
      convertSize: 200000,
      success: (result) => {
        const compressedSizeInKB = Number((result.size / 1024).toFixed(2))
        console.log('压缩后的图片：' + compressedSizeInKB + 'KB')
        if (compressedSizeInKB >= size && quality > 0.1) {
          const excessRatio = (compressedSizeInKB - size) / size
          const adjustmentStep = excessRatio > 0.15 ? 0.1 : 0.05
          const adjustedQuality = Number((quality - adjustmentStep).toFixed(2))
          // 确保质量不会低于0.1，防止无限递归
          const safeQuality = Math.max(0.1, adjustedQuality)
          compressWithAdjustedQuality(safeQuality)
        } else {
          resolve({
            file: result,
            origin: result,
            beforeSrc: e.target.result.src,
            afterSrc: e.target.result.src,
            beforeKB: fileSize + 'KB',
            afterKB: compressedSizeInKB + 'KB',
            detail: [],
            quality: null
          })
        }
      },
      error: (err) => {
        // 压缩失败时的处理
        console.error('图片压缩失败：', err)
        reject(err)
      }
    })
  }
  compressWithAdjustedQuality()
}
