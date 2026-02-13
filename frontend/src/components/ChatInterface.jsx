/**
 * Chat Interface Component
 * 
 * Main chat interface for asking questions and viewing responses
 */

import React, { useState, useEffect, useRef } from 'react';
import { queryAPI } from '../services/api';
import Editor from '@monaco-editor/react';
import './ChatInterface.css';

export default function ChatInterface({ repository }) {
    const [messages, setMessages] = useState([]);
    const [query, setQuery] = useState('');
    const [loading, setLoading] = useState(false);
    const [loadingHistory, setLoadingHistory] = useState(true);
    const messagesEndRef = useRef(null);

    useEffect(() => {
        loadChatHistory();
    }, [repository]);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const loadChatHistory = async () => {
        setLoadingHistory(true);
        try {
            const response = await queryAPI.getHistory(repository.repo_id);
            const history = response.data.map((item) => ({
                type: 'history',
                query: item.query,
                answer: item.response,
                chunks: item.retrieved_chunks,
            }));
            setMessages(history);
        } catch (error) {
            console.error('Error loading history:', error);
        } finally {
            setLoadingHistory(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!query.trim() || loading) return;

        const userQuery = query.trim();
        setQuery('');
        setLoading(true);

        // Add user message
        setMessages((prev) => [...prev, { type: 'user', text: userQuery }]);

        try {
            const response = await queryAPI.ask(repository.repo_id, userQuery);
            const { answer, retrieved_chunks } = response.data;

            // Add AI response
            setMessages((prev) => [
                ...prev,
                {
                    type: 'ai',
                    text: answer,
                    chunks: retrieved_chunks,
                },
            ]);
        } catch (error) {
            setMessages((prev) => [
                ...prev,
                {
                    type: 'error',
                    text: error.response?.data?.detail || 'Failed to get response. Please try again.',
                },
            ]);
        } finally {
            setLoading(false);
        }
    };

    if (loadingHistory) {
        return (
            <div className="chat-loading">
                <div className="spinner-large"></div>
                <p>Loading chat history...</p>
            </div>
        );
    }

    return (
        <div className="chat-interface">
            <div className="chat-header">
                <h2>📁 {repository.repo_name}</h2>
                <span className="file-count">{repository.file_count} files indexed</span>
            </div>

            <div className="chat-messages">
                {messages.length === 0 ? (
                    <div className="chat-empty">
                        <div className="empty-icon">💭</div>
                        <h3>Start a Conversation</h3>
                        <p>Ask questions about the codebase</p>
                        <div className="example-queries">
                            <p><strong>Try asking:</strong></p>
                            <ul>
                                <li>"How is authentication handled?"</li>
                                <li>"What database is used?"</li>
                                <li>"Explain the main function"</li>
                            </ul>
                        </div>
                    </div>
                ) : (
                    messages.map((message, index) => (
                        <Message key={index} message={message} />
                    ))
                )}

                {loading && (
                    <div className="message ai-message loading-message">
                        <div className="message-avatar">🤖</div>
                        <div className="message-content">
                            <div className="typing-indicator">
                                <span></span>
                                <span></span>
                                <span></span>
                            </div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            <form onSubmit={handleSubmit} className="chat-input-form">
                <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Ask a question about the code..."
                    disabled={loading}
                    className="chat-input"
                />
                <button type="submit" disabled={loading || !query.trim()} className="send-button">
                    {loading ? '⏳' : '📤'}
                </button>
            </form>
        </div>
    );
}

// Message Component
function Message({ message }) {
    const [expandedChunk, setExpandedChunk] = useState(null);

    if (message.type === 'user') {
        return (
            <div className="message user-message">
                <div className="message-avatar">👤</div>
                <div className="message-content">
                    <p>{message.text}</p>
                </div>
            </div>
        );
    }

    if (message.type === 'error') {
        return (
            <div className="message error-message">
                <div className="message-avatar">⚠️</div>
                <div className="message-content">
                    <p>{message.text}</p>
                </div>
            </div>
        );
    }

    // AI message (type === 'ai' or 'history')
    return (
        <div className="message ai-message">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
                {message.query && (
                    <div className="history-query">
                        <strong>Q:</strong> {message.query}
                    </div>
                )}
                <p>{message.text || message.answer}</p>

                {message.chunks && message.chunks.length > 0 && (
                    <div className="code-chunks">
                        <div className="chunks-header">
                            <span className="chunks-icon">📄</span>
                            <span>Retrieved Code ({message.chunks.length})</span>
                        </div>
                        {message.chunks.map((chunk, index) => (
                            <div key={index} className="code-chunk">
                                <div
                                    className="chunk-header"
                                    onClick={() => setExpandedChunk(expandedChunk === index ? null : index)}
                                >
                                    <span className="chunk-file">
                                        {chunk.file_path} (lines {chunk.start_line}-{chunk.end_line})
                                    </span>
                                    <span className="chunk-score">
                                        {(chunk.similarity_score * 100).toFixed(0)}% match
                                    </span>
                                    <span className="expand-icon">
                                        {expandedChunk === index ? '▼' : '▶'}
                                    </span>
                                </div>

                                {expandedChunk === index && (
                                    <div className="chunk-code">
                                        <Editor
                                            height="200px"
                                            language={getLanguage(chunk.file_path)}
                                            value={chunk.code}
                                            theme="vs-dark"
                                            options={{
                                                readOnly: true,
                                                minimap: { enabled: false },
                                                scrollBeyondLastLine: false,
                                                fontSize: 13,
                                            }}
                                        />
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}

// Helper function to determine language from file extension
function getLanguage(filePath) {
    const ext = filePath.split('.').pop().toLowerCase();
    const languageMap = {
        js: 'javascript',
        jsx: 'javascript',
        ts: 'typescript',
        tsx: 'typescript',
        py: 'python',
        java: 'java',
        cpp: 'cpp',
        c: 'c',
        cs: 'csharp',
        go: 'go',
        rs: 'rust',
        rb: 'ruby',
        php: 'php',
        html: 'html',
        css: 'css',
        json: 'json',
        md: 'markdown',
    };
    return languageMap[ext] || 'plaintext';
}
