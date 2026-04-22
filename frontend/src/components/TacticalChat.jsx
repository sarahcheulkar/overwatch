import React, { useState, useEffect, useRef } from 'react';

export default function TacticalChat({ userRole }) {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const scrollRef = useRef(null);

    // Initial load and sync
    useEffect(() => {
        const stored = localStorage.getItem('overwatch_chat');
        if (stored) setMessages(JSON.parse(stored));
    }, []);

    // Sync with other tabs
    useEffect(() => {
        const handleStorage = (e) => {
            if (e.key === 'overwatch_chat') {
                setMessages(JSON.parse(e.newValue));
            }
        };
        window.addEventListener('storage', handleStorage);
        return () => window.removeEventListener('storage', handleStorage);
    }, []);

    // Auto-scroll
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    const handleSendMessage = (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const newMessage = {
            id: Date.now(),
            sender: userRole === 'commander' ? 'COMMANDER' : 'OFFICER',
            text: input.trim(),
            time: new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
        };

        const updated = [...messages, newMessage].slice(-20); // Keep last 20
        setMessages(updated);
        localStorage.setItem('overwatch_chat', JSON.stringify(updated));
        setInput('');
    };

    return (
        <div className="area-card" style={{ height: '300px', display: 'flex', flexDirection: 'column', background: 'var(--bg-tertiary)', border: '1px solid var(--border)', padding: '0' }}>
            <div style={{ padding: '0.8rem', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-primary)' }}>
                <span style={{ fontFamily: 'var(--font-display)', fontSize: '0.7rem', color: 'var(--cyan)', letterSpacing: '2px' }}>ENCRYPTED COMMS CHANNEL</span>
                <span className="pulse-dot" style={{ width: '6px', height: '6px' }}></span>
            </div>

            <div 
                ref={scrollRef}
                style={{ flex: 1, overflowY: 'auto', padding: '1rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}
            >
                {messages.length === 0 ? (
                    <div style={{ textAlign: 'center', color: 'var(--text-dim)', fontSize: '0.7rem', marginTop: '2rem' }}>WAITING FOR SECURE UPLINK...</div>
                ) : (
                    messages.map((m) => (
                        <div key={m.id} style={{ alignSelf: m.sender === (userRole === 'commander' ? 'COMMANDER' : 'OFFICER') ? 'flex-end' : 'flex-start', maxWidth: '85%' }}>
                            <div style={{ fontSize: '0.6rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', marginBottom: '0.2rem', textAlign: m.sender === (userRole === 'commander' ? 'COMMANDER' : 'OFFICER') ? 'right' : 'left' }}>
                                [{m.time}] {m.sender}
                            </div>
                            <div style={{ 
                                padding: '0.5rem 0.8rem', 
                                background: m.sender === 'COMMANDER' ? 'var(--cyan-dim)' : 'var(--bg-primary)', 
                                border: `1px solid ${m.sender === 'COMMANDER' ? 'var(--cyan-glow)' : 'var(--border)'}`,
                                borderRadius: '4px',
                                color: m.sender === 'COMMANDER' ? 'var(--cyan)' : 'var(--text-primary)',
                                fontSize: '0.8rem',
                                fontFamily: 'var(--font-mono)'
                            }}>
                                {m.text}
                            </div>
                        </div>
                    ))
                )}
            </div>

            <form onSubmit={handleSendMessage} style={{ padding: '0.8rem', borderTop: '1px solid var(--border)', background: 'var(--bg-primary)' }}>
                <input 
                    type="text" 
                    placeholder="ENTER TACTICAL MESSAGE..." 
                    className="login-input"
                    style={{ background: 'transparent', margin: 0, padding: '0.5rem', fontSize: '0.8rem' }}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                />
            </form>
        </div>
    );
}
