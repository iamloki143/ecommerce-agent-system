import { useEffect, useRef, useState } from 'react';
import { api, errorMessage } from '../api';
import type { Conversation, Message } from '../types';
import { PageTitle, Empty, date } from '../components/UI';

export default function Support() {
  const [threads, setThreads] = useState<Conversation[]>([]);
  const [active, setActive] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [subject, setSubject] = useState('');
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  async function load() {
    const { data } = await api.get('/conversations/');
    setThreads(data);
  }

  useEffect(() => {
    load().catch(e => setErr(errorMessage(e)));
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, busy]);

  async function openConversation(id: number) {
    setActive(id);
    setMessages([]);
    setErr('');

    try {
      const { data } = await api.get(`/conversations/${id}/messages`);
      setMessages(data);
    } catch (e) {
      setErr(errorMessage(e));
    }
  }

  async function createConversation() {
    setErr('');

    try {
      const { data } = await api.post('/conversations/', {
        subject: subject.trim() || 'Customer support'
      });

      setSubject('');
      await load();
      await openConversation(data.id);
    } catch (e) {
      setErr(errorMessage(e));
    }
  }

  async function sendMessage() {
    const messageText = draft.trim();

    if (!active || !messageText || busy) return;

    setBusy(true);
    setErr('');
    setDraft('');

    try {
      const { data } = await api.post(
        `/conversations/${active}/messages`,
        { content: messageText }
      );

      setMessages(current => [
        ...current,
        data.customer_message,
        data.assistant_message
      ]);

      await load();
    } catch (e) {
      setDraft(messageText);
      setErr(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  const activeThread = threads.find(t => t.id === active);

  return (
    <>
      <PageTitle
        title="TechStore AI Support"
        sub="Ask about orders, delivery, returns, refunds and store policies."
      />

      <div className="chat-layout">

        <aside className="thread-list">
          <div className="history-heading">
            <h3>Chat History</h3>
            <button
              type="button"
              className="primary small"
              onClick={createConversation}
            >
              + New chat
            </button>
          </div>

          <div className="subject-area">
            <input
              placeholder="Name this chat (optional)"
              value={subject}
              onChange={e => setSubject(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  createConversation();
                }
              }}
            />
            <small>
              Give your conversation a name, or leave it blank.
            </small>
          </div>

          <div className="history-items">
            {threads.length === 0 ? (
              <div className="history-empty">
                Your conversations will appear here.
              </div>
            ) : (
              threads.map(t => (
                <button
                  type="button"
                  key={t.id}
                  className={`thread ${active === t.id ? 'selected' : ''}`}
                  onClick={() => openConversation(t.id)}
                >
                  <span className="thread-title">
                    {t.subject || `Conversation #${t.id}`}
                  </span>
                  <span className="thread-date">
                    {date(t.updated_at)}
                  </span>
                </button>
              ))
            )}
          </div>
        </aside>

        <section className="chat-panel">
          <div className="chat-head">
            <div>
              <b>
                {activeThread?.subject ||
                  (active ? `Conversation #${active}` : 'TechStore AI Assistant')}
              </b>
              <small>
                Powered by TechStore's multi-agent support system
              </small>
            </div>
          </div>

          <div className="messages">
            {messages.length > 0 ? (
              messages.map(m => (
                <div
                  className={`bubble ${
                    m.sender_type === 'customer' ? 'mine' : ''
                  }`}
                  key={m.id}
                >
                  <small>
                    {m.sender_name || m.sender_type} · {date(m.created_at)}
                  </small>
                  <p>{m.content}</p>
                </div>
              ))
            ) : (
              <Empty>
                {active
                  ? 'Start by sending a message.'
                  : 'Select a previous chat or start a new conversation.'}
              </Empty>
            )}

            {busy && (
              <div className="thinking-indicator">
                <span className="thinking-dots">
                  <i></i><i></i><i></i>
                </span>
                TechStore AI is thinking...
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {err && <div className="alert error">{err}</div>}

          <div className="chat-compose">
            <textarea
              placeholder={
                active
                  ? 'Message TechStore AI...'
                  : 'Start a new chat to send a message'
              }
              disabled={!active || busy}
              value={draft}
              onChange={e => setDraft(e.target.value)}
            />

            <button
              type="button"
              className="primary"
              disabled={!active || busy || !draft.trim()}
              onClick={sendMessage}
            >
              Send
            </button>
          </div>
        </section>
      </div>
    </>
  );
}
