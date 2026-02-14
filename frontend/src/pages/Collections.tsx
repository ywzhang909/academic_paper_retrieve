import React from 'react'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  FolderPlus,
  MoreVertical,
  ChevronRight,
  Folder,
  Search
} from 'lucide-react'
import { collectionsApi, Collection } from '@/api/client'

export function Collections() {
  const [collections, setCollections] = React.useState<Collection[]>([])
  const [searchQuery, setSearchQuery] = React.useState('')
  const [expanded, setExpanded] = React.useState<Set<string>>(new Set(['1', '3']))

  // Load collections on mount
  React.useEffect(() => {
    loadCollections()
  }, [])

  // Load collections when search query changes
  React.useEffect(() => {
    loadCollections(searchQuery)
  }, [searchQuery])

  const loadCollections = async (search?: string) => {
    try {
      const data = await collectionsApi.list(search)
      setCollections(data)
    } catch (error) {
      console.error('Failed to load collections:', error)
    }
  }

  const toggleExpand = (id: string) => {
    const newSet = new Set(expanded)
    if (newSet.has(id)) {
      newSet.delete(id)
    } else {
      newSet.add(id)
    }
    setExpanded(newSet)
  }

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(e.target.value)
  }

  // Handle new collection creation
  const handleCreateCollection = async () => {
    const name = prompt('请输入收藏夹名称:')
    if (name) {
      try {
        await collectionsApi.create({ name, description: '' })
        loadCollections(searchQuery)
      } catch (error) {
        console.error('Failed to create collection:', error)
        alert('创建收藏夹失败，请重试')
      }
    }
  }

  // Handle new collection from empty state
  const handleCreateFirstCollection = async () => {
    await handleCreateCollection()
  }

  return (
    <MainLayout>
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-heading font-semibold text-neutral-900">
              收藏夹
            </h1>
            <p className="text-neutral-600 mt-1">
              管理你的文献分类和项目
            </p>
          </div>
          <button className="btn-primary gap-2" onClick={handleCreateCollection}>
            <FolderPlus className="w-4 h-4" />
            新建收藏夹
          </button>
        </div>

        {/* Search */}
        <div className="relative mb-6">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-400" />
          <input
            type="text"
            placeholder="搜索收藏夹..."
            className="w-full pl-10 pr-4 py-2 bg-white border border-neutral-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500"
            value={searchQuery}
            onChange={handleSearchChange}
          />
        </div>

        {/* Collections List */}
        <div className="space-y-2">
          {collections.map((collection) => (
            <div key={collection.id} className="card">
              {/* Collection Header */}
              <div 
                className="flex items-center gap-3 p-4 cursor-pointer hover:bg-neutral-50"
                onClick={() => toggleExpand(collection.id)}
              >
                <ChevronRight 
                  className={`w-5 h-5 text-neutral-400 transition-transform ${
                    expanded.has(collection.id) ? 'rotate-90' : ''
                  }`} 
                />
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                  <Folder className="w-5 h-5 text-primary-700" />
                </div>
                <div className="flex-1">
                  <h3 className="font-medium text-neutral-900">{collection.name}</h3>
                  {collection.description && (
                    <p className="text-sm text-neutral-500">{collection.description}</p>
                  )}
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm text-neutral-500">
                    {collection.paper_count} 篇文献
                  </span>
                  <button className="p-2 hover:bg-neutral-100 rounded-md">
                    <MoreVertical className="w-4 h-4 text-neutral-500" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Empty State */}
        {collections.length === 0 && (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-neutral-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <Folder className="w-8 h-8 text-neutral-400" />
            </div>
            <h3 className="text-lg font-medium text-neutral-900">还没有收藏夹</h3>
            <p className="text-neutral-600 mt-1">
              创建收藏夹来组织你的文献
            </p>
            <button className="btn-primary mt-4 gap-2" onClick={handleCreateFirstCollection}>
              <FolderPlus className="w-4 h-4" />
              创建第一个收藏夹
            </button>
          </div>
        )}
      </div>
    </MainLayout>
  )
}
