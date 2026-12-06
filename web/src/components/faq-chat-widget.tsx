import { useEffect, useRef, useState, type FormEvent } from 'react'

// --------------------------------
//  PYTHON BOT CONFIG
// --------------------------------
const BOT_URL =
  (import.meta.env as { VITE_AI_BASE_URL?: string }).VITE_AI_BASE_URL ??
  'http://localhost:8000'

const WELCOME = 'Hoi! Ik ben de SuriHealth-assistent. Waarmee kan ik je helpen?'

type Message = { id: string; role: 'user' | 'bot'; text: string }

// --------------------------------
//  ICONS
// --------------------------------
function RobotIcon({ className = 'w-6 h-6' }: { className?: string }) {
  return (
    <svg viewBox="0 0 48 48" className={className} aria-hidden="true">
      <line x1="24" y1="6" x2="24" y2="13" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <circle cx="24" cy="5" r="2.75" fill="currentColor" />
      <rect x="7" y="13" width="34" height="27" rx="8" fill="currentColor" />
      <rect x="3" y="22" width="4" height="9" rx="2" fill="currentColor" />
      <rect x="41" y="22" width="4" height="9" rx="2" fill="currentColor" />
      <circle cx="18" cy="25" r="3.25" fill="var(--primary-color)" />
      <circle cx="30" cy="25" r="3.25" fill="var(--primary-color)" />
      <rect x="18" y="32" width="12" height="2.5" rx="1.25" fill="var(--primary-color)" />
    </svg>
  )
}

function SendIcon({ className = 'w-5 h-5' }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor"
         strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M22 2 11 13" />
      <path d="M22 2 15 22l-4-9-9-4 20-7Z" />
    </svg>
  )
}

function CloseIcon({ className = 'w-5 h-5' }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor"
         strokeWidth="2.5" strokeLinecap="round" aria-hidden="true">
      <path d="M6 6l12 12M18 6 6 18" />
    </svg>
  )
}

function TypingDots() {
  return (
    <div className="flex justify-start" aria-label="Assistent is aan het typen">
      <div className="flex items-center gap-1 rounded-2xl rounded-bl-sm bg-[var(--black-color)]/5 px-4 py-3">
        {[0, 150, 300].map((d) => (
          <span
            key={d}
            className="h-2 w-2 animate-bounce rounded-full bg-[var(--primary-color)]/70"
            style={{ animationDelay: `${d}ms` }}
          />
        ))}
      </div>
    </div>
  )
}

// --------------------------------
//  FAQ WIDGET COMPONENT
// --------------------------------
export function FaqChatWidget() {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    { id: 'welcome', role: 'bot', text: WELCOME },
  ])
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const el = scrollRef.current
    if (!el) return
    el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
  }, [messages, loading])

  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false)
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  async function send(e: FormEvent) {
    e.preventDefault()
    const text = input.trim()
    if (!text || loading) return

    setMessages((m) => [...m, { id: crypto.randomUUID(), role: 'user', text }])
    setInput('')
    setLoading(true)

    try {
      const res = await fetch(`${BOT_URL}/api/faq`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = (await res.json()) as { reply?: string }
      if (!data.reply) throw new Error('Empty reply')
      setMessages((m) => [...m, { id: crypto.randomUUID(), role: 'bot', text: data.reply! }])
    } catch {
      setMessages((m) => [
        ...m,
        { id: crypto.randomUUID(), role: 'bot', text: 'Sorry, er ging iets mis. Probeer het later opnieuw.' },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      {open && (
        <div
          role="dialog"
          aria-label="FAQ chatbot"
          className="fixed bottom-24 right-6 z-50 flex h-[28rem] w-80 max-w-[calc(100vw_-_3rem)] flex-col overflow-hidden rounded-2xl border border-[var(--black-color)]/10 bg-[var(--white-color)] shadow-2xl sm:w-96"
        >
          <header className="flex items-center gap-3 bg-[var(--primary-color)] px-4 py-3 text-[var(--white-color)]">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--white-color)]/15">
              <RobotIcon className="h-6 w-6" />
            </span>
            <div className="flex-1">
              <p className="font-semibold leading-tight">SuriHealth Assistent</p>
              <p className="text-xs opacity-90">Online</p>
            </div>
            <button
              type="button"
              onClick={() => setOpen(false)}
              aria-label="Sluit chat"
              className="flex h-8 w-8 items-center justify-center rounded-full hover:bg-[var(--white-color)]/15"
            >
              <CloseIcon />
            </button>
          </header>

          <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto p-4" aria-live="polite">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`max-w-[80%] rounded-2xl px-3 py-2 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'ml-auto rounded-br-sm bg-[var(--primary-color)] text-[var(--white-color)]'
                    : 'rounded-bl-sm bg-[var(--black-color)]/5 text-[var(--black-color)]'
                }`}
              >
                {m.text}
              </div>
            ))}
            {loading && <TypingDots />}
          </div>

          <form onSubmit={send} className="flex items-center gap-2 border-t border-[var(--black-color)]/10 p-3">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Stel een vraag…"
              aria-label="Bericht"
              className="flex-1 rounded-full border border-[var(--black-color)]/15 px-3 py-2 text-sm outline-none focus:border-[var(--primary-color)]"
            />
            <button
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Verstuur"
              className="flex h-10 w-10 items-center justify-center rounded-full bg-[var(--primary-color)] text-[var(--white-color)] transition hover:bg-[var(--secondary-color)] disabled:cursor-not-allowed disabled:opacity-40"
            >
              <SendIcon />
            </button>
          </form>
        </div>
      )}

      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label={open ? 'Sluit chat' : 'Open chat'}
        aria-expanded={open}
        className="fixed bottom-6 right-6 z-50 flex h-16 w-16 items-center justify-center rounded-full bg-[var(--primary-color)] text-[var(--white-color)] shadow-[var(--box-shadow)] transition-transform hover:scale-105 hover:bg-[var(--secondary-color)] active:scale-95"
      >
        {open ? <CloseIcon className="h-7 w-7" /> : <RobotIcon className="h-8 w-8" />}
      </button>
    </>
  )
}