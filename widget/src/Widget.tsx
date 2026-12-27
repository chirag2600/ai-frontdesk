import React, { useState, useRef, useEffect } from 'react'
import './Widget.css'

interface Message {
  role: 'user' | 'assistant'
  content: string
  citations?: Array<{ title: string; url: string }>
}

interface WidgetConfig {
  business_name: string
  greeting: string
  brand_colors: Record<string, string>
  booking_url?: string
}

export default function Widget({ clientId }: { clientId: string }) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [config, setConfig] = useState<WidgetConfig | null>(null)
  const [sessionId] = useState(() => `session-${Math.random().toString(36).substr(2, 9)}`)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    // Load widget config
    fetch(`/widget-config/${clientId}`)
      .then(r => r.json())
      .then(setConfig)
      .catch(console.error)

    // Load session ID from localStorage
    const stored = localStorage.getItem(`widget-session-${clientId}`)
    if (!stored) {
      localStorage.setItem(`widget-session-${clientId}`, sessionId)
    }
  }, [clientId, sessionId])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMsg: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const response = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          client_id: clientId,
          session_id: sessionId,
          message: input,
        }),
      })

      if (!response.ok) throw new Error('Chat failed')

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let assistantMsg = ''
      let citations: Array<{ title: string; url: string }> = []

      while (reader) {
        const { done, value } = await reader.read()
        if (done) break

        const text = decoder.decode(value)
        const lines = text.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.slice(6))
            if (data.text) {
              assistantMsg += data.text
            }
            if (data.citations) {
              citations = data.citations
            }
          }
        }
      }

      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: assistantMsg, citations },
      ])
    } catch (error) {
      console.error('Chat error:', error)
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: '❌ Error. Please try again.' },
      ])
    } finally {
      setLoading(false)
    }
  }

  if (!config) return null

  const bgColor = config.brand_colors?.background || '#ffffff'
  const primaryColor = config.brand_colors?.primary || '#2563eb'

  return (
    <>
      {/* Button */}
      <button
        onClick={() => setOpen(!open)}
        className="widget-button"
        style={{ backgroundColor: primaryColor }}
        title="Chat with us"
      >
        💬
      </button>

      {/* Panel */}
      {open && (
        <div className="widget-panel" style={{ backgroundColor: bgColor }}>
          <div className="widget-header" style={{ backgroundColor: primaryColor }}>
            <h3>{config.business_name}</h3>
            <button onClick={() => setOpen(false)}>✕</button>
          </div>

          <div className="widget-messages">
            {messages.length === 0 && (
              <div className="widget-greeting">
                <p>{config.greeting}</p>
              </div>
            )}

            {messages.map((msg, i) => (
              <div key={i} className={`widget-message widget-message-${msg.role}`}>
                <p>{msg.content}</p>
                {msg.citations && msg.citations.length > 0 && (
                  <div className="widget-citations">
                    📎 Sources:
                    {msg.citations.map((c, j) => (
                      <a key={j} href={c.url} target="_blank" rel="noopener noreferrer">
                        {c.title}
                      </a>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="widget-message widget-message-assistant">
                <p>⏳ Thinking...</p>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <div className="widget-input">
            <input
              type="text"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyPress={e => e.key === 'Enter' && sendMessage()}
              placeholder="Ask a question..."
              disabled={loading}
            />
            <button onClick={sendMessage} disabled={loading || !input.trim()}>
              Send
            </button>
          </div>

          {config.booking_url && (
            <div className="widget-booking">
              <a href={config.booking_url} target="_blank" rel="noopener noreferrer">
                📅 Book Now
              </a>
            </div>
          )}
        </div>
      )}
    </>
  )
}
