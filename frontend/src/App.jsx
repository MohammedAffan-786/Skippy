import React, { useEffect, useRef, useState } from 'react'
import { BookOpen, Headphones, Package, Send, ShieldAlert } from 'lucide-react'

const SAMPLE_QUESTIONS = [
  'What is the maximum weight limit for a parcel?',
  'How much does Express Air delivery cost?',
  'Can I cancel after the pickup agent is dispatched?',
  'How long do refunds take?',
  'Do you ship internationally to Dubai?',
]

export default function App() {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      text: "Hi! I'm Skyppy's Intercity Courier Support Assistant. Ask me anything about pricing, weight limits, delivery times, cancellations, refunds, or prohibited items.",
      sourceFaq: null,
      handoffOffered: false,
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [faqs, setFaqs] = useState([])
  const [handoffTickets, setHandoffTickets] = useState({})
  const bottomRef = useRef(null)

  useEffect(() => {
    fetch('/api/faqs')
      .then((r) => r.json())
      .then((data) => setFaqs(data.faqs || []))
      .catch(() => {})
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function sendQuestion(text) {
    const q = text.trim()
    if (!q || loading) return

    const userMsg = { id: `u-${Date.now()}`, role: 'user', text: q }
    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: q }),
      })
      const data = await res.json()
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          text: data.answer,
          questionAsked: q,
          sourceFaq: data.source_faq,
          handoffOffered: data.handoff_offered,
        },
      ])
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          text: 'Could not reach the Skyppy support server. Please verify the FastAPI backend is running on port 8000.',
          sourceFaq: null,
          handoffOffered: true,
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  async function handleHandoff(msgId, questionAsked) {
    try {
      const res = await fetch('/api/handoff', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: questionAsked || 'General support request' }),
      })
      const data = await res.json()
      setHandoffTickets((prev) => ({ ...prev, [msgId]: data.message }))
    } catch {
      setHandoffTickets((prev) => ({
        ...prev,
        [msgId]: 'Human agent requested. A specialist will connect shortly.',
      }))
    }
  }

  return (
    <div className="app-shell">
      <main className="chat-panel">
        <header className="chat-header">
          <div className="brand">
            <div className="brand-icon">
              <Package size={20} />
            </div>
            <div>
              <h1>Skyppy Support Assistant</h1>
              <p>Grounded strictly in Skyppy&apos;s 15-FAQ Help Center</p>
            </div>
          </div>
          <span className="status-pill">Citation-Backed RAG</span>
        </header>

        <div className="messages">
          {messages.map((m) => (
            <div key={m.id} className={`msg-row ${m.role}`}>
              <div className="bubble">{m.text}</div>

              {m.role === 'assistant' && m.sourceFaq && (
                <div className="source-card">
                  <BookOpen size={15} style={{ flexShrink: 0, marginTop: 2 }} />
                  <div>
                    <strong>Source: {m.sourceFaq.id} ({m.sourceFaq.category})</strong>
                    <div>{m.sourceFaq.question}</div>
                  </div>
                </div>
              )}

              {m.role === 'assistant' && m.handoffOffered && (
                <div className="handoff-card">
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                    <ShieldAlert size={15} />
                    <span>Outside Skyppy FAQ knowledge base — no guessing.</span>
                  </div>
                  {handoffTickets[m.id] ? (
                    <div className="handoff-done">{handoffTickets[m.id]}</div>
                  ) : (
                    <button
                      type="button"
                      className="handoff-btn"
                      onClick={() => handleHandoff(m.id, m.questionAsked)}
                    >
                      <Headphones size={14} />
                      Connect to Human Agent
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        <div className="suggestions">
          {SAMPLE_QUESTIONS.map((q) => (
            <button key={q} type="button" className="chip" onClick={() => sendQuestion(q)}>
              {q}
            </button>
          ))}
        </div>

        <form
          className="input-bar"
          onSubmit={(e) => {
            e.preventDefault()
            sendQuestion(input)
          }}
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about pricing, weight limits, refunds, prohibited items..."
            disabled={loading}
          />
          <button type="submit" className="send-btn" disabled={loading || !input.trim()}>
            <Send size={15} />
            {loading ? 'Sending...' : 'Send'}
          </button>
        </form>
      </main>

      <aside className="faq-sidebar">
        <h2>Help Center ({faqs.length} FAQs)</h2>
        <p className="sub">All answers are strictly grounded in these documents.</p>
        <div className="faq-list">
          {faqs.map((faq) => (
            <div key={faq.id} className="faq-item">
              <div className="faq-meta">
                {faq.id} • {faq.category}
              </div>
              <div className="faq-q">{faq.question}</div>
              <div className="faq-a">{faq.answer}</div>
            </div>
          ))}
        </div>
      </aside>
    </div>
  )
}
