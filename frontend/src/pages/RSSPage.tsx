import React from 'react'
import { useNavigate } from '@tanstack/react-router'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  Rss, 
  Plus, 
  RefreshCw, 
  ExternalLink, 
  BookOpen,
  Trash2,
  ChevronRight,
  Check,
  Save,
  Loader2,
  Bell
} from 'lucide-react'
import { rssApi, RSSFeed, RSSEntry, RSSPreset } from '@/api/client'

export function RSSPage() {
  const navigate = useNavigate()
  const [feeds, setFeeds] = React.useState<RSSFeed[]>([])
  const [entries, setEntries] = React.useState<RSSEntry[]>([])
  const [presets, setPresets] = React.useState<RSSPreset[]>([])
  const [selectedFeed, setSelectedFeed] = React.useState<RSSFeed | null>(null)
  const [loading, setLoading] = React.useState(false)
  const [fetching, setFetching] = React.useState<string | null>(null)
  const [activeTab, setActiveTab] = React.useState<'feeds' | 'presets'>('feeds')
  const [totalEntries, setTotalEntries] = React.useState(0)

  // Load initial data
  React.useEffect(() => {
    loadFeeds()
    loadPresets()
    loadEntries()
  }, [])

  const loadFeeds = async () => {
    try {
      const data = await rssApi.listFeeds()
      setFeeds(data)
    } catch (error) {
      console.error('Failed to load feeds:', error)
    }
  }

  const loadPresets = async () => {
    try {
      const data = await rssApi.presets()
      setPresets(data)
    } catch (error) {
      console.error('Failed to load presets:', error)
    }
  }

  const loadEntries = async (feedId?: string) => {
    setLoading(true)
    try {
      const data = await rssApi.listEntries({
        feed_id: feedId,
        page_size: 50,
      })
      setEntries(data.items)
      setTotalEntries(data.total)
    } catch (error) {
      console.error('Failed to load entries:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleAddPreset = async (preset: { name: string; url: string; venue: string; feed_type: string; description: string }) => {
    try {
      await rssApi.createFeed({
        name: preset.name,
        url: preset.url,
        venue: preset.venue,
        feed_type: preset.feed_type,
        description: preset.description,
      })
      loadFeeds()
      setActiveTab('feeds')
    } catch (error) {
      console.error('Failed to add preset:', error)
      alert('添加订阅源失败')
    }
  }

  const handleAddCustomFeed = async () => {
    const name = prompt('请输入订阅源名称:')
    if (!name) return
    const url = prompt('请输入RSS/Atom订阅地址:')
    if (!url) return
    
    try {
      await rssApi.createFeed({
        name,
        url,
        feed_type: 'journal',
      })
      loadFeeds()
      setActiveTab('feeds')
    } catch (error) {
      console.error('Failed to add custom feed:', error)
      alert('添加订阅源失败')
    }
  }

  const handleFetchFeed = async (feedId: string) => {
    setFetching(feedId)
    try {
      await rssApi.fetchFeed(feedId)
      loadFeeds()
      if (selectedFeed?.id === feedId) {
        loadEntries(feedId)
      }
    } catch (error) {
      console.error('Failed to fetch feed:', error)
      alert('获取订阅内容失败')
    } finally {
      setFetching(null)
    }
  }

  const handleFetchAll = async () => {
    setFetching('all')
    try {
      await rssApi.fetchAllFeeds()
      loadFeeds()
      loadEntries(selectedFeed?.id)
    } catch (error) {
      console.error('Failed to fetch all feeds:', error)
      alert('批量获取失败')
    } finally {
      setFetching(null)
    }
  }

  const handleDeleteFeed = async (feedId: string) => {
    if (!confirm('确定要删除这个订阅源吗？')) return
    
    try {
      await rssApi.deleteFeed(feedId)
      loadFeeds()
      if (selectedFeed?.id === feedId) {
        setSelectedFeed(null)
        loadEntries()
      }
    } catch (error) {
      console.error('Failed to delete feed:', error)
      alert('删除订阅源失败')
    }
  }

  const handleSelectFeed = (feed: RSSFeed | null) => {
    setSelectedFeed(feed)
    loadEntries(feed?.id)
  }

  const handleMarkAsRead = async (entryId: string) => {
    try {
      await rssApi.markAsRead(entryId)
      setEntries(entries.map(e => 
        e.id === entryId ? { ...e, is_read: true } : e
      ))
    } catch (error) {
      console.error('Failed to mark as read:', error)
    }
  }

  const handleSaveToLibrary = async (entryId: string) => {
    try {
      const result = await rssApi.saveToLibrary(entryId)
      setEntries(entries.map(e => 
        e.id === entryId ? { ...e, is_saved: true, paper_id: result.paper_id } : e
      ))
      alert('已保存到文献库')
    } catch (error) {
      console.error('Failed to save to library:', error)
      alert('保存失败')
    }
  }

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return '未知'
    const date = new Date(dateStr)
    return date.toLocaleDateString('zh-CN', { 
      month: 'short', 
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-heading font-semibold text-neutral-900 flex items-center gap-2">
              <Rss className="w-6 h-6 text-primary-700" />
              RSS 订阅
            </h1>
            <p className="text-neutral-600 mt-1">
              订阅期刊最新论文，追踪研究前沿
            </p>
          </div>
          <div className="flex gap-2">
            <button 
              className="btn-secondary gap-2"
              onClick={handleFetchAll}
              disabled={fetching !== null}
            >
              {fetching === 'all' ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <RefreshCw className="w-4 h-4" />
              )}
              刷新全部
            </button>
            <button 
              className="btn-primary gap-2"
              onClick={handleAddCustomFeed}
            >
              <Plus className="w-4 h-4" />
              添加订阅
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-4 border-b border-neutral-200">
          <button
            className={`pb-3 px-1 text-sm font-medium border-b-2 transition-colors ${
              activeTab === 'feeds'
                ? 'border-primary-600 text-primary-700'
                : 'border-transparent text-neutral-600 hover:text-neutral-900'
            }`}
            onClick={() => setActiveTab('feeds')}
          >
            我的订阅 ({feeds.length})
          </button>
          <button
            className={`pb-3 px-1 text-sm font-medium border-b-2 transition-colors ${
              activeTab === 'presets'
                ? 'border-primary-600 text-primary-700'
                : 'border-transparent text-neutral-600 hover:text-neutral-900'
            }`}
            onClick={() => setActiveTab('presets')}
          >
            推荐订阅
          </button>
        </div>

        <div className="grid grid-cols-4 gap-6">
          {/* Feed List */}
          <div className="col-span-1 space-y-3">
            {activeTab === 'feeds' ? (
              <>
                {/* All Entries */}
                <button
                  onClick={() => handleSelectFeed(null)}
                  className={`w-full text-left p-3 rounded-lg border transition-colors ${
                    !selectedFeed
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-neutral-200 hover:border-neutral-300'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-medium">全部文章</span>
                    <span className="text-sm text-neutral-500">{totalEntries}</span>
                  </div>
                </button>

                {/* Feed List */}
                {feeds.map((feed) => (
                  <div
                    key={feed.id}
                    className={`p-3 rounded-lg border transition-colors ${
                      selectedFeed?.id === feed.id
                        ? 'border-primary-500 bg-primary-50'
                        : 'border-neutral-200 hover:border-neutral-300'
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <button
                        onClick={() => handleSelectFeed(feed)}
                        className="flex-1 text-left"
                      >
                        <div className="font-medium text-neutral-900 line-clamp-1">{feed.name}</div>
                        <div className="text-sm text-neutral-500 mt-1">
                          {feed.entry_count} 篇 · {feed.unread_count} 未读
                        </div>
                      </button>
                      <div className="flex gap-1 ml-2">
                        <button
                          onClick={() => handleFetchFeed(feed.id)}
                          disabled={fetching === feed.id}
                          className="p-1 hover:bg-neutral-200 rounded"
                          title="刷新"
                        >
                          {fetching === feed.id ? (
                            <Loader2 className="w-4 h-4 animate-spin text-primary-600" />
                          ) : (
                            <RefreshCw className="w-4 h-4 text-neutral-500" />
                          )}
                        </button>
                        <button
                          onClick={() => handleDeleteFeed(feed.id)}
                          className="p-1 hover:bg-neutral-200 rounded"
                          title="删除"
                        >
                          <Trash2 className="w-4 h-4 text-neutral-500 hover:text-red-500" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </>
            ) : (
              /* Presets */
              presets.map((category) => (
                <div key={category.category} className="space-y-2">
                  <h3 className="text-sm font-medium text-neutral-700">{category.category}</h3>
                  {category.feeds.map((preset) => (
                    <button
                      key={preset.url}
                      onClick={() => handleAddPreset(preset)}
                      className="w-full text-left p-2 rounded border border-neutral-200 hover:border-primary-300 hover:bg-primary-50 transition-colors"
                    >
                      <div className="font-medium text-sm text-neutral-900 line-clamp-1">
                        {preset.name}
                      </div>
                      <div className="text-xs text-neutral-500 mt-1">
                        {preset.venue}
                      </div>
                    </button>
                  ))}
                </div>
              ))
            )}
          </div>

          {/* Entries */}
          <div className="col-span-3">
            {loading ? (
              <div className="flex items-center justify-center py-12">
                <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
              </div>
            ) : entries.length === 0 ? (
              <div className="text-center py-12 text-neutral-500">
                <Rss className="w-12 h-12 mx-auto mb-4 text-neutral-300" />
                <p>暂无文章</p>
                <p className="text-sm mt-1">选择或添加订阅源获取最新论文</p>
              </div>
            ) : (
              <div className="space-y-3">
                {entries.map((entry) => (
                  <div
                    key={entry.id}
                    className={`p-4 rounded-lg border ${
                      entry.is_read ? 'bg-neutral-50 border-neutral-200' : 'bg-white border-neutral-200'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      {/* Read status */}
                      <button
                        onClick={() => !entry.is_read && handleMarkAsRead(entry.id)}
                        className={`mt-1 w-5 h-5 rounded-full border-2 flex items-center justify-center transition-colors ${
                          entry.is_read
                            ? 'bg-primary-600 border-primary-600'
                            : 'border-neutral-300 hover:border-primary-500'
                        }`}
                      >
                        {entry.is_read && <Check className="w-3 h-3 text-white" />}
                      </button>

                      <div className="flex-1 min-w-0">
                        {/* Title */}
                        <h3 className={`font-medium text-neutral-900 line-clamp-2 ${
                          !entry.is_read ? 'font-semibold' : ''
                        }`}>
                          {entry.title}
                        </h3>

                        {/* Meta */}
                        <div className="flex flex-wrap items-center gap-2 mt-2 text-sm text-neutral-500">
                          {entry.author && (
                            <span className="text-neutral-600">{entry.author}</span>
                          )}
                          <span>·</span>
                          <span>{formatDate(entry.published)}</span>
                          {entry.doi && (
                            <>
                              <span>·</span>
                              <span className="text-primary-600">DOI: {entry.doi}</span>
                            </>
                          )}
                          {entry.arxiv_id && (
                            <>
                              <span>·</span>
                              <span className="text-primary-600">arXiv: {entry.arxiv_id}</span>
                            </>
                          )}
                        </div>

                        {/* Description */}
                        {entry.description && (
                          <p className="text-sm text-neutral-600 mt-2 line-clamp-2">
                            {entry.description.replace(/<[^>]*>/g, '')}
                          </p>
                        )}

                        {/* Actions */}
                        <div className="flex gap-2 mt-3">
                          {entry.link && (
                            <a
                              href={entry.link}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="flex items-center gap-1 text-sm text-primary-700 hover:text-primary-800"
                            >
                              <ExternalLink className="w-4 h-4" />
                              查看原文
                            </a>
                          )}
                          {!entry.is_saved && (
                            <button
                              onClick={() => handleSaveToLibrary(entry.id)}
                              className="flex items-center gap-1 text-sm text-secondary-700 hover:text-secondary-800"
                            >
                              <Save className="w-4 h-4" />
                              保存到文献库
                            </button>
                          )}
                          {entry.is_saved && (
                            <span className="flex items-center gap-1 text-sm text-secondary-600">
                              <BookOpen className="w-4 h-4" />
                              已保存
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </MainLayout>
  )
}
