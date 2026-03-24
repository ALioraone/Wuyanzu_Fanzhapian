import { useState } from 'react'
import { Send, Sparkles, Palette, Type } from 'lucide-react'

interface InputFormProps {
  onGenerate: (text: string, style: string, imageStyle: string) => Promise<void>
  isLoading: boolean
}

const InputForm = ({ onGenerate, isLoading }: InputFormProps) => {
  const [text, setText] = useState('')
  const [style, setStyle] = useState('abstract')
  const [imageStyle, setImageStyle] = useState('artistic')

  const copywritingStyles = [
    { value: 'abstract', label: 'Abstract', description: '富有诗意和想象力' },
    { value: 'poetic', label: 'Poetic', description: '诗意的、优美的语言' },
    { value: 'professional', label: 'Professional', description: '专业、正式的风格' },
    { value: 'creative', label: 'Creative', description: '创新、引人注目的文案' },
    { value: 'minimalist', label: 'Minimalist', description: '极简、简洁的表达' },
    { value: 'emotional', label: 'Emotional', description: '情感丰富、有感染力' },
    { value: 'humorous', label: 'Humorous', description: '幽默、风趣的语调' },
    { value: 'inspirational', label: 'Inspirational', description: '激励人心、积极向上' },
  ]

  const imageStyles = [
    { value: 'artistic', label: 'Artistic', description: '艺术风格，如油画、水彩' },
    { value: 'realistic', label: 'Realistic', description: '写实风格，如摄影作品' },
    { value: 'minimalist', label: 'Minimalist', description: '极简风格，简洁线条' },
    { value: 'abstract', label: 'Abstract', description: '抽象风格，现代艺术' },
    { value: 'fantasy', label: 'Fantasy', description: '奇幻风格，充满想象力' },
    { value: 'cyberpunk', label: 'Cyberpunk', description: '赛博朋克，未来科技' },
    { value: 'impressionist', label: 'Impressionist', description: '印象派，光影效果' },
    { value: 'surreal', label: 'Surreal', description: '超现实主义，梦幻场景' },
  ]

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!text.trim() || isLoading) return

    await onGenerate(text.trim(), style, imageStyle)
  }

  const exampleTexts = [
    '梦想与希望',
    '星空下的思考',
    '数字时代的孤独',
    '城市的脉搏',
    '时间的河流',
    '科技与人文',
    '自然的呼吸',
    '未来的可能性',
  ]

  const handleExampleClick = (example: string) => {
    setText(example)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Text Input */}
      <div>
        <label className="block text-sm font-medium text-secondary-700 mb-2">
          <div className="flex items-center space-x-2">
            <Type className="h-4 w-4" />
            <span>输入基础词汇或短语</span>
          </div>
        </label>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="例如：梦想与希望、城市之光、数字未来..."
          className="input-primary min-h-[120px] resize-none"
          required
          disabled={isLoading}
        />
        <div className="mt-2">
          <p className="text-sm text-secondary-500 mb-2">试试这些例子：</p>
          <div className="flex flex-wrap gap-2">
            {exampleTexts.map((example) => (
              <button
                key={example}
                type="button"
                onClick={() => handleExampleClick(example)}
                className="px-3 py-1.5 text-sm bg-secondary-100 hover:bg-secondary-200 text-secondary-700 rounded-lg transition-colors"
                disabled={isLoading}
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Style Selection */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Copywriting Style */}
        <div>
          <label className="block text-sm font-medium text-secondary-700 mb-2">
            <div className="flex items-center space-x-2">
              <Sparkles className="h-4 w-4" />
              <span>文案风格</span>
            </div>
          </label>
          <div className="space-y-2">
            {copywritingStyles.map((s) => (
              <label
                key={s.value}
                className={`flex items-center space-x-3 p-3 rounded-lg border cursor-pointer transition-all ${
                  style === s.value
                    ? 'border-primary-300 bg-primary-50'
                    : 'border-secondary-200 hover:bg-secondary-50'
                }`}
              >
                <input
                  type="radio"
                  name="copywritingStyle"
                  value={s.value}
                  checked={style === s.value}
                  onChange={(e) => setStyle(e.target.value)}
                  className="h-4 w-4 text-primary-600"
                  disabled={isLoading}
                />
                <div className="flex-1">
                  <div className="font-medium text-secondary-900">{s.label}</div>
                  <div className="text-xs text-secondary-500">{s.description}</div>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Image Style */}
        <div>
          <label className="block text-sm font-medium text-secondary-700 mb-2">
            <div className="flex items-center space-x-2">
              <Palette className="h-4 w-4" />
              <span>图像风格</span>
            </div>
          </label>
          <div className="space-y-2">
            {imageStyles.map((s) => (
              <label
                key={s.value}
                className={`flex items-center space-x-3 p-3 rounded-lg border cursor-pointer transition-all ${
                  imageStyle === s.value
                    ? 'border-primary-300 bg-primary-50'
                    : 'border-secondary-200 hover:bg-secondary-50'
                }`}
              >
                <input
                  type="radio"
                  name="imageStyle"
                  value={s.value}
                  checked={imageStyle === s.value}
                  onChange={(e) => setImageStyle(e.target.value)}
                  className="h-4 w-4 text-primary-600"
                  disabled={isLoading}
                />
                <div className="flex-1">
                  <div className="font-medium text-secondary-900">{s.label}</div>
                  <div className="text-xs text-secondary-500">{s.description}</div>
                </div>
              </label>
            ))}
          </div>
        </div>
      </div>

      {/* Generate Button */}
      <div className="pt-4">
        <button
          type="submit"
          disabled={!text.trim() || isLoading}
          className="w-full btn-primary flex items-center justify-center space-x-3 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <>
              <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent" />
              <span>生成中...</span>
            </>
          ) : (
            <>
              <Send className="h-5 w-5" />
              <span>生成文案与配图</span>
              <Sparkles className="h-5 w-5" />
            </>
          )}
        </button>
        <p className="mt-2 text-center text-sm text-secondary-500">
          点击生成，AI将为您创作独特的文案和配图
        </p>
      </div>
    </form>
  )
}

export default InputForm