const API = '/api/v1'

async function fetchAPI(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

export const api = {
  // 专家
  listExperts: (params = {}) => {
    const qs = new URLSearchParams()
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== '') qs.set(k, v)
    })
    return fetchAPI(`/experts?${qs}`)
  },
  getExpert: (id) => fetchAPI(`/experts/${id}`),
  createExpert: (data) => fetchAPI('/experts', { method: 'POST', body: JSON.stringify(data) }),
  updateExpert: (id, data) => fetchAPI(`/experts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteExpert: (id) => fetchAPI(`/experts/${id}`, { method: 'DELETE' }),

  // 标签
  listTags: (category) => fetchAPI(`/tags${category ? `?category=${category}` : ''}`),
  createTag: (data) => fetchAPI('/tags', { method: 'POST', body: JSON.stringify(data) }),
  updateTag: (id, data) => fetchAPI(`/tags/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteTag: (id) => fetchAPI(`/tags/${id}`, { method: 'DELETE' }),
  assignTags: (expertId, tagIds) => fetchAPI(`/experts/${expertId}/tags`, { method: 'POST', body: JSON.stringify({ tag_ids: tagIds }) }),
  removeTag: (expertId, tagId) => fetchAPI(`/experts/${expertId}/tags/${tagId}`, { method: 'DELETE' }),

  // 沟通记录
  listCommunications: (expertId) => fetchAPI(`/experts/${expertId}/communications`),
  createCommunication: (expertId, data) => fetchAPI(`/experts/${expertId}/communications`, { method: 'POST', body: JSON.stringify(data) }),

  // 项目成果
  listOutcomes: (expertId) => fetchAPI(`/experts/${expertId}/outcomes`),
  createOutcome: (expertId, data) => fetchAPI(`/experts/${expertId}/outcomes`, { method: 'POST', body: JSON.stringify(data) }),

  // 硕博联培
  listAllTraining: (status) => fetchAPI(`/training${status ? `?status=${status}` : ''}`),
  createTraining: (expertId, data) => fetchAPI(`/experts/${expertId}/training`, { method: 'POST', body: JSON.stringify(data) }),
  updateTraining: (id, data) => fetchAPI(`/training/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteTraining: (id) => fetchAPI(`/training/${id}`, { method: 'DELETE' }),

  // 数据质量
  dataQuality: () => fetchAPI('/data-quality/experts'),
  fieldStats: () => fetchAPI('/data-quality/field-stats'),
}
