import axios from 'axios'
import { ElMessage } from 'element-plus'

export const TOKEN_KEY = 'campus_repair_token'

let unauthorizedHandler = null
let handlingUnauthorized = false

export function setUnauthorizedHandler(handler) {
  unauthorizedHandler = handler
}

const http = axios.create({
  baseURL: '/api',
  timeout: 15000
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => {
    const body = response.data
    if (body && typeof body.code === 'number' && body.code !== 200) {
      const message = body.message || '操作失败'
      ElMessage.error(message)
      return Promise.reject(Object.assign(new Error(message), { code: body.code }))
    }
    return body
  },
  (error) => {
    const status = error.response?.status
    const message = error.response?.data?.message

    if (status === 401) {
      if (!handlingUnauthorized) {
        handlingUnauthorized = true
        if (unauthorizedHandler) {
          unauthorizedHandler()
        } else {
          localStorage.removeItem(TOKEN_KEY)
          window.location.hash = '#/login?expired=1'
        }
        window.setTimeout(() => {
          handlingUnauthorized = false
        }, 800)
      }
    } else if (status === 403) {
      ElMessage.error(message || '无权执行该操作')
    } else if (!error.response) {
      ElMessage.error('无法连接后端服务，请确认后端已经启动')
    } else if (status >= 500) {
      ElMessage.error(message || '服务器内部错误，请稍后重试')
    }

    return Promise.reject(new Error(message || error.message || '请求失败'))
  }
)

export default http
