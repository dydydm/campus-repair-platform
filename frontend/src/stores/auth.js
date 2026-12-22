import { defineStore } from 'pinia'
import http, { TOKEN_KEY } from '../api/http'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: null,
    role: '',
    roleCode: '',
    menus: [],
    loaded: false
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    isAdmin: (state) => state.roleCode === 'ADMIN',
    displayName: (state) => state.user?.name || state.user?.username || '用户'
  },
  actions: {
    setSession(data) {
      this.token = data.token
      this.user = data.user
      this.role = data.role
      this.roleCode = data.roleCode
      this.menus = data.menus || []
      this.loaded = true
      localStorage.setItem(TOKEN_KEY, data.token)
    },
    async login(form) {
      const result = await http.post('/auth/login', form)
      this.setSession(result.data)
      return result
    },
    async register(form) {
      return http.post('/auth/register', form)
    },
    async fetchMe() {
      if (!this.token) {
        this.loaded = true
        return
      }
      try {
        const result = await http.get('/auth/me')
        const data = result.data
        this.user = data.user
        this.role = data.role
        this.roleCode = data.roleCode
        this.menus = data.menus || []
      } catch {
        this.clear()
      } finally {
        this.loaded = true
      }
    },
    async logout() {
      try {
        await http.post('/auth/logout')
      } catch {
        // 会话已失效时，本地退出依然需要完成。
      }
      this.clear()
    },
    updateUser(patch) {
      if (this.user) {
        this.user = { ...this.user, ...patch }
      }
    },
    clear() {
      this.token = ''
      this.user = null
      this.role = ''
      this.roleCode = ''
      this.menus = []
      this.loaded = true
      localStorage.removeItem(TOKEN_KEY)
    }
  }
})
