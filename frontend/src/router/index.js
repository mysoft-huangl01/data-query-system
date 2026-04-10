import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import DataImport from '../views/DataImport.vue'
import DataQuery from '../views/DataQuery.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: {
      title: '首页'
    }
  },
  {
    path: '/import',
    name: 'DataImport',
    component: DataImport,
    meta: {
      title: '数据导入'
    }
  },
  {
    path: '/query',
    name: 'DataQuery',
    component: DataQuery,
    meta: {
      title: '数据查询'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
