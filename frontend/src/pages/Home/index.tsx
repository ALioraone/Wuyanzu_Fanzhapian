import { useState } from 'react'
import { Sparkles, Image as ImageIcon, RefreshCw, Download, Copy } from 'lucide-react'
import InputForm from '@/components/InputForm'
import ResultDisplay from '@/components/ResultDisplay'
import { useGenerationStore } from '@/stores/generationStore'

const Home = () => {
  const { currentResult, isLoading, generateContent } = useGenerationStore()
  const [activeTab, setActiveTab] = useState<'input' | 'result'>('input')

  const handleGenerate = async (text: string, style: string, imageStyle: string) => {
    await generateContent(text, style, imageStyle)
    setActiveTab('result')
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Hero Section */}
      <div className="text-center mb-12">
        <h1 className="text-4xl md:text-5xl font-bold text-secondary-900 mb-4">
          Transform Words into{' '}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-purple-600">
            Creative Art
          </span>
        </h1>
        <p className="text-lg text-secondary-600 max-w-2xl mx-auto">
          Enter a word or phrase, and our AI will generate abstract copywriting and stunning images.
          Perfect for creative projects, marketing, and inspiration.
        </p>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column - Input */}
        <div className={`transition-all duration-300 ${activeTab === 'input' ? 'lg:col-span-2' : ''}`}>
          <div className="card h-full">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-primary-100 rounded-lg">
                  <Sparkles className="h-6 w-6 text-primary-600" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-secondary-900">Create New</h2>
                  <p className="text-secondary-500">Enter your inspiration and choose styles</p>
                </div>
              </div>
              {currentResult && (
                <button
                  onClick={() => setActiveTab('input')}
                  className="btn-secondary flex items-center space-x-2"
                >
                  <RefreshCw className="h-4 w-4" />
                  <span>New Generation</span>
                </button>
              )}
            </div>

            <InputForm onGenerate={handleGenerate} isLoading={isLoading} />
          </div>
        </div>

        {/* Right Column - Result */}
        {currentResult && (
          <div className={`transition-all duration-300 ${activeTab === 'result' ? 'lg:col-span-2' : ''}`}>
            <div className="card h-full">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-green-100 rounded-lg">
                    <ImageIcon className="h-6 w-6 text-green-600" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-secondary-900">Generated Result</h2>
                    <p className="text-secondary-500">Your creative content is ready</p>
                  </div>
                </div>
                <div className="flex space-x-2">
                  <button
                    onClick={() => setActiveTab('result')}
                    className="btn-primary flex items-center space-x-2"
                  >
                    <Copy className="h-4 w-4" />
                    <span>Copy Text</span>
                  </button>
                  {currentResult.imageUrl && (
                    <button className="btn-secondary flex items-center space-x-2">
                      <Download className="h-4 w-4" />
                      <span>Download Image</span>
                    </button>
                  )}
                </div>
              </div>

              <ResultDisplay result={currentResult} />
            </div>
          </div>
        )}

        {/* Empty State for Result Column */}
        {!currentResult && activeTab === 'input' && (
          <div className="hidden lg:block">
            <div className="card h-full flex flex-col items-center justify-center p-12 text-center">
              <div className="p-4 bg-secondary-100 rounded-full mb-4">
                <ImageIcon className="h-12 w-12 text-secondary-400" />
              </div>
              <h3 className="text-xl font-semibold text-secondary-800 mb-2">Your Creation Awaits</h3>
              <p className="text-secondary-600 mb-6">
                Enter your text and generate to see the magic happen here.
              </p>
              <div className="text-secondary-400">
                <Sparkles className="h-8 w-8 mx-auto animate-pulse" />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Features Grid */}
      <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card text-center">
          <div className="p-3 bg-blue-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
            <Sparkles className="h-6 w-6 text-blue-600" />
          </div>
          <h3 className="text-lg font-semibold text-secondary-900 mb-2">AI-Powered Copywriting</h3>
          <p className="text-secondary-600">
            Generate abstract, poetic, or professional copywriting from simple words.
          </p>
        </div>

        <div className="card text-center">
          <div className="p-3 bg-purple-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
            <ImageIcon className="h-6 w-6 text-purple-600" />
          </div>
          <h3 className="text-lg font-semibold text-secondary-900 mb-2">Stunning Visuals</h3>
          <p className="text-secondary-600">
            Create beautiful images that match your文案 with AI image generation.
          </p>
        </div>

        <div className="card text-center">
          <div className="p-3 bg-green-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
            <RefreshCw className="h-6 w-6 text-green-600" />
          </div>
          <h3 className="text-lg font-semibold text-secondary-900 mb-2">Multiple Styles</h3>
          <p className="text-secondary-600">
            Choose from various文案 and image styles to match your creative vision.
          </p>
        </div>
      </div>
    </div>
  )
}

export default Home