import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    loading: false,
    businessTypes: [],
    professionalTypes: [],
    indicatorTypes: [],
    currentFilter: {
      professionalType: '',
      businessType: '',
      indicatorType: ''
    }
  }),

  getters: {
    isLoading: (state) => state.loading,
    getBusinessTypes: (state) => state.businessTypes,
    getProfessionalTypes: (state) => state.professionalTypes,
    getIndicatorTypes: (state) => state.indicatorTypes
  },

  actions: {
    setLoading(value) {
      this.loading = value
    },

    setBusinessTypes(types) {
      this.businessTypes = types
    },

    setProfessionalTypes(types) {
      this.professionalTypes = types
    },

    setIndicatorTypes(types) {
      this.indicatorTypes = types
    },

    setFilter(filter) {
      this.currentFilter = { ...this.currentFilter, ...filter }
    },

    resetFilter() {
      this.currentFilter = {
        professionalType: '',
        businessType: '',
        indicatorType: ''
      }
    }
  }
})
