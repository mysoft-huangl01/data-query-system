import request from './index'

export const getProfessionalTypes = async () => {
  return request.get('/query/professional-types')
}

export const getBusinessTypes = async () => {
  return request.get('/query/business-types')
}

export const getIndicatorTypes = async (professionalType) => {
  return request.get('/query/indicator-types', {
    params: professionalType ? { professional_type: professionalType } : undefined
  })
}

export const getIndicatorNames = async (professionalType) => {
  return request.get('/query/indicator-names', {
    params: { professional_type: professionalType }
  })
}

export const queryBusiness = async (filters) => {
  return request.post('/query/business', filters)
}

export const queryPivot = async (filters) => {
  return request.post('/query/pivot', filters)
}

export const getTotalCount = async (filters) => {
  return request.post('/query/count', filters)
}

export const getCostSummary = async (filters, displayMode = 'mode1') => {
  return request.post('/query/cost-summary', {
    ...filters,
    display_mode: displayMode
  })
}
