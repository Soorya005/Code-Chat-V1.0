/**
 * Dashboard Page Component
 * 
 * Main application interface with repository management and chat
 */

import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { repositoryAPI, queryAPI } from '../services/api';
import RepositoryList from '../components/RepositoryList';
import ChatInterface from '../components/ChatInterface';
import './Dashboard.css';

export default function Dashboard() {
    const { user, logout } = useAuth();
    const [repositories, setRepositories] = useState([]);
    const [selectedRepo, setSelectedRepo] = useState(null);
    const [loading, setLoading] = useState(true);
    const [showUploadForm, setShowUploadForm] = useState(false);

    useEffect(() => {
        loadRepositories();
        // Poll for repository status every 10 seconds
        const interval = setInterval(loadRepositories, 10000);
        return () => clearInterval(interval);
    }, []);

    const loadRepositories = async () => {
        try {
            const response = await repositoryAPI.list();
            setRepositories(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading repositories:', error);
            setLoading(false);
        }
    };

    const handleRepoSelect = (repo) => {
        if (repo.status === 'ready') {
            setSelectedRepo(repo);
        }
    };

    return (
        <div className="dashboard">
            {/* Header */}
            <header className="dashboard-header">
                <div className="header-left">
                    <div className="logo">
                        <span className="logo-icon">💬</span>
                        <span className="logo-text">CodeChat</span>
                    </div>
                </div>

                <div className="header-right">
                    <span className="user-name">👤 {user?.username}</span>
                    <button onClick={logout} className="logout-button">
                        Logout
                    </button>
                </div>
            </header>

            {/* Main Content */}
            <div className="dashboard-content">
                {/* Sidebar - Repository List */}
                <aside className="sidebar">
                    <div className="sidebar-header">
                        <h2>Repositories</h2>
                        <button
                            onClick={() => setShowUploadForm(true)}
                            className="add-repo-button"
                        >
                            + Add
                        </button>
                    </div>

                    <RepositoryList
                        repositories={repositories}
                        selectedRepo={selectedRepo}
                        onSelectRepo={handleRepoSelect}
                        loading={loading}
                    />
                </aside>

                {/* Main Area - Chat Interface */}
                <main className="main-area">
                    {selectedRepo ? (
                        <ChatInterface repository={selectedRepo} />
                    ) : (
                        <div className="empty-state">
                            <div className="empty-icon">📂</div>
                            <h2>No Repository Selected</h2>
                            <p>
                                {repositories.length === 0
                                    ? 'Upload a GitHub repository to get started'
                                    : 'Select a repository from the sidebar to start asking questions'}
                            </p>
                            {repositories.length === 0 && (
                                <button
                                    onClick={() => setShowUploadForm(true)}
                                    className="primary-button"
                                >
                                    Upload Repository
                                </button>
                            )}
                        </div>
                    )}
                </main>
            </div>

            {/* Upload Form Modal */}
            {showUploadForm && (
                <UploadModal
                    onClose={() => setShowUploadForm(false)}
                    onSuccess={() => {
                        setShowUploadForm(false);
                        loadRepositories();
                    }}
                />
            )}
        </div>
    );
}

// Upload Modal Component
function UploadModal({ onClose, onSuccess }) {
    const [repoUrl, setRepoUrl] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await repositoryAPI.ingest(repoUrl);
            onSuccess();
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to upload repository');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>Upload Repository</h2>
                    <button onClick={onClose} className="close-button">×</button>
                </div>

                <form onSubmit={handleSubmit} className="modal-form">
                    {error && (
                        <div className="error-message">
                            <span className="error-icon">⚠️</span>
                            {error}
                        </div>
                    )}

                    <div className="form-group">
                        <label htmlFor="repoUrl">GitHub Repository URL</label>
                        <input
                            id="repoUrl"
                            type="url"
                            value={repoUrl}
                            onChange={(e) => setRepoUrl(e.target.value)}
                            placeholder="https://github.com/username/repository"
                            required
                            autoFocus
                        />
                        <small className="form-hint">
                            Max 200MB, 2000 files. Indexing takes 5-15 minutes.
                        </small>
                    </div>

                    <div className="modal-actions">
                        <button
                            type="button"
                            onClick={onClose}
                            className="secondary-button"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            className="primary-button"
                            disabled={loading}
                        >
                            {loading ? (
                                <>
                                    <span className="spinner"></span>
                                    Uploading...
                                </>
                            ) : (
                                'Upload'
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
