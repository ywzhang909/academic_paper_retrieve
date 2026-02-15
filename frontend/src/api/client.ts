import axios, { AxiosResponse } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor - log all outgoing requests
api.interceptors.request.use(
  (config) => {
    const timestamp = new Date().toISOString()
    const method = config.method?.toUpperCase() || 'UNKNOWN'
    const url = config.url || 'unknown'
    const params = config.params ? JSON.stringify(config.params) : 'none'
    const data = config.data ? JSON.stringify(config.data) : 'none'
    
    console.group(`🔵 [API Request] ${timestamp}`)
    console.log(`Method: ${method}`)
    console.log(`URL: ${url}`)
    console.log(`Params: ${params}`)
    console.log(`Data: ${data}`)
    console.groupEnd()
    
    return config
  },
  (error) => {
    console.error('🔴 [API Request Error]', error)
    return Promise.reject(error)
  }
)

// Response interceptor - log all responses
api.interceptors.response.use(
  (response: AxiosResponse) => {
    const timestamp = new Date().toISOString()
    const url = response.config.url || 'unknown'
    const status = response.status
    const statusText = response.statusText
    const responseData = JSON.stringify(response.data)
    
    console.group(`🟢 [API Response] ${timestamp}`)
    console.log(`URL: ${url}`)
    console.log(`Status: ${status} ${statusText}`)
    console.log(`Response: ${responseData.substring(0, 500)}${responseData.length > 500 ? '...' : ''}`)
    console.groupEnd()
    
    return response
  },
  (error) => {
    const timestamp = new Date().toISOString()
    const url = error.config?.url || 'unknown'
    const status = error.response?.status || 'network error'
    const statusText = error.response?.statusText || error.message
    
    console.group(`🔴 [API Error] ${timestamp}`)
    console.log(`URL: ${url}`)
    console.log(`Status: ${status} ${statusText}`)
    console.log(`Error: ${error.message}`)
    if (error.response?.data) {
      console.log(`Response Data: ${JSON.stringify(error.response.data)}`)
    }
    console.groupEnd()
    
    return Promise.reject(error)
  }
)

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

export interface CollectionUpdate {
  name?: string
  description?: string
}

export interface Recommendation {
  id: string
  title: string
  authors: { name: string; affiliation?: string }[]
  year: number | null
  venue: string | null
  abstract: string | null
  relevance_score: number
}

