import { useState, useRef, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import ReactMarkdown from 'react-markdown';
import './Assistant.css';

function Assistant() {
    const [messages, setMessages] = useState([
        { role: 'model', content: "Hello! I'm FitAI, your personal fitness and nutrition assistant. How can I help you reach your goals today?" }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [sessions, setSessions] = useState([]);
    const [sessionId, setSessionId] = useState(null);
    const [limits, setLimits] = useState({ remaining: null, max: null });
    const inputRef = useRef(null);
    const messagesEndRef = useRef(null);

    // Fetch previous sessions on mount
    useEffect(() => {
        fetchSessions();
    }, []);

    const fetchSessions = async () => {
        try {
            const response = await api.get('assistant/sessions/');
            setSessions(response.data);
        } catch (error) {
            console.error('Error fetching sessions:', error);
        }
    };

    const loadSession = async (id) => {
        setLoading(true);
        try {
            const response = await api.get(`assistant/sessions/${id}/`);
            setSessionId(id);
            setMessages(response.data.messages.map(m => ({
                role: m.role,
                content: m.content
            })));
        } catch (error) {
            console.error('Error loading session:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleDeleteSession = async (e, id) => {
        e.stopPropagation(); // Don't trigger loadSession
        if (!window.confirm("Are you sure you want to delete this chat?")) return;

        try {
            await api.delete(`assistant/sessions/${id}/`);
            if (sessionId === id) {
                startNewSession();
            }
            fetchSessions();
        } catch (error) {
            console.error('Error deleting session:', error);
        }
    };

    const handleCopySession = async (e, id) => {
        e.stopPropagation();
        try {
            const response = await api.get(`assistant/sessions/${id}/`);
            const text = response.data.messages
                .map(m => `${m.role === 'user' ? 'User' : 'AI'}: ${m.content}`)
                .join('\n\n');
            await navigator.clipboard.writeText(text);
            alert("Chat copied to clipboard!");
        } catch (error) {
            console.error('Error copying session:', error);
        }
    };

    const handleShareSession = (e, id) => {
        e.stopPropagation();
        const url = `${window.location.origin}/assistant?session=${id}`;
        navigator.clipboard.writeText(url);
        alert("Shareable local link copied to clipboard!");
    };

    const startNewSession = () => {
        setMessages([{ role: 'model', content: "Hello! I'm FitAI, your personal fitness and nutrition assistant. How can I help you reach your goals today?" }]);
        setSessionId(null);
        setLimits({ remaining: null, max: null });
        inputRef.current?.focus();
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    // Auto-focus input on mount
    useEffect(() => {
        inputRef.current?.focus();
    }, []);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend(e);
        }
    };

    const handleSend = async (e) => {
        if (e) e.preventDefault();
        if (!input.trim()) return;

        const userMsg = input.trim();
        setInput('');
        
        // Optimistically add user message
        setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
        setLoading(true);

        try {
            const payload = { message: userMsg };
            if (sessionId) {
                payload.session_id = sessionId;
            }

            const response = await api.post('assistant/chat/', payload);
            
            // Save session ID and refresh sessions list if it was a new session
            if (!sessionId && response.data.session_id) {
                setSessionId(response.data.session_id);
                fetchSessions();
            }

            if (response.data.ai_requests_remaining !== undefined) {
                setLimits({
                    remaining: response.data.ai_requests_remaining,
                    max: response.data.ai_requests_max
                });
            }

            setMessages(prev => [...prev, { role: 'model', content: response.data.message }]);
        } catch (error) {
            console.error('Error communicating with AI:', error);
            
            let errorMessage = "I'm sorry, I'm having trouble connecting right now. Please try again later.";
            if (error.response && error.response.data && error.response.data.detail) {
                errorMessage = error.response.data.detail;
            }

            setMessages(prev => [...prev, { 
                role: 'model', 
                content: errorMessage,
                isError: true
            }]);
        } finally {
            setLoading(false);
            // Re-focus after sending
            inputRef.current?.focus();
        }
    };

    return (
        <Layout>
            <div className="assistant-page-container">
                {/* Sidebar */}
                <aside className="assistant-sidebar">
                    <button className="new-chat-btn" onClick={startNewSession}>
                        <span>+</span> New Chat
                    </button>
                    
                    <div className="sessions-list">
                        <div className="sessions-label">Recent Chats</div>
                        {sessions.map(session => (
                            <div 
                                key={session.id} 
                                className={`session-item ${sessionId === session.id ? 'active' : ''}`}
                                onClick={() => loadSession(session.id)}
                            >
                                <div className="session-info">
                                    <span className="session-icon">💬</span>
                                    <span className="session-title">{session.title}</span>
                                </div>
                                <div className="session-actions">
                                    <button className="sess-act-btn" onClick={(e) => handleCopySession(e, session.id)} title="Copy All">
                                        📋
                                    </button>
                                    <button className="sess-act-btn" onClick={(e) => handleShareSession(e, session.id)} title="Share">
                                        🔗
                                    </button>
                                    <button className="sess-act-btn delete" onClick={(e) => handleDeleteSession(e, session.id)} title="Delete">
                                        🗑️
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    {limits.max && (
                        <div className="sidebar-limits">
                            <div className="limit-progress-bg">
                                <div 
                                    className="limit-progress-fill" 
                                    style={{ width: `${(limits.remaining / limits.max) * 100}%` }}
                                ></div>
                            </div>
                            <span>{limits.remaining} / {limits.max} Calls Left</span>
                        </div>
                    )}
                </aside>

                {/* Main Chat Area */}
                <div className="assistant-main">
                    <div className="chat-header">
                        <div className="chat-header-main">
                            <h2>🤖 FitAI Coach</h2>
                            <p>Ask anything about workouts, diet, or your progress</p>
                        </div>
                    </div>

                    <div className="chat-window">
                        <div className="messages-list">
                            {messages.map((msg, idx) => (
                                <div key={idx} className={`message-bubble ${msg.role}`}>
                                    <div className="bubble-content">
                                        {msg.role === 'model' ? (
                                            <ReactMarkdown>{msg.content}</ReactMarkdown>
                                        ) : (
                                            msg.content
                                        )}
                                    </div>
                                </div>
                            ))}
                            {loading && (
                                <div className="message-bubble model loading-indicator">
                                    <div className="bubble-content">
                                        <span className="dot"></span>
                                        <span className="dot"></span>
                                        <span className="dot"></span>
                                    </div>
                                </div>
                            )}
                            <div ref={messagesEndRef} />
                        </div>

                        <div className="chat-input-container">
                            <form className="chat-input-form" onSubmit={handleSend}>
                                <textarea 
                                    ref={inputRef}
                                    className="chat-input" 
                                    placeholder={loading ? "FitAI is thinking..." : "e.g. Can you suggest a high protein breakfast?"}
                                    value={input}
                                    onChange={(e) => setInput(e.target.value)}
                                    onKeyDown={handleKeyDown}
                                    rows="1"
                                />
                                <button type="submit" className="chat-send-btn" disabled={loading || !input.trim()}>
                                    {loading ? "..." : "Send"}
                                </button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </Layout>
    );
}

export default Assistant;
