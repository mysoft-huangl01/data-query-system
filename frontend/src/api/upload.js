import request from './index'

export const uploadExcel = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  return request.post('/upload/excel', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress: (progressEvent) => {
      const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      console.log(`Upload progress: ${progress}%`)
    }
  })
}

export const getUploadStats = async () => {
  return request.get('/upload/stats')
}

export const clearCache = async () => {
  return request.delete('/upload/cache')
}

export const generateMockData = async () => {
  return request.post('/upload/mock-data')
}
