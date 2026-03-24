import { Copy, Download, Share2, Heart, RefreshCw } from 'lucide-react'
import { GenerationResult } from '@/stores/generationStore'
import { useState } from 'react'

interface ResultDisplayProps {
  result: GenerationResult
}

const ResultDisplay = ({ result }: ResultDisplayProps) => {
  const [copied, setCopied] = useState(false)
  const [liked, setLiked] = useState(false)

  const handleCopyText = () => {
    navigator.clipboard.writeText(result.copywriting)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownloadImage = () => {
    if (!result.image_url) return

    // Create a temporary link to download the image
    const link = document.createElement('a')
    link.href = result.image_url
    link.download = `abstract-generator-${result.request_id}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const handleRegenerate = () => {
    // This would be handled by the parent component
    console.log('Regenerate requested')
  }

  return (
    <div className="space-y-8">
      {/* Original Text */}
      <div className="p-4 bg-secondary-50 rounded-lg">
        <div className="text-sm font-medium text-secondary-500 mb-1">原始输入</div>
        <div className="text-lg font-semibold text-secondary-900">{result.original_text}</div>
      </div>

      {/* Copywriting Result */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-xl font-bold text-secondary-900">生成的文案</h3>
            <p className="text-secondary-500">AI创作的独特文案</p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={handleCopyText}
              className="flex items-center space-x-2 px-3 py-2 bg-secondary-100 hover:bg-secondary-200 text-secondary-700 rounded-lg transition-colors"
            >
              <Copy className="h-4 w-4" />
              <span>{copied ? '已复制!' : '复制'}</span>
            </button>
            <button
              onClick={() => setLiked(!liked)}
              className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                liked
                  ? 'bg-red-100 text-red-700 hover:bg-red-200'
                  : 'bg-secondary-100 hover:bg-secondary-200 text-secondary-700'
              }`}
            >
              <Heart className={`h-4 w-4 ${liked ? 'fill-current' : ''}`} />
              <span>{liked ? '已收藏' : '收藏'}</span>
            </button>
          </div>
        </div>
        <div className="prose prose-lg max-w-none p-6 bg-white border border-secondary-200 rounded-lg">
          {result.copywriting.split('\n').map((paragraph, index) => (
            <p key={index} className="mb-4 text-secondary-800 leading-relaxed">
              {paragraph}
            </p>
          ))}
        </div>
      </div>

      {/* Image Result */}
      {result.image_url && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-xl font-bold text-secondary-900">生成的配图</h3>
              <p className="text-secondary-500">基于文案创作的视觉表现</p>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={handleDownloadImage}
                className="flex items-center space-x-2 px-3 py-2 bg-primary-100 hover:bg-primary-200 text-primary-700 rounded-lg transition-colors"
              >
                <Download className="h-4 w-4" />
                <span>下载图片</span>
              </button>
              <button
                onClick={handleRegenerate}
                className="flex items-center space-x-2 px-3 py-2 bg-secondary-100 hover:bg-secondary-200 text-secondary-700 rounded-lg transition-colors"
              >
                <RefreshCw className="h-4 w-4" />
                <span>重新生成</span>
              </button>
            </div>
          </div>
          <div className="border border-secondary-200 rounded-xl overflow-hidden bg-secondary-50">
            <div className="p-4 border-b border-secondary-200 bg-white">
              <div className="text-sm font-medium text-secondary-500 mb-1">图像提示词</div>
              <div className="text-secondary-800 font-mono text-sm">{result.image_prompt}</div>
            </div>
            <div className="p-8 flex items-center justify-center">
              <img
                src={result.image_url}
                alt="Generated artwork"
                className="max-w-full max-h-[500px] rounded-lg shadow-lg"
                onError={(e) => {
                  // Fallback if image fails to load
                  e.currentTarget.src = `https://placehold.co/1024x1024/2c3e50/ecf0f1?text=Image+Not+Available&font=lora`
                }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Metadata */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-4 bg-secondary-50 rounded-lg">
          <div className="text-sm font-medium text-secondary-500">请求ID</div>
          <div className="font-mono text-sm text-secondary-900 truncate">{result.request_id}</div>
        </div>
        <div className="p-4 bg-secondary-50 rounded-lg">
          <div className="text-sm font-medium text-secondary-500">状态</div>
          <div className="flex items-center">
            <div
              className={`h-2 w-2 rounded-full mr-2 ${
                result.status === 'completed'
                  ? 'bg-green-500'
                  : result.status === 'processing'
                  ? 'bg-yellow-500'
                  : 'bg-red-500'
              }`}
            />
            <span className="capitalize">{result.status}</span>
          </div>
        </div>
        <div className="p-4 bg-secondary-50 rounded-lg">
          <div className="text-sm font-medium text-secondary-500">生成时间</div>
          <div className="text-secondary-900">
            {new Date().toLocaleString('zh-CN', {
              year: 'numeric',
              month: 'short',
              day: 'numeric',
              hour: '2-digit',
              minute: '2-digit',
            })}
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex justify-center space-x-4 pt-4 border-t border-secondary-200">
        <button className="flex items-center space-x-2 px-4 py-2 bg-secondary-100 hover:bg-secondary-200 text-secondary-700 rounded-lg transition-colors">
          <Share2 className="h-4 w-4" />
          <span>分享结果</span>
        </button>
        <button
          onClick={handleRegenerate}
          className="flex items-center space-x-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
        >
          <RefreshCw className="h-4 w-4" />
          <span>使用相同设置重新生成</span>
        </button>
      </div>
    </div>
  )
}

export default ResultDisplay