export interface SearchFilters {
  year_range: number[]
  venues: string[]
  document_types: string[]
  open_access: boolean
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
    const response = await api.post('/papers/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },

  // Get paper recommendations
  recommendations: async (collection_id?: string, limit: number = 10) => {
    const response = await api.get('/papers/recommendations', {
      params: { collection_id, limit },
    })
    return response.data.recommendations as Recommendation[]
  },

  // Download paper PDF
  download: async (id: string) => {
    const response = await api.get(`/papers/${id}/download`, {
      responseType: 'blob',
    })
    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    const contentDisposition = response.headers['content-disposition']
    let fileName = 'paper.pdf'
    if (contentDisposition) {
      const fileNameMatch = contentDisposition.match(/filename="(.+)"/)
      if (fileNameMatch.length === 2) fileName = fileNameMatch[1]
    }
    link.setAttribute('download', fileName)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },

  // Get paper citation in various formats
  getCitation: async (id: string, format: 'plain' | 'bibtex' | 'ris' | 'endnote' = 'plain') => {
    const response = await api.get(`/papers/${id}/citation`, {
      params: { format },
    })
    return response.data as string
  },

  // Batch operations on papers
  batchOperation: async (data: {
    action: 'add_tags' | 'remove_tags' | 'add_to_collection' | 'remove_from_collection' | 'delete'
    paper_ids: string[]
    tag_ids?: string[]
    collection_id?: string
  }) => {
    const response = await api.post('/papers/batch', data)
    return response.data
  },

  // Integrity check
  integrityCheck: async (data: { paper_id?: string; text?: string }) => {
    const response = await api.post('/papers/integrity-check', data)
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
  list: async (with_counts?: boolean) => {
    const response = await api.get('/tags', { params: { with_counts } })
    return response.data as Tag[]
  },

  create: async (data: { name: string; color?: string; description?: string }) => {
    const response = await api.post('/tags', data)
    return response.data
  },

  update: async (id: string, data: { name?: string; color?: string; description?: string }) => {
    const response = await api.patch(`/tags/${id}`, data)
    return response.data
  },

  delete: async (id: string) => {
    await api.delete(`/tags/${id}`)
  },

  addToPaper: async (paperId: string, tagId: string) => {
    await api.post(`/papers/${paperId}/tags/${tagId}`)
  },

  removeFromPaper: async (paperId: string, tagId: string) => {
    await api.delete(`/papers/${paperId}/tags/${tagId}`)
  },
}

export const collectionsApi = {
  list: async (search?: string) => {
    const response = await api.get('/collections', { params: { search } })
    return response.data as Collection[]
  },

  recommendations: async (limit: number = 10) => {
    const response = await api.get('/collections/recommendations', { params: { limit } })
    return response.data as Collection[]
  },

  create: async (data: { name: string; description?: string; parent_id?: string }) => {
    const response = await api.post('/collections', data)
    return response.data
  },

  update: async (id: string, data: CollectionUpdate) => {
    const response = await api.patch(`/collections/${id}`, data)
    return response.data
  },

  delete: async (id: string) => {
    await api.delete(`/collections/${id}`)
  },

  addPaper: async (collectionId: string, paperId: string) => {
    await api.post(`/collections/${collectionId}/papers/${paperId}`)
  },

  removePaper: async (collectionId: string, paperId: string) => {
    await api.delete(`/collections/${collectionId}/papers/${paperId}`)
  },
}

// RSS Types
export interface RSSFeed {
  id: string
  name: string
  url: string
  feed_type: string | null
  venue: string | null
  description: string | null
  is_active: boolean
  last_fetched_at: string | null
  created_at: string
  updated_at: string
  entry_count: number
  unread_count: number
}

export interface RSSEntry {
  id: string
  feed_id: string
  guid: string | null
  title: string
  link: string | null
  description: string | null
  content: string | null
  author: string | null
  published: string | null
  updated: string | null
  doi: string | null
  arxiv_id: string | null
  is_read: boolean
  is_saved: boolean
  paper_id: string | null
  created_at: string
}

export interface RSSFeedWithEntries extends RSSFeed {
  entries: RSSEntry[]
  total_entries: number
}

export interface RSSPreset {
  category: string
  feeds: Array<{
    name: string
    url: string
    venue: string
    feed_type: string
    description: string
  }>
}

export const rssApi = {
  // Get preset feeds
  presets: async () => {
    const response = await api.get('/rss/presets')
    return response.data as RSSPreset[]
  },

  // Feed CRUD
  listFeeds: async (params?: { feed_type?: string; is_active?: boolean }) => {
    const response = await api.get('/rss/feeds', { params })
    return response.data as RSSFeed[]
  },

  createFeed: async (data: {
    name: string
    url: string
    feed_type?: string
    venue?: string
    description?: string
    fetch_interval_minutes?: number
  }) => {
    const response = await api.post('/rss/feeds', data)
    return response.data as RSSFeed
  },

  getFeed: async (id: string) => {
    const response = await api.get(`/rss/feeds/${id}`)
    return response.data as RSSFeedWithEntries
  },

  updateFeed: async (id: string, data: Partial<RSSFeed>) => {
    const response = await api.patch(`/rss/feeds/${id}`, data)
    return response.data as RSSFeed
  },

  deleteFeed: async (id: string) => {
    await api.delete(`/rss/feeds/${id}`)
  },

  // Fetch feeds
  fetchFeed: async (id: string) => {
    const response = await api.post(`/rss/feeds/${id}/fetch`)
    return response.data
  },

  fetchAllFeeds: async () => {
    const response = await api.post('/rss/feeds/fetch-all')
    return response.data
  },

  // Entries
  listEntries: async (params?: {
    feed_id?: string
    is_read?: boolean
    is_saved?: boolean
    page?: number
    page_size?: number
  }) => {
    const response = await api.get('/rss/entries', { params })
    return response.data as {
      items: RSSEntry[]
      total: number
      page: number
      page_size: number
    }
  },

  getEntry: async (id: string) => {
    const response = await api.get(`/rss/entries/${id}`)
    return response.data as RSSEntry
  },

  markAsRead: async (id: string) => {
    await api.post(`/rss/entries/${id}/read`)
  },

  markAsUnread: async (id: string) => {
    await api.delete(`/rss/entries/${id}/read`)
  },

  saveToLibrary: async (id: string) => {
    const response = await api.post(`/rss/entries/${id}/save`)
    return response.data
  },

  getUnreadCount: async (feedId?: string) => {
    const response = await api.get('/rss/unread-count', { params: { feed_id: feedId } })
    return response.data as { unread_count: number; feed_id: string | null }
  },
}
