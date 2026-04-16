import React, { useState } from 'react';
import { Vault, LogOut, FileSearch, UploadCloud, ShieldAlert, Search, FileText, CheckCircle } from 'lucide-react';
import api from '../api';

export default function Dashboard({ onLogout }) {
  const [activeView, setActiveView] = useState('search');

  // Search State
  const [query, setQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);

  // Upload State
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [company, setCompany] = useState('');
  const [docType, setDocType] = useState('Financial Report');
  const [uploadStatus, setUploadStatus] = useState('');
  const [isUploading, setIsUploading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    
    setIsSearching(true);
    try {
      const res = await api.post('/rag/search', { query, top_k: 5 });
      setSearchResults(res.data.results || []);
    } catch (err) {
      console.error(err);
      alert("Error reaching Semantic AI node. Check if backend is alive.");
    } finally {
      setIsSearching(false);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;

    setIsUploading(true);
    setUploadStatus('');

    const formData = new FormData();
    formData.append('title', title);
    formData.append('company_name', company);
    formData.append('document_type', docType);
    formData.append('file', file);

    try {
      await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setUploadStatus('Document safely ingested into Vector Matrix!');
      setFile(null);
      setTitle('');
      setCompany('');
    } catch (err) {
      console.error(err);
      setUploadStatus('Upload failed. Note: You must be an ADMIN or ANALYST to upload.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="dashboard-layout">
      {/* Sidebar Core */}
      <div className="sidebar auth-card" style={{border: 'none', borderRadius: 0, borderRight: '1px solid var(--border-light)', display: 'flex', flexDirection: 'column', padding: '1.5rem'}}>
        <div className="sidebar-logo" style={{ marginTop: '0.5rem', marginBottom: '3rem' }}>
          <Vault color="var(--accent-color)" size={28} />
          <span style={{ fontSize: '1.5rem' }}>Finance<span style={{ fontWeight: 300 }}>AI</span></span>
        </div>

        <div className="sidebar-nav">
          <button 
            className={`nav-item ${activeView === 'search' ? 'active' : ''}`}
            onClick={() => setActiveView('search')}
          >
            <FileSearch size={20} />
            <span>Semantic Matrix</span>
          </button>
          
          <button 
            className={`nav-item ${activeView === 'upload' ? 'active' : ''}`}
            onClick={() => setActiveView('upload')}
          >
            <UploadCloud size={20} />
            <span>Ingestion Pipeline</span>
          </button>
          
          <button className={`nav-item ${activeView === 'admin' ? 'active' : ''}`}>
            <ShieldAlert size={20} />
            <span>Admin Nodes (RBAC)</span>
          </button>
        </div>

        <button className="nav-item" onClick={onLogout} style={{ marginTop: 'auto', color: 'var(--danger)' }}>
          <LogOut size={20} />
          <span>Sever Connection</span>
        </button>
      </div>

      {/* Main Execution Sandbox */}
      <div className="main-content">
        {activeView === 'search' && (
          <div>
            <h1 style={{ fontSize: '2.5rem', fontWeight: 600, letterSpacing: '-0.025em', marginBottom: '1rem' }}>
              Semantic Search Matrix
            </h1>
            <p style={{ color: 'var(--text-dim)', marginBottom: '3rem', fontSize: '1.1rem' }}>
              Query the embedded enterprise knowledge base. The Cross-Encoder reranker will isolate precision responses natively.
            </p>

            <form onSubmit={handleSearch} style={{ position: 'relative', marginBottom: '3rem' }}>
              <input 
                type="text" 
                placeholder="Ask something like 'What was Tesla's Q3 revenue?'..."
                style={{ width: '100%', padding: '1.25rem 1.25rem 1.25rem 3.5rem', fontSize: '1.1rem', borderRadius: '12px' }}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <Search size={24} style={{ position: 'absolute', top: '20px', left: '16px', color: 'var(--text-dim)'}} />
              <button 
                type="submit" 
                className="btn-primary" 
                style={{ position: 'absolute', top: '8px', right: '8px', width: 'auto', padding: '0.75rem 1.5rem', borderRadius: '8px' }}
              >
                {isSearching ? 'Executing Search...' : 'Execute Vector Search'}
              </button>
            </form>

            <div style={{ display: 'grid', gap: '1.5rem' }}>
              {searchResults.length === 0 && !isSearching && query && (
                <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-dim)' }}>
                  No contextual vectors found mapping to this query string.
                </div>
              )}
              
              {searchResults.map((result, idx) => (
                <div key={idx} className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                      <FileText size={18} color="var(--accent-color)" />
                      <span style={{ fontWeight: 600 }}>{result.company_name || 'Classified Origin'} - Page {result.page_number || '?'}</span>
                    </div>
                    <div style={{ background: 'var(--bg-core)', padding: '0.25rem 0.75rem', borderRadius: '20px', fontSize: '0.85rem', color: 'var(--accent-color)', fontWeight: 600 }}>
                      Match Score: {(result.score * 100).toFixed(2)}%
                    </div>
                  </div>
                  <p style={{ color: 'var(--text-primary)', lineHeight: 1.6, fontSize: '0.95rem' }}>
                    "{result.text}"
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeView === 'upload' && (
          <div style={{ maxWidth: '600px' }}>
            <h1 style={{ fontSize: '2.5rem', fontWeight: 600, letterSpacing: '-0.025em', marginBottom: '1rem' }}>
              Vector Ingestion Pipeline
            </h1>
            <p style={{ color: 'var(--text-dim)', marginBottom: '3rem', fontSize: '1.1rem' }}>
              Upload corporate PDF shards globally into Qdrant index bounds.
            </p>

            <div className="glass-panel" style={{ padding: '2rem' }}>
              <form onSubmit={handleUpload} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>Document Alias</label>
                  <input type="text" value={title} onChange={e => setTitle(e.target.value)} required placeholder="Q3 Financial Filing" />
                </div>
                
                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>Corporate Entity (Filter)</label>
                  <input type="text" value={company} onChange={e => setCompany(e.target.value)} required placeholder="e.g. Tesla, Inc." />
                </div>

                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>Document Classification</label>
                  <select 
                    value={docType} 
                    onChange={e => setDocType(e.target.value)}
                    style={{ background: 'var(--bg-core)', border: '1px solid var(--border-light)', color: 'white', padding: '0.75rem 1rem', borderRadius: '8px', cursor: 'pointer', outline: 'none' }}
                  >
                    <option>Financial Report</option>
                    <option>Quarterly Analysis</option>
                    <option>Market Audit</option>
                  </select>
                </div>

                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>PDF Binary File</label>
                  <input 
                    type="file" 
                    accept="application/pdf"
                    onChange={e => setFile(e.target.files[0])} 
                    style={{ padding: '1rem', background: 'rgba(0,0,0,0.2)', cursor: 'pointer' }}
                    required
                  />
                </div>

                <button type="submit" className="btn-primary" disabled={isUploading} style={{ padding: '1rem', fontSize: '1.1rem', marginTop: '1rem' }}>
                   {isUploading ? 'Encoding Vectors (Wait)...' : 'Commence Ingestion'}
                </button>
              </form>

              {uploadStatus && (
                <div style={{ marginTop: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: uploadStatus.includes('failed') ? 'var(--danger)' : '#10b981', background: 'var(--bg-core)', padding: '1rem', borderRadius: '8px' }}>
                  {uploadStatus.includes('failed') ? <ShieldAlert size={20} /> : <CheckCircle size={20} />}
                  <span style={{ fontWeight: 500 }}>{uploadStatus}</span>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
