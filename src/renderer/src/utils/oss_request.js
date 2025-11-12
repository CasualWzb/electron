import { getAliToken, aliUpload } from '@api/passport'
import { compression } from './tool'
export async function ossRequest(fileObj, dir, maxSize) {
  try {
    const obj = await compression(fileObj, maxSize)
    const file = obj.file
    return new Promise((resolve, reject) => {
      getAliToken({
        objectName: file.name,
        dir,
        bucketName: 'public'
      })
        .then((res) => {
          const result = res.data
          const formData = new FormData()
          formData.append('key', result.key)
          formData.append('name', file.name)
          formData.append('OSSAccessKeyId', result.accessId)
          formData.append('policy', result.policy)
          formData.append('success_action_status', '200')
          formData.append('signature', result.signature)
          formData.append('file', file)
          aliUpload({ url: result.host, data: formData })
            .then(() => {
              resolve(result.key)
            })
            .catch((err) => {
              reject(err)
            })
        })
        .catch((err) => {
          reject(err)
        })
    })
  } catch (error) {
    console.log(error)
  }
}
