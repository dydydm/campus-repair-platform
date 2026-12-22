import { createRouter, createWebHashHistory } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { public: true, title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue'),
    meta: { public: true, title: '注册新账号' }
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/DashboardView.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'admin/users',
        name: 'AccountManage',
        component: () => import('../views/AccountManageView.vue'),
        meta: { title: '账号管理', roles: ['ADMIN'] }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/ProfileView.vue'),
        meta: { title: '个人中心' }
      },
      {
        path: 'password',
        name: 'Password',
        component: () => import('../views/PasswordView.vue'),
        meta: { title: '修改密码' }
      },
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '设备台账',
          roles: ['ADMIN'],
          module: '设备台账管理',
          icon: 'Monitor',
          description: '设备新增、修改、删除、条件查询与 Excel 批量导入将在后续阶段实现。'
        }
      },
      {
        path: 'orders',
        name: 'Orders',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '工单管理',
          roles: ['ADMIN', 'WORKER'],
          module: '报修与工单管理',
          icon: 'Tickets',
          description: '派单、改派、接单、拒单、维修记录与工单查询将在后续阶段实现。'
        }
      },
      {
        path: 'knowledge',
        name: 'Knowledge',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '维修知识库',
          roles: ['ADMIN', 'WORKER'],
          module: '维修知识库',
          icon: 'Collection',
          description: '知识条目维护、检索与工单归档生成条目将在后续阶段实现。'
        }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '统计报表',
          roles: ['ADMIN'],
          module: '统计报表',
          icon: 'DataAnalysis',
          description: '工单趋势、故障类型分布、维修时长统计与报表导出将在后续阶段实现。'
        }
      },
      {
        path: 'messages',
        name: 'Messages',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '消息通知',
          module: '消息通知',
          icon: 'Bell',
          description: '工单状态变更通知、消息列表与已读处理将在后续阶段实现。'
        }
      },
      {
        path: 'repair',
        name: 'Repair',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '我要报修',
          roles: ['STUDENT'],
          module: '报修申请',
          icon: 'EditPen',
          description: '选择设备、填写故障类型与故障信息、上传现场图片将在后续阶段实现。'
        }
      },
      {
        path: 'my-orders',
        name: 'MyOrders',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '我的报修',
          roles: ['STUDENT'],
          module: '我的报修',
          icon: 'Tickets',
          description: '查看本人报修记录、进度与撤回申请将在后续阶段实现。'
        }
      },
      {
        path: 'worker/orders',
        name: 'WorkerOrders',
        component: () => import('../views/PlaceholderView.vue'),
        meta: {
          title: '待办工单',
          roles: ['WORKER'],
          module: '维修工单',
          icon: 'List',
          description: '接单、拒单、填写维修记录与提交验收将在后续阶段实现。'
        }
      },
      {
        path: ':pathMatch(.*)*',
        name: 'NotFound',
        component: () => import('../views/NotFoundView.vue'),
        meta: { title: '页面不存在' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.loaded) {
    await auth.fetchMe()
  }

  if (to.meta.public) {
    if (auth.isLoggedIn && (to.name === 'Login' || to.name === 'Register')) {
      return '/dashboard'
    }
    return true
  }

  if (!auth.isLoggedIn) {
    return {
      path: '/login',
      query: { redirect: to.fullPath }
    }
  }

  if (to.meta.roles && !to.meta.roles.includes(auth.roleCode)) {
    ElMessage.warning('当前角色无权访问该页面')
    return '/dashboard'
  }

  return true
})

router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} - 校园维修服务平台`
    : '校园维修服务平台'
})

export default router
