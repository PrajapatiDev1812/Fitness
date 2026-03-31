import { useState, useRef, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Assistant.css';

function Assistant() {
    const [messages, setMessages] = useState([
        { role: 'model', content: "Hello! I'm FitAI, your personal fitness and nutrition assistant. How can I help you reach your goals today?" }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const inputRef = useRef(null);
    const messagesEndRef = useRef(null);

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
            
            // Save session ID for contextual conversation
            if (!sessionId && response.data.session_id) {
                setSessionId(response.data.session_id);
            }

            setMessages(prev => [...prev, { role: 'model', content: response.data.message }]);
        } catch (error) {
            console.error('Error communicating with AI:', error);
            setMessages(prev => [...prev, { 
                role: 'model', 
                content: "I'm sorry, I'm having trouble connecting right now. Please try again later." 
            }]);
        } finally {
            setLoading(false);
            // Re-focus after sending
            inputRef.current?.focus();
        }
    };

    return (
        <Layout>
            <div className="assistant-container">
                <div className="chat-header">
                    <h2>🤖 FitAI Coach</h2>
                    <p>Ask anything about workouts, diet, or your progress</p>
                </div>

                <div className="chat-window">
                    <div className="messages-list">
                        {messages.map((msg, idx) => (
                            <div key={idx} className={`message-bubble ${msg.role}`}>
                                <div className="bubble-content" style={{ whiteSpace: 'pre-wrap' }}>
                                    {msg.content}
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

                    <form className="chat-input-form" onSubmit={handleSend}>
                        <textarea 
                            ref={inputRef}
                            className="chat-input" 
                            placeholder={loading ? "FitAI is thinking..." : "e.g. Can you suggest a high protein breakfast? (Shift+Enter for new line)"}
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
        </Layout>
    );
}

export default Assistant;
