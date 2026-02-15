import React from 'react'
import { useNavigate } from '@tanstack/react-router'
import { MainLayout } from '@/components/layout/MainLayout'
import { 
  FileText, 
  Search, 
  Network, 
  TrendingUp, 
  ShieldCheck,
  Clock,
  ChevronRight,
  Plus,
  Rss
} from 'lucide-react'
import { collectionsApi, papersApi } from '@/api/client'

export function Dashboard() {
  const navigate = useNavigate()
  const [recentProjects, setRecentProjects] = React.useState([
    { name: '机器学习材料发现', count: 128, updated: '2小时前' },
    { name: '非线性光学综述', count: 89, updated: '1天前' },
    { name: '图神经网络调研', count: 256, updated: '3天前' },
  ])
  const [recentPapers, setRecentPapers] = React.useState([
    { title: 'Graph Neural Networks for Materials Discovery', authors: 'Smith et al.', year: 2024 },
    { title: 'Nonlinear Optical Properties of 2D Materials', authors: 'Chen et al.', year: 2024 },
    { title: 'Deep Learning for Scientific Discovery', authors: 'Johnson et al.', year: 2023 },
  ])

  const stats = [
    { label: '本周获取', value: 24, icon: FileText, color: 'bg-primary-100 text-primary-700' },
    { label: '分析网络', value: 3, icon: Network, color: 'bg-secondary-100 text-secondary-700' },
    { label: '生成报告', value: 1, icon: TrendingUp, color: 'bg-accent-100 text-accent-700' },
  ]

  // Handle new project creation
  const handleNewProject = async () => {
    const name = prompt('请输入项目名称:')
    if (name) {
      try {
        const newCollection = await collectionsApi.create({ name, description: '' })
        setRecentProjects([{ name: newCollection.name, count: 0, updated: '刚刚' }, ...recentProjects])
        navigate({ to: '/collections' })
      } catch (error) {
        console.error('Failed to create project:', error)
        alert('创建项目失败，请重试')
      }
    }
  }

  // Handle view all collections
  const handleViewAll = () => {
    navigate({ to: '/collections' })
  }

  // Handle navigate to RSS
  const handleGoToRSS = () => {
    navigate({ to: '/rss' })
  }

  // Handle load more recommendations
  const handleMoreRecommendations = async () => {
    try {
      const recommendations = await papersApi.recommendations(undefined, 20)
      setRecentPapers(recommendations.map((r: { title: string; authors: { name: string }[]; year: number | null }) => ({
        title: r.title,
        authors: r.authors.map((a) => a.name).join(', '),
        year: r.year || 2024,
      })))
    } catch (error) {
      console.error('Failed to load recommendations:', error)
    }
  }

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Welcome */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-heading font-semibold text-neutral-900">
              欢迎回来
            </h1>
            <p className="text-neutral-600 mt-1">
              今天想研究什么领域？
            </p>
          </div>
          <button className="btn-primary gap-2" onClick={handleNewProject}>
            <Plus className="w-4 h-4" />
            新建项目
          </button>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-3 gap-4">
          {stats.map((stat) => (
            <div key={stat.label} className="card p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-neutral-600">{stat.label}</p>
                  <p className="text-2xl font-semibold text-neutral-900 mt-1">
                    {stat.value}
                  </p>
                </div>
                <div className={`p-3 rounded-lg ${stat.color}`}>
                  <stat.icon className="w-5 h-5" />
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-3 gap-6">
          {/* Recent Projects */}
          <div className="card">
            <div className="p-4 border-b border-neutral-200">
              <h2 className="font-semibold text-neutral-900">最近项目</h2>
            </div>
            <div className="p-4 space-y-3">
              {recentProjects.map((project) => (
                <div
                  key={project.name}
                  className="flex items-center justify-between p-3 rounded-lg hover:bg-neutral-50 cursor-pointer"
                >
                  <div>
                    <p className="font-medium text-neutral-900">{project.name}</p>
                    <p className="text-sm text-neutral-500">{project.count} 篇文献</p>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-neutral-500">
                    <Clock className="w-4 h-4" />
                    {project.updated}
                  </div>
                </div>
              ))}
            </div>
            <div className="p-4 border-t border-neutral-200">
              <button 
                className="text-sm text-primary-700 font-medium hover:text-primary-800 flex items-center gap-1"
                onClick={handleViewAll}
              >
                查看全部
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Recommended Papers */}
          <div className="card">
            <div className="p-4 border-b border-neutral-200">
              <h2 className="font-semibold text-neutral-900">推荐文献</h2>
            </div>
            <div className="p-4 space-y-3">
              {recentPapers.map((paper) => (
                <div
                  key={paper.title}
                  className="p-3 rounded-lg hover:bg-neutral-50 cursor-pointer"
                >
                  <p className="font-medium text-neutral-900 line-clamp-2">
                    {paper.title}
                  </p>
                  <p className="text-sm text-neutral-500 mt-1">
                    {paper.authors} · {paper.year}
                  </p>
                </div>
              ))}
            </div>
            <div className="p-4 border-t border-neutral-200">
              <button 
                className="text-sm text-primary-700 font-medium hover:text-primary-800 flex items-center gap-1"
                onClick={handleMoreRecommendations}
              >
                更多推荐
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Domain Trends */}
          <div className="card">
            <div className="p-4 border-b border-neutral-200">
              <h2 className="font-semibold text-neutral-900">领域趋势</h2>
            </div>
            <div className="p-4">
              <div className="space-y-3">
                {[
                  { topic: '图神经网络', trend: '+23%', hot: true },
                  { topic: '材料发现', trend: '+18%', hot: true },
                  { topic: 'Transformer', trend: '+15%', hot: false },
                  { topic: '非线性光学', trend: '+12%', hot: false },
                ].map((item) => (
                  <div key={item.topic} className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-neutral-900">{item.topic}</span>
                      {item.hot && (
                        <span className="px-1.5 py-0.5 bg-accent-100 text-accent-700 text-xs rounded">
                          HOT
                        </span>
                      )}
                    </div>
                    <span className="text-secondary-600 font-medium">{item.trend}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions Bar */}
        <div className="card p-4">
          <h3 className="text-sm font-medium text-neutral-600 mb-3">快捷操作</h3>
          <div className="flex gap-3">
            <button className="flex items-center gap-2 px-4 py-2 bg-primary-50 text-primary-700 rounded-lg hover:bg-primary-100">
              <FileText className="w-4 h-4" />
              上传PDF解析
            </button>
            <button className="flex items-center gap-2 px-4 py-2 bg-secondary-50 text-secondary-700 rounded-lg hover:bg-secondary-100">
              <Search className="w-4 h-4" />
              智能检索
            </button>
            <button 
              className="flex items-center gap-2 px-4 py-2 bg-secondary-50 text-secondary-700 rounded-lg hover:bg-secondary-100"
              onClick={handleGoToRSS}
            >
              <Rss className="w-4 h-4" />
              RSS订阅
            </button>
            <button className="flex items-center gap-2 px-4 py-2 bg-accent-50 text-accent-700 rounded-lg hover:bg-accent-100">
              <Network className="w-4 h-4" />
              引文分析
            </button>
            <button className="flex items-center gap-2 px-4 py-2 bg-neutral-100 text-neutral-700 rounded-lg hover:bg-neutral-200">
              <ShieldCheck className="w-4 h-4" />
              诚信检测
            </button>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}
