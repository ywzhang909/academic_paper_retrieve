import React from 'react'
import { Link } from '@tanstack/react-router'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  Folder, 
  Upload, 
  MoreVertical,
  Search,
  Filter,
  Grid3X3,
  List
} from 'lucide-react'
import { papersApi, tagsApi } from '@/api/client'

interface Paper {
  id: string
  title: string
  authors: string[]
  year: number
  venue: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  tags: { id: string; name: string; color: string }[]
}

const mockPapers: Paper[] = [
  {
    id: '1',
    title: 'Graph Neural Networks for Materials Discovery: A Comprehensive Review',
    authors: ['J. Smith', 'A. Chen', 'M. Johnson'],
    year: 2024,
    venue: 'Nature Materials',
    status: 'completed',
    tags: [
      { id: '1', name: 'GNN', color: '#0ca678' },
      { id: '2', name: 'Materials', color: '#228be6' },
    ],
  },
  {
    id: '2',
    title: 'Nonlinear Optical Properties of Two-Dimensional Materials',
    authors: ['L. Wang', 'K. Zhang'],
    year: 2024,
    venue: 'Science Advances',
    status: 'completed',
    tags: [
      { id: '3', name: 'Optics', color: '#7950f2' },
    ],
  },
  {
    id: '3',
    title: 'Deep Learning Approaches for Scientific Discovery',
    authors: ['R. Brown', 'S. Davis'],
    year: 2023,
    venue: 'PNAS',
    status: 'processing',
    tags: [],
  },
]

const folders = [
  { name: '全部文献', count: 1240, icon: Folder },
  { name: '未分类', count: 45, icon: Folder },
  { name: '初筛文献', count: 328, icon: Folder },
  { name: '精读文献', count: 156, icon: Folder },
]

const tags = [
  { name: '机器学习', count: 89, color: '#0ca678' },
  { name: '材料科学', count: 67, color: '#228be6' },
  { name: '光学', count: 45, color: '#7950f2' },
  { name: '神经网络', count: 123, color: '#f03e3e' },
]

export function Library() {
  const [viewMode, setViewMode] = React.useState<'list' | 'grid'>('list')
  const [selectedPapers, setSelectedPapers] = React.useState<Set<string>>(new Set())

  const toggleSelection = (id: string) => {
    const newSet = new Set(selectedPapers)
    if (newSet.has(id)) {
      newSet.delete(id)
    } else {
      newSet.add(id)
    }
    setSelectedPapers(newSet)
  }

  // Handle export selected papers as BibTeX
  const handleExport = async () => {
    if (selectedPapers.size === 0) {
      alert('请先选择要导出的文献')
      return
    }
    try {
      const paperIds = Array.from(selectedPapers)
      const citations: string[] = []
      
      for (const paperId of paperIds) {
        const citation = await papersApi.getCitation(paperId, 'bibtex')
        citations.push(citation)
      }
      
      const bibtexContent = citations.join('\n\n')
      await navigator.clipboard.writeText(bibtexContent)
      alert(`已导出 ${paperIds.length} 篇文献的 BibTeX 引用到剪贴板`)
    } catch (error) {
      console.error('Failed to export:', error)
      alert('导出失败，请重试')
    }
  }

  // Handle add tags to selected papers
  const handleAddTags = async () => {
    if (selectedPapers.size === 0) {
      alert('请先选择要添加标签的文献')
      return
    }
    const tagName = prompt('请输入标签名称:')
    if (!tagName) return
    
    try {
      // Create the tag first
      const tag = await tagsApi.create({ name: tagName })
      
      // Add tag to all selected papers
      const paperIds = Array.from(selectedPapers)
      for (const paperId of paperIds) {
        await tagsApi.addToPaper(paperId, tag.id)
      }
      
      alert(`已添加标签 "${tagName}" 到 ${paperIds.length} 篇文献`)
      setSelectedPapers(new Set())
    } catch (error) {
      console.error('Failed to add tags:', error)
      alert('添加标签失败，请重试')
    }
  }

  // Handle delete selected papers
  const handleDelete = async () => {
    if (selectedPapers.size === 0) {
      alert('请先选择要删除的文献')
      return
    }
    
    const confirmDelete = confirm(`确定要删除选中的 ${selectedPapers.size} 篇文献吗？此操作不可撤销。`)
    if (!confirmDelete) return
    
    try {
      const paperIds = Array.from(selectedPapers)
      for (const paperId of paperIds) {
        await papersApi.delete(paperId)
      }
      
      alert(`已删除 ${paperIds.length} 篇文献`)
      setSelectedPapers(new Set())
      // Optionally reload papers here
    } catch (error) {
      console.error('Failed to delete papers:', error)
      alert('删除失败，请重试')
    }
  }

  return (
    <MainLayout>
      <div className="flex gap-6">
        {/* Sidebar */}
        <div className="w-60 flex-shrink-0">
          <div className="card">
            <div className="p-4 border-b border-neutral-200">
              <button className="w-full btn-primary gap-2">
                <Upload className="w-4 h-4" />
                上传PDF
              </button>
            </div>

            <div className="p-4">
              <div className="space-y-1">
                {folders.map((folder) => (
                  <button
                    key={folder.name}
                    className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm text-neutral-700 hover:bg-neutral-100"
                  >
                    <folder.icon className="w-4 h-4 text-neutral-500" />
                    <span className="flex-1 text-left">{folder.name}</span>
                    <span className="text-xs text-neutral-500">{folder.count}</span>
                  </button>
                ))}
              </div>
            </div>

            <div className="p-4 border-t border-neutral-200">
              <div className="text-xs font-medium text-neutral-500 uppercase tracking-wider mb-2">
                标签
              </div>
              <div className="space-y-1">
                {tags.map((tag) => (
                  <button
                    key={tag.name}
                    className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm text-neutral-700 hover:bg-neutral-100"
                  >
                    <span
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: tag.color }}
                    />
                    <span className="flex-1 text-left">{tag.name}</span>
                    <span className="text-xs text-neutral-500">{tag.count}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1">
          {/* Toolbar */}
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-4">
              <h1 className="text-xl font-heading font-semibold text-neutral-900">
                全部文献
              </h1>
              <span className="text-sm text-neutral-500">1,240 篇</span>
            </div>

            <div className="flex items-center gap-2">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-400" />
                <input
                  type="text"
                  placeholder="搜索文献..."
                  className="pl-9 pr-4 py-2 bg-white border border-neutral-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
              </div>
              <button className="btn-secondary gap-2">
                <Filter className="w-4 h-4" />
                筛选
              </button>
              <div className="flex bg-white border border-neutral-200 rounded-lg overflow-hidden">
                <button
                  onClick={() => setViewMode('list')}
                  className={`p-2 ${viewMode === 'list' ? 'bg-neutral-100' : ''}`}
                >
                  <List className="w-4 h-4" />
                </button>
                <button
                  onClick={() => setViewMode('grid')}
                  className={`p-2 ${viewMode === 'grid' ? 'bg-neutral-100' : ''}`}
                >
                  <Grid3X3 className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>

          {/* Bulk Actions */}
          {selectedPapers.size > 0 && (
            <div className="mb-4 p-3 bg-primary-50 border border-primary-200 rounded-lg flex items-center justify-between">
              <span className="text-sm text-primary-900">
                已选择 {selectedPapers.size} 篇文献
              </span>
              <div className="flex gap-2">
                <button 
                  className="text-sm text-primary-700 hover:text-primary-800"
                  onClick={handleAddTags}
                >
                  添加标签
                </button>
                <button 
                  className="text-sm text-primary-700 hover:text-primary-800"
                  onClick={handleExport}
                >
                  导出
                </button>
                <button 
                  className="text-sm text-accent-700 hover:text-accent-800"
                  onClick={handleDelete}
                >
                  删除
                </button>
              </div>
            </div>
          )}

          {/* Paper List */}
          <div className="space-y-2">
            {mockPapers.map((paper) => (
              <div
                key={paper.id}
                className={`card p-4 hover:shadow-md transition-shadow ${
                  selectedPapers.has(paper.id) ? 'ring-2 ring-primary-500' : ''
                }`}
              >
                <div className="flex items-start gap-4">
                  <input
                    type="checkbox"
                    checked={selectedPapers.has(paper.id)}
                    onChange={() => toggleSelection(paper.id)}
                    className="mt-1"
                  />
                  <div className="flex-1 min-w-0">
                    <Link
                      to="/papers/$paperId"
                      params={{ paperId: paper.id }}
                      className="block"
                    >
                      <h3 className="font-medium text-neutral-900 hover:text-primary-700 line-clamp-2">
                        {paper.title}
                      </h3>
                    </Link>
                    <p className="text-sm text-neutral-600 mt-1">
                      {paper.authors.join(', ')} · {paper.year} · {paper.venue}
                    </p>
                    <div className="flex items-center gap-2 mt-2">
                      {paper.tags.map((tag) => (
                        <span
                          key={tag.id}
                          className="px-2 py-0.5 text-xs rounded-full"
                          style={{
                            backgroundColor: `${tag.color}20`,
                            color: tag.color,
                          }}
                        >
                          {tag.name}
                        </span>
                      ))}
                      {paper.status === 'processing' && (
                        <span className="px-2 py-0.5 text-xs bg-yellow-100 text-yellow-700 rounded-full">
                          处理中
                        </span>
                      )}
                    </div>
                  </div>
                  <button className="p-2 hover:bg-neutral-100 rounded-md">
                    <MoreVertical className="w-4 h-4 text-neutral-500" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Pagination */}
          <div className="mt-6 flex items-center justify-between">
            <span className="text-sm text-neutral-600">
              显示 1-20 共 1,240 篇
            </span>
            <div className="flex gap-2">
              <button className="px-3 py-2 text-sm border border-neutral-200 rounded-md hover:bg-neutral-50 disabled:opacity-50" disabled>
                上一页
              </button>
              <button className="px-3 py-2 text-sm border border-neutral-200 rounded-md hover:bg-neutral-50">
                下一页
              </button>
            </div>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}
