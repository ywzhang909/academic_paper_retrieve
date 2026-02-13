import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Types
export interface Paper {
  id: string
  title: string | null
  abstract: string | null
  authors: { name: string; affiliation?: string }[]
  year: number | null
  venue: string | null
  doi: string | null
  status: 'pending' | 'processing' | 'completed' | 'failed'
  tags: Tag[]
  created_at: string
  updated_at: string
}

export interface Tag {
  id: string
  name: string
  color: string | null
}

export interface Collection {
  id: string
  name: string
  description: string | null
  parent_id: string | null
  paper_count: number
}

export interface SearchQuery {
  q: string
  filters?: Record<string, unknown>
  page?: number
  page_size?: number
  sort_by?: string
}

export interface SearchResult {
  query: string
  results: Array<{
    paper: Paper
    score: number
    highlights?: Record<string, string[]>
  }>
  total: number
  page: number
  page_size: number
}

// API Functions
export const papersApi = {
  list: async (params?: { 
    page?: number
    page_size?: number
    status?: string
    collection_id?: string
    tag_id?: string
    search?: string
  }) => {
    const response = await api.get('/papers', { params })
    return response.data
  },

  get: async (id: string) => {
    const response = await api.get(`/papers/${id}`)
    return response.data as Paper
  },

  update: async (id: string, data: Partial<Paper>) => {
    const response = await api.patch(`/papers/${id}`, data)
    return response.data
  },

  delete: async (id: string) => {
    await api.delete(`/papers/${id}`)
  },

  upload: async (file: File, collection_id?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (collection_id) {
      formData.append('collection_id', collection_id)
    }
    const response = await api.post('/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },
}

export const searchApi = {
  search: async (query: SearchQuery) => {
    const response = await api.post('/search', query)
    return response.data as SearchResult
  },

  suggestions: async (q: string, limit: number = 10) => {
    const response = await api.get('/search/suggestions', {
      params: { q, limit },
    })
    return response.data
  },
}

export const tagsApi = {
  list: async () => {
    const response = await api.get('/tags')
    return response.data as Tag[]
  },

  create: async (data: { name: string; color?: string; description?: string }) => {
    const response = await api.post('/tags', data)
    return response.data
  },

  addToPaper: async (paperId: string, tagId: string) => {
    await api.post(`/papers/${paperId}/tags/${tagId}`)
  },

  removeFromPaper: async (paperId: string, tagId: string) => {
    await api.delete(`/papers/${paperId}/tags/${tagId}`)
  },
}

export const collectionsApi = {
  list: async () => {
    const response = await api.get('/collections')
    return response.data as Collection[]
  },

  create: async (data: { name: string; description?: string; parent_id?: string }) => {
    const response = await api.post('/collections', data)
    return response.data
  },

  addPaper: async (collectionId: string, paperId: string) => {
    await api.post(`/collections/${collectionId}/papers/${paperId}`)
  },

  removePaper: async (collectionId: string, paperId: string) => {
    await api.delete(`/collections/${collectionId}/papers/${paperId}`)
  },
}
