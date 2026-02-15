import React from 'react'
import { Link } from '@tanstack/react-router'
import { 
  Library, 
  Search, 
  Network, 
  FolderOpen, 
  Upload,
  Sparkles,
  TrendingUp,
  FileText,
  Settings,
  HelpCircle,
  Menu,
  X,
  Rss
} from 'lucide-react'

interface MainLayoutProps {
  children: React.ReactNode
}

const navItems = [
  { path: '/', label: '首页', icon: Sparkles },
  { path: '/library', label: '文献库', icon: Library },
  { path: '/search', label: '智能检索', icon: Search },
  { path: '/rss', label: 'RSS订阅', icon: Rss },
  { path: '/collections', label: '收藏夹', icon: FolderOpen },
]

const quickActions = [
  { label: '上传PDF', icon: Upload, color: 'text-secondary-600' },
  { label: '引文分析', icon: Network, color: 'text-primary-600' },
  { label: '趋势洞察', icon: TrendingUp, color: 'text-accent-600' },
]

export function MainLayout({ children }: MainLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = React.useState(true)

  return (
    <div className="min-h-screen bg-neutral-50">
      {/* Top Bar */}
      <header className="fixed top-0 left-0 right-0 h-14 bg-white border-b border-neutral-200 z-50">
        <div className="flex items-center justify-between h-full px-4">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 hover:bg-neutral-100 rounded-md lg:hidden"
            >
              {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
            <Link to="/" className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary-700 rounded-lg flex items-center justify-center">
                <FileText className="w-5 h-5 text-white" />
              </div>
              <span className="font-heading font-semibold text-lg text-neutral-900">
                PAS
              </span>
            </Link>
          </div>

          {/* Global Search */}
          <div className="flex-1 max-w-xl mx-8">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-400" />
              <input
                type="text"
                placeholder="搜索文献、作者、DOI... (Cmd+K)"
                className="w-full pl-10 pr-4 py-2 bg-neutral-100 border-transparent rounded-lg text-sm focus:bg-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button className="p-2 hover:bg-neutral-100 rounded-md">
              <HelpCircle className="w-5 h-5 text-neutral-600" />
            </button>
            <button className="p-2 hover:bg-neutral-100 rounded-md">
              <Settings className="w-5 h-5 text-neutral-600" />
            </button>
            <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
              <span className="text-sm font-medium text-primary-700">U</span>
            </div>
          </div>
        </div>
      </header>

      <div className="pt-14 flex">
        {/* Sidebar */}
        <aside
          className={`fixed left-0 top-14 bottom-0 w-60 bg-white border-r border-neutral-200 transition-transform duration-200 z-40 ${
            sidebarOpen ? 'translate-x-0' : '-translate-x-full'
          } lg:translate-x-0`}
        >
          <nav className="p-4 space-y-1">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className="flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium text-neutral-700 hover:bg-neutral-100 [&.active]:bg-primary-50 [&.active]:text-primary-700"
                activeProps={{ className: 'active' }}
              >
                <item.icon className="w-5 h-5" />
                {item.label}
              </Link>
            ))}
          </nav>

          <div className="px-4 py-2">
            <div className="text-xs font-medium text-neutral-500 uppercase tracking-wider mb-2">
              快捷操作
            </div>
            <div className="space-y-1">
              {quickActions.map((action) => (
                <button
                  key={action.label}
                  className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm text-neutral-700 hover:bg-neutral-100"
                >
                  <action.icon className={`w-5 h-5 ${action.color}`} />
                  {action.label}
                </button>
              ))}
            </div>
          </div>

          <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-neutral-200">
            <div className="flex items-center gap-2 text-sm text-neutral-600">
              <div className="w-2 h-2 bg-secondary-500 rounded-full"></div>
              <span>服务正常</span>
            </div>
            <div className="mt-2 text-xs text-neutral-500">
              已存储 1,240 篇文献
            </div>
          </div>
        </aside>

        {/* Main Content */}
        <main
          className={`flex-1 transition-all duration-200 ${
            sidebarOpen ? 'lg:ml-60' : ''
          }`}
        >
          <div className="p-6 max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
    </div>
  )
}
