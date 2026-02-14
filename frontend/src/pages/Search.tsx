import React from 'react'
import { Link } from '@tanstack/react-router'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  Search as SearchIcon,
  SlidersHorizontal,
  X
} from 'lucide-react'
import { papersApi, collectionsApi } from '@/api/client'

export function Search() {
  const [query, setQuery] = React.useState('')
  const [activeFilters, setActiveFilters] = React.useState<string[]>([])
  const [searchMode, setSearchMode] = React.useState<'simple' | 'semantic'>('semantic')

  const removeFilter = (filter: string) => {
    setActiveFilters(activeFilters.filter(f => f !== filter))
  }

  const handleCitation = async (paperId: string, format: 'plain' | 'bibtex' | 'ris' | 'endnote' = 'plain') => {
    try {
      const citation = await papersApi.getCitation(paperId, format)
      // Show citation in alert or copy to clipboard
      await navigator.clipboard.writeText(citation)
      alert(`${format.toUpperCase()} 引用已复制到剪贴板`)
    } catch (error) {
      console.error('Failed to get citation:', error)
      alert('获取引用失败')
    }
  }

  // Handle add to collection
  const handleAddToCollection = async (paperId: string) => {
    try {
      // For simplicity, we'll create a default collection or use first available
      const collections = await collectionsApi.list()
      if (collections.length > 0) {
        await collectionsApi.addPaper(collections[0].id, paperId)
        alert('已添加到收藏夹')
      } else {
        // Create a new collection first
        const newCollection = await collectionsApi.create({ name: '我的收藏', description: '' })
        await collectionsApi.addPaper(newCollection.id, paperId)
        alert('已添加到新创建的收藏夹')
      }
    } catch (error) {
      console.error('Failed to add to collection:', error)
      alert('添加到收藏夹失败')
    }
  }

  return (
    <MainLayout>
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-2xl font-heading font-semibold text-neutral-900">
            智能文献检索
          </h1>
          <p className="text-neutral-600 mt-2">
            描述你的研究需求，AI将为你找到最相关的文献
          </p>
        </div>

        {/* Search Box */}
        <div className="card p-6 mb-6">
          <div className="flex gap-2 mb-4">
            <button
              onClick={() => setSearchMode('simple')}
              className={`px-4 py-2 text-sm rounded-md ${
                searchMode === 'simple'
                  ? 'bg-primary-100 text-primary-700'
                  : 'text-neutral-600 hover:bg-neutral-100'
              }`}
            >
              简单搜索
            </button>
            <button
              onClick={() => setSearchMode('semantic')}
              className={`px-4 py-2 text-sm rounded-md ${
                searchMode === 'semantic'
                  ? 'bg-primary-100 text-primary-700'
                  : 'text-neutral-600 hover:bg-neutral-100'
              }`}
            >
              语义搜索
            </button>
          </div>

          <div className="relative">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="描述你的研究需求...&#10;例如：寻找使用图神经网络预测非线性光学材料性能的研究"
              className="w-full h-32 p-4 pr-12 bg-neutral-50 border border-neutral-200 rounded-lg resize-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
            <button className="absolute right-4 bottom-4 p-2 bg-primary-700 text-white rounded-lg hover:bg-primary-800">
              <SearchIcon className="w-5 h-5" />
            </button>
          </div>

          {/* Understanding Tags */}
          {query && (
            <div className="mt-4">
              <p className="text-sm text-neutral-500 mb-2">理解标签：</p>
              <div className="flex flex-wrap gap-2">
                {['图神经网络', '非线性光学', '材料预测'].map((tag) => (
                  <span
                    key={tag}
                    className="px-3 py-1 bg-secondary-100 text-secondary-700 text-sm rounded-full flex items-center gap-1"
                  >
                    {tag}
                    <button onClick={() => {}}>
                      <X className="w-3 h-3" />
                    </button>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Filters */}
        <div className="card p-4 mb-6">
          <div className="flex items-center gap-2 mb-4">
            <SlidersHorizontal className="w-4 h-4 text-neutral-500" />
            <span className="font-medium text-neutral-900">筛选条件</span>
          </div>

          <div className="grid grid-cols-4 gap-4">
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">
                时间范围
              </label>
              <select className="input">
                <option>全部时间</option>
                <option>近5年</option>
                <option>近3年</option>
                <option>近1年</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">
                期刊等级
              </label>
              <select className="input">
                <option>全部期刊</option>
                <option>Q1期刊</option>
                <option>顶会</option>
                <option>高影响因子</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">
                开放获取
              </label>
              <select className="input">
                <option>全部</option>
                <option>开放获取</option>
                <option>订阅期刊</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">
                文献类型
              </label>
              <select className="input">
                <option>全部类型</option>
                <option>研究论文</option>
                <option>综述</option>
                <option>预印本</option>
              </select>
            </div>
          </div>
        </div>

        {/* Active Filters */}
        {activeFilters.length > 0 && (
          <div className="flex items-center gap-2 mb-6">
            <span className="text-sm text-neutral-600">已选筛选：</span>
            {activeFilters.map((filter) => (
              <span
                key={filter}
                className="px-2 py-1 bg-primary-100 text-primary-700 text-sm rounded-md flex items-center gap-1"
              >
                {filter}
                <button onClick={() => removeFilter(filter)}>
                  <X className="w-3 h-3" />
                </button>
              </span>
            ))}
            <button
              onClick={() => setActiveFilters([])}
              className="text-sm text-neutral-500 hover:text-neutral-700"
            >
              清除全部
            </button>
          </div>
        )}

        {/* Results */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-sm text-neutral-600">
              找到 <strong>128</strong> 篇相关文献（耗时 1.2s）
            </span>
            <div className="flex items-center gap-2">
              <span className="text-sm text-neutral-600">排序：</span>
              <select className="text-sm border-none bg-transparent font-medium text-neutral-900">
                <option>相关度</option>
                <option>发表时间</option>
                <option>被引次数</option>
                <option>期刊影响</option>
              </select>
            </div>
          </div>

          {/* Result Cards */}
          {[
            {
              id: '1',
              title: 'Graph Neural Networks for Predicting Nonlinear Optical Properties',
              authors: 'Y. Zhang, L. Chen, et al.',
              venue: 'Nature Materials',
              year: 2024,
              score: 0.94,
              reason: '该研究采用SchNet架构预测材料光学性质，与你描述的图神经网络应用高度相关',
            },
            {
              id: '2',
              title: 'Crystal Graph Convolutional Neural Networks for Materials Property Prediction',
              authors: 'T. Xie, J. Grossman',
              venue: 'Physical Review Letters',
              year: 2023,
              score: 0.89,
              reason: '使用CGCNN结合DFT计算，特征工程策略详细，方法论可借鉴',
            },
            {
              id: '3',
              title: 'Deep Learning Models for Optical Material Discovery',
              authors: 'S. Kumar, R. Singh, et al.',
              venue: 'Advanced Materials',
              year: 2024,
              score: 0.85,
              reason: '系统综述了深度学习在光学材料发现中的应用，包含多个GNN模型对比',
            },
          ].map((result, index) => (
            <div key={index} className="card p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="px-2 py-0.5 bg-secondary-100 text-secondary-700 text-xs font-medium rounded">
                      相关度 {result.score.toFixed(2)}
                    </span>
                    <span className="text-sm text-neutral-500">
                      {result.venue} · {result.year}
                    </span>
                  </div>
                  <h3 className="font-medium text-neutral-900 hover:text-primary-700 cursor-pointer">
                    {result.title}
                  </h3>
                  <p className="text-sm text-neutral-600 mt-1">{result.authors}</p>
                  <p className="text-sm text-secondary-700 mt-2 bg-secondary-50 p-2 rounded">
                    <strong>匹配理由：</strong>{result.reason}
                  </p>
                  <div className="flex gap-2 mt-3">
                    <Link 
                      to="/papers/$paperId" 
                      params={{ paperId: result.id }}
                      className="text-sm text-primary-700 hover:text-primary-800 font-medium"
                    >
                      查看详情
                    </Link>
                    <button 
                      className="text-sm text-neutral-600 hover:text-neutral-800"
                      onClick={() => handleAddToCollection(result.id)}
                    >
                      加入文献库
                    </button>
                    <button 
                      className="text-sm text-neutral-600 hover:text-neutral-800"
                      onClick={() => handleCitation(result.id)}
                    >
                      引用
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </MainLayout>
  )
}
