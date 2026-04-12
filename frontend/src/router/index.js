import { createRouter, createWebHistory } from 'vue-router'
import DataImport from '../views/DataImport.vue'
import DataQuery from '../views/DataQuery.vue'

const routes = [
  {
    path: '/',
    name: 'DataQueryHome',
    component: DataQuery,
    meta: {
      title: '指标数据查询'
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
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
