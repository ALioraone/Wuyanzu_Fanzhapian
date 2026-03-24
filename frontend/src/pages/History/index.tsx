import { useState, useEffect } from 'react'
import { History, Trash2, Eye, Calendar, Clock, Image as ImageIcon } from 'lucide-react'
import { useGenerationStore } from '@/stores/generationStore'
import { api } from '@/services/api'

const HistoryPage = () => {
  const { history, loadHistory } = useGenerationStore()
  const [selectedResult, setSelectedResult] = useState<any>(null)
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')
  const [filter, setFilter] = useState<'all' | 'with-images'>('all')
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const fetchHistory = async () => {
      setIsLoading(true)
      await loadHistory()
      setIsLoading(false)
    }
    fetchHistory()
  }, [loadHistory])

  const filteredHistory = history.filter((item) => {
    if (filter === 'with-images') {
      return item.image_url
    }
    return true
  })

  const handleViewDetails = (result: any) => {
    setSelectedResult(result)
  }

  const handleDelete = async (id: string) => {
    if (window.confirm('确定要删除这条记录吗？')) {
      try {
        await api.deleteGenerationResult(id)
        // The store will update on next load
        loadHistory()
      } catch (error) {
        console.error('Failed to delete:', error)
      }
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  const formatTime = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleTimeString('zh-CN', {
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-center">
            <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary-600 border-t-transparent mx-auto mb-4" />
            <p className="text-secondary-600">加载历史记录中...</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-2">
          <div className="p-2 bg-primary-100 rounded-lg">
            <History className="h-6 w-6 text-primary-600" />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-secondary-900">生成历史</h1>
            <p className="text-secondary-600">查看和管理您之前生成的内容</p>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6">
          <div className="card">
            <div className="text-2xl font-bold text-secondary-900">{history.length}</div>
            <div className="text-sm text-secondary-500">总生成次数</div>
          </div>
          <div className="card">
            <div className="text-2xl font-bold text-secondary-900">
              {history.filter((item) => item.image_url).length}
            </div>
            <div className="text-sm text-secondary-500">带图像的生成</div>
          </div>
          <div className="card">
            <div className="text-2xl font-bold text-secondary-900">
              {history.length > 0 ? formatDate(history[0].created_at || new Date().toISOString()) : '--'}
            </div>
            <div className="text-sm text-secondary-500">最近生成</div>
          </div>
          <div className="card">
            <div className="text-2xl font-bold text-secondary-900">
              {new Set(history.map((item) => item.original_text)).size}
            </div>
            <div className="text-sm text-secondary-500">独特词汇</div>
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
        <div className="flex space-x-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg transition-colors ${
              filter === 'all'
                ? 'bg-primary-600 text-white'
                : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
            }`}
          >
            全部 ({history.length})
          </button>
          <button
            onClick={() => setFilter('with-images')}
            className={`px-4 py-2 rounded-lg transition-colors flex items-center space-x-2 ${
              filter === 'with-images'
                ? 'bg-primary-600 text-white'
                : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
            }`}
          >
            <ImageIcon className="h-4 w-4" />
            <span>带图像 ({history.filter((item) => item.image_url).length})</span>
          </button>
        </div>

        <div className="flex space-x-2">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'grid'
                ? 'bg-primary-600 text-white'
                : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
            }`}
            title="网格视图"
          >
            <div className="grid grid-cols-2 gap-1 h-4 w-4">
              {[...Array(4)].map((_, i) => (
                <div key={i} className="bg-current rounded-sm" />
              ))}
            </div>
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'list'
                ? 'bg-primary-600 text-white'
                : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
            }`}
            title="列表视图"
          >
            <div className="space-y-1 h-4 w-4">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-1 w-full bg-current rounded" />
              ))}
            </div>
          </button>
        </div>
      </div>

      {/* History Content */}
      {filteredHistory.length === 0 ? (
        <div className="card text-center py-12">
          <History className="h-12 w-12 text-secondary-300 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-secondary-800 mb-2">暂无历史记录</h3>
          <p className="text-secondary-600 mb-6">开始生成一些内容来填充这里</p>
          <a
            href="/"
            className="inline-flex items-center space-x-2 btn-primary"
          >
            <span>开始生成</span>
          </a>
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredHistory.map((item) => (
            <div
              key={item.request_id || item.id}
              className="card hover:shadow-xl transition-shadow"
            >
              <div className="flex justify-between items-start mb-4">
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-secondary-900 truncate">
                    {item.original_text}
                  </h3>
                  <div className="flex items-center space-x-2 mt-1">
                    <Calendar className="h-3 w-3 text-secondary-400" />
                    <span className="text-xs text-secondary-500">
                      {item.created_at ? formatDate(item.created_at) : '未知日期'}
                    </span>
                    <Clock className="h-3 w-3 text-secondary-400" />
                    <span className="text-xs text-secondary-500">
                      {item.created_at ? formatTime(item.created_at) : '未知时间'}
                    </span>
                  </div>
                </div>
                <div className="flex space-x-1">
                  <button
                    onClick={() => handleViewDetails(item)}
                    className="p-1 text-secondary-500 hover:text-primary-600"
                    title="查看详情"
                  >
                    <Eye className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(item.request_id || item.id)}
                    className="p-1 text-secondary-500 hover:text-red-600"
                    title="删除"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div className="mb-4">
                <div className="text-sm text-secondary-500 mb-1">文案预览</div>
                <p className="text-sm text-secondary-800 line-clamp-3">
                  {item.copywriting || '暂无文案'}
                </p>
              </div>

              {item.image_url && (
                <div className="mb-4">
                  <div className="text-sm text-secondary-500 mb-2">图像预览</div>
                  <div className="aspect-square rounded-lg overflow-hidden bg-secondary-100">
                    <img
                      src={item.image_url}
                      alt={item.original_text}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.currentTarget.src = `https://placehold.co/400x400/2c3e50/ecf0f1?text=Image+Not+Available&font=lora`
                      }}
                    />
                  </div>
                </div>
              )}

              <div className="pt-4 border-t border-secondary-200">
                <div className="flex justify-between items-center">
                  <span className="text-xs px-2 py-1 bg-secondary-100 text-secondary-700 rounded">
                    {item.status || 'completed'}
                  </span>
                  <button
                    onClick={() => handleViewDetails(item)}
                    className="text-sm text-primary-600 hover:text-primary-800 font-medium"
                  >
                    查看详情 →
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-4">
          {filteredHistory.map((item) => (
            <div key={item.request_id || item.id} className="card">
              <div className="flex items-start gap-4">
                {item.image_url && (
                  <div className="w-24 h-24 rounded-lg overflow-hidden bg-secondary-100 flex-shrink-0">
                    <img
                      src={item.image_url}
                      alt={item.original_text}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.currentTarget.src = `https://placehold.co/200x200/2c3e50/ecf0f1?text=Image+Not+Available&font=lora`
                      }}
                    />
                  </div>
                )}
                <div className="flex-1 min-w-0">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold text-secondary-900">
                        {item.original_text}
                      </h3>
                      <div className="flex items-center space-x-3 mt-1">
                        <span className="text-sm text-secondary-500">
                          <Calendar className="h-3 w-3 inline mr-1" />
                          {item.created_at ? formatDate(item.created_at) : '未知日期'}
                        </span>
                        <span className="text-sm text-secondary-500">
                          <Clock className="h-3 w-3 inline mr-1" />
                          {item.created_at ? formatTime(item.created_at) : '未知时间'}
                        </span>
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      <button
                        onClick={() => handleViewDetails(item)}
                        className="p-1 text-secondary-500 hover:text-primary-600"
                        title="查看详情"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(item.request_id || item.id)}
                        className="p-1 text-secondary-500 hover:text-red-600"
                        title="删除"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                  <p className="mt-3 text-secondary-700 line-clamp-2">
                    {item.copywriting || '暂无文案'}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Details Modal */}
      {selectedResult && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl max-w-4xl max-h-[90vh] overflow-auto">
            <div className="p-6">
              <div className="flex justify-between items-start mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-secondary-900">生成详情</h2>
                  <p className="text-secondary-600">{selectedResult.original_text}</p>
                </div>
                <button
                  onClick={() => setSelectedResult(null)}
                  className="p-2 text-secondary-500 hover:text-secondary-700"
                >
                  ✕
                </button>
              </div>

              <div className="space-y-6">
                <div>
                  <h3 className="text-lg font-semibold text-secondary-900 mb-2">生成的文案</h3>
                  <div className="p-4 bg-secondary-50 rounded-lg">
                    {selectedResult.copywriting.split('\n').map((paragraph: string, index: number) => (
                      <p key={index} className="mb-3 text-secondary-800">
                        {paragraph}
                      </p>
                    ))}
                  </div>
                </div>

                {selectedResult.image_url && (
                  <div>
                    <h3 className="text-lg font-semibold text-secondary-900 mb-2">生成的图像</h3>
                    <div className="flex justify-center">
                      <img
                        src={selectedResult.image_url}
                        alt={selectedResult.original_text}
                        className="max-w-full max-h-[400px] rounded-lg"
                      />
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <h4 className="text-sm font-medium text-secondary-500 mb-1">请求ID</h4>
                    <p className="font-mono text-sm">{selectedResult.request_id}</p>
                  </div>
                  <div>
                    <h4 className="text-sm font-medium text-secondary-500 mb-1">状态</h4>
                    <p className="capitalize">{selectedResult.status}</p>
                  </div>
                </div>
              </div>

              <div className="mt-8 flex justify-end space-x-3">
                <button
                  onClick={() => setSelectedResult(null)}
                  className="px-4 py-2 text-secondary-700 hover:text-secondary-900"
                >
                  关闭
                </button>
                <a
                  href="/"
                  className="btn-primary"
                  onClick={() => setSelectedResult(null)}
                >
                  创建类似内容
                </a>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default HistoryPage