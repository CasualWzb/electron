import axios from 'axios'

// 创建实例时配置默认值
const instance = axios.create({
  baseURL: import.meta.env.RENDERER_API_BASEURL
})
// 添加请求拦截器
instance.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 添加响应拦截器
instance.interceptors.response.use(
  function (response) {
    return response.data
  },
  function (error) {
    return Promise.reject(error)
  }
)
export default instance
