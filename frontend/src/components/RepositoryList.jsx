/**
 * Repository List Component
 * 
 * Displays list of repositories with status indicators
 */

import React from 'react';
import './RepositoryList.css';

export default function RepositoryList({ repositories, selectedRepo, onSelectRepo, loading }) {
    if (loading) {
        return (
            <div className="repo-list-loading">
                <div className="spinner-large"></div>
                <p>Loading repositories...</p>
            </div>
        );
    }

    if (repositories.length === 0) {
        return (
            <div className="repo-list-empty">
                <p>No repositories yet</p>
                <small>Upload your first repository to get started</small>
            </div>
        );
    }

    return (
        <div className="repo-list">
            {repositories.map((repo) => (
                <div
                    key={repo.repo_id}
                    className={`repo-item ${selectedRepo?.repo_id === repo.repo_id ? 'selected' : ''} ${repo.status !== 'ready' ? 'disabled' : ''
                        }`}
                    onClick={() => onSelectRepo(repo)}
                >
                    <div className="repo-icon">
                        {repo.status === 'ready' ? '✅' : repo.status === 'indexing' ? '⏳' : '❌'}
                    </div>

                    <div className="repo-info">
                        <div className="repo-name">{repo.repo_name}</div>
                        <div className="repo-status">
                            {repo.status === 'ready' && `${repo.file_count} files`}
                            {repo.status === 'indexing' && 'Indexing...'}
                            {repo.status === 'failed' && 'Failed'}
                        </div>
                    </div>
                </div>
            ))}
        </div>
    );
}
