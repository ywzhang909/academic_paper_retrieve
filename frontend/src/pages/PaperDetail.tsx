import { useParams } from '@tanstack/react-router'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  ArrowLeft,
  Download,
  ExternalLink,
  Share2,
  Bookmark,
  FileText,
  Users,
  Calendar,
  Building2
} from 'lucide-react'
import { papersApi, collectionsApi } from '@/api/client'

export function PaperDetail() {
  const { paperId } = useParams({ from: '/papers/$paperId' }) as { paperId: string }

  // Mock data - would be fetched from API
  const paper = {
    id: paperId,
    title: 'Graph Neural Networks for Materials Discovery: A Comprehensive Review',
    abstract: `Materials discovery is a critical bottleneck in the development of new technologies. 
    Recent advances in graph neural networks (GNNs) have shown remarkable promise in predicting 
    material properties and accelerating the discovery process. This review provides a comprehensive 
    overview of GNN-based approaches for materials science, covering fundamental architectures, 
    training strategies, and key applications in catalysis, electronics, and energy materials.`,
    authors: [
      { name: 'John Smith', affiliation: 'MIT' },
      { name: 'Alice Chen', affiliation: 'Stanford University' },
      { name: 'Michael Johnson', affiliation: 'UC Berkeley' },
    ],
    year: 2024,
    venue: 'Nature Materials',
    volume: '23',
    pages: '456-478',
    doi: '10.1038/s41563-024-01891-2',
    citations: 128,
    references: 89,
    tags: ['GNN', 'Materials', 'Review', 'ML'],
    pdfUrl: '#',
    sourceUrl: 'https://www.nature.com/articles/s41563-024-01891-2',
  }

  // Handle PDF download
  const handleDownload = async () => {
    try {
      await papersApi.download(paperId)
    } catch (error) {
      console.error('Failed to download PDF:', error)
      alert('下载失败，请重试')
    }
  }

  // Handle export citation in various formats
  const handleExportCitation = async (format: 'bibtex' | 'ris' | 'endnote') => {
    try {
      const citation = await papersApi.getCitation(paperId, format)
      await navigator.clipboard.writeText(citation)
      alert(`${format.toUpperCase()} 引用已复制到剪贴板`)
    } catch (error) {
      console.error('Failed to export citation:', error)
      alert('导出引用失败')
    }
  }

  // Handle collection/ bookmark
  const handleBookmark = async () => {
    try {
      const collections = await collectionsApi.list()
      if (collections.length > 0) {
        await collectionsApi.addPaper(collections[0].id, paperId)
        alert('已添加到收藏夹')
      } else {
        const newCollection = await collectionsApi.create({ name: '我的收藏', description: '' })
        await collectionsApi.addPaper(newCollection.id, paperId)
        alert('已添加到新创建的收藏夹')
      }
    } catch (error) {
      console.error('Failed to add to collection:', error)
      alert('添加到收藏夹失败')
    }
  }

  // Handle share
  const handleShare = () => {
    const url = window.location.href
    navigator.clipboard.writeText(url)
    alert('链接已复制到剪贴板')
  }

  return (
    <MainLayout>
      <div className="max-w-5xl mx-auto">
        {/* Back Button */}
        <button className="flex items-center gap-2 text-neutral-600 hover:text-neutral-900 mb-4">
          <ArrowLeft className="w-4 h-4" />
          返回文献库
        </button>

        {/* Paper Header */}
        <div className="card p-6 mb-6">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              <h1 className="text-2xl font-heading font-semibold text-neutral-900 leading-tight">
                {paper.title}
              </h1>

              <div className="flex flex-wrap items-center gap-2 mt-4">
                {paper.tags.map((tag) => (
                  <span
                    key={tag}
                    className="px-2 py-1 bg-primary-100 text-primary-700 text-sm rounded-md"
                  >
                    {tag}
                  </span>
                ))}
              </div>

              <div className="flex items-center gap-6 mt-4 text-sm text-neutral-600">
                <span className="flex items-center gap-1">
                  <Calendar className="w-4 h-4" />
                  {paper.year}
                </span>
                <span className="flex items-center gap-1">
                  <Building2 className="w-4 h-4" />
                  {paper.venue}
                </span>
                <span className="flex items-center gap-1">
                  <FileText className="w-4 h-4" />
                  {paper.citations} 被引
                </span>
              </div>
            </div>

            <div className="flex gap-2">
              <button className="btn-secondary gap-2" onClick={handleBookmark}>
                <Bookmark className="w-4 h-4" />
                收藏
              </button>
              <button className="btn-secondary gap-2" onClick={handleShare}>
                <Share2 className="w-4 h-4" />
                分享
              </button>
              <button className="btn-primary gap-2" onClick={handleDownload}>
                <Download className="w-4 h-4" />
                PDF
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="col-span-2 space-y-6">
            {/* Abstract */}
            <div className="card p-6">
              <h2 className="font-semibold text-neutral-900 mb-3">摘要</h2>
              <p className="text-neutral-700 leading-relaxed">{paper.abstract}</p>
            </div>

            {/* Authors */}
            <div className="card p-6">
              <h2 className="font-semibold text-neutral-900 mb-3">作者</h2>
              <div className="space-y-3">
                {paper.authors.map((author, index) => (
                  <div key={index} className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-neutral-200 rounded-full flex items-center justify-center">
                      <Users className="w-5 h-5 text-neutral-500" />
                    </div>
                    <div>
                      <p className="font-medium text-neutral-900">{author.name}</p>
                      <p className="text-sm text-neutral-500">{author.affiliation}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Citation Network Preview */}
            <div className="card p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="font-semibold text-neutral-900">引文网络</h2>
                <button className="text-sm text-primary-700 hover:text-primary-800">
                  查看完整网络
                </button>
              </div>
              <div className="h-48 bg-neutral-50 rounded-lg flex items-center justify-center">
                <p className="text-neutral-500">引文网络可视化</p>
              </div>
            </div>

            {/* Notes */}
            <div className="card p-6">
              <h2 className="font-semibold text-neutral-900 mb-3">笔记</h2>
              <textarea
                placeholder="添加你的阅读笔记..."
                className="w-full h-32 p-3 bg-neutral-50 border border-neutral-200 rounded-lg resize-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-4">
            {/* Metadata */}
            <div className="card p-4">
              <h3 className="font-medium text-neutral-900 mb-3">文献信息</h3>
              <dl className="space-y-2 text-sm">
                <div>
                  <dt className="text-neutral-500">DOI</dt>
                  <dd className="text-primary-700 hover:underline cursor-pointer">
                    {paper.doi}
                  </dd>
                </div>
                <div>
                  <dt className="text-neutral-500">卷期</dt>
                  <dd className="text-neutral-900">Vol. {paper.volume}, pp. {paper.pages}</dd>
                </div>
                <div>
                  <dt className="text-neutral-500">被引次数</dt>
                  <dd className="text-neutral-900">{paper.citations}</dd>
                </div>
                <div>
                  <dt className="text-neutral-500">参考文献</dt>
                  <dd className="text-neutral-900">{paper.references}</dd>
                </div>
              </dl>
            </div>

            {/* External Links */}
            <div className="card p-4">
              <h3 className="font-medium text-neutral-900 mb-3">外部链接</h3>
              <div className="space-y-2">
                <a
                  href={paper.sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-sm text-primary-700 hover:text-primary-800"
                >
                  <ExternalLink className="w-4 h-4" />
                  期刊页面
                </a>
                <a
                  href={`https://doi.org/${paper.doi}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-sm text-primary-700 hover:text-primary-800"
                >
                  <ExternalLink className="w-4 h-4" />
                  DOI链接
                </a>
              </div>
            </div>

            {/* Citation Export */}
            <div className="card p-4">
              <h3 className="font-medium text-neutral-900 mb-3">引用</h3>
              <div className="flex gap-2">
                <button 
                  className="flex-1 btn-secondary text-xs"
                  onClick={() => handleExportCitation('bibtex')}
                >
                  BibTeX
                </button>
                <button 
                  className="flex-1 btn-secondary text-xs"
                  onClick={() => handleExportCitation('ris')}
                >
                  RIS
                </button>
                <button 
                  className="flex-1 btn-secondary text-xs"
                  onClick={() => handleExportCitation('endnote')}
                >
                  EndNote
                </button>
              </div>
            </div>

            {/* Related Papers */}
            <div className="card p-4">
              <h3 className="font-medium text-neutral-900 mb-3">相关文献</h3>
              <div className="space-y-3">
                {[
                  'Deep Learning for Materials Science',
                  'Graph Networks in Chemistry',
                  'ML for Property Prediction',
                ].map((title, index) => (
                  <div key={index} className="text-sm">
                    <p className="text-neutral-900 hover:text-primary-700 cursor-pointer line-clamp-2">
                      {title}
                    </p>
                    <p className="text-neutral-500 text-xs mt-1">2023</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}
