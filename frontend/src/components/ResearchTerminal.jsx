import React, { useState } from 'react';
import { Search, Loader2, AlertCircle, CheckCircle2 } from 'lucide-react';
import { triggerResearchStream } from '../services/api';
import MarketOverview from './MarketOverview';
import MarkdownReport from './MarkdownReport';

export default function ResearchTerminal({ latestReport, setLatestReport }) {
  const [query, setQuery] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState('');
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleGenerate = async (e) => {
    e?.preventDefault();
    if (!query.trim()) {
      setError('Please enter a valid company name or stock ticker.');
      return;
    }

    setError(null);
    setSuccess(false);
    setIsRunning(true);
    setProgress(5);
    setStatusMessage('Initializing Research Pipeline...');

    try {
      await triggerResearchStream(query, (event) => {
        const step = event.step;
        const message = event.message;
        const data = event.data;

        if (step === 'research_started') {
          setProgress(10);
          setStatusMessage(`🤖 Research Agent: ${message}`);
        } else if (step === 'analysis_started') {
          setProgress(35);
          setStatusMessage(`📊 Analysis Agent: ${message}`);
        } else if (step === 'factcheck_started') {
          setProgress(65);
          setStatusMessage(`🛡️ Fact-Check Agent: ${message}`);
        } else if (step === 'report_started') {
          setProgress(85);
          setStatusMessage(`✍️ Report Agent: ${message}`);
        } else if (step === 'completed') {
          setProgress(100);
          setSuccess(true);
          setStatusMessage('🎉 Research process completed!');
          if (data) {
            setLatestReport(data);
          }
        } else if (step === 'failed') {
          setProgress(0);
          setError(`Execution Failed: ${message}`);
        }
      });
    } catch (err) {
      setError(err.message || 'Could not connect to backend API. Check if the server is running.');
      setProgress(0);
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <span>🔍</span> Stock Research Hub
        </h1>
        <p className="page-desc">
          Enter a company name or ticker to command our multi-agent pipeline to crawl news, extract financial data, audit findings, and write an investment thesis.
        </p>
      </div>

      <hr />

      <form onSubmit={handleGenerate} className="input-group">
        <input
          type="text"
          className="text-input"
          placeholder="e.g., Apple, Tesla, MSFT, NVIDIA"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          disabled={isRunning}
        />
        <button type="submit" className="primary-btn" disabled={isRunning}>
          {isRunning ? (
            <>
              <Loader2 className="animate-spin" size={18} />
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <Search size={18} />
              <span>Generate Report</span>
            </>
          )}
        </button>
      </form>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={20} />
          <span>{error}</span>
        </div>
      )}

      {isRunning && (
        <div className="progress-container">
          <div className="progress-track">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <div className="agent-status-box">
            <Loader2 className="animate-spin" size={18} color="var(--accent-blue)" />
            <span><b>Pipeline Active:</b> {statusMessage}</span>
          </div>
        </div>
      )}

      {success && !isRunning && (
        <div className="alert alert-success">
          <CheckCircle2 size={20} />
          <span>{statusMessage}</span>
        </div>
      )}

      {latestReport && (
        <>
          <MarketOverview report={latestReport} />
          <MarkdownReport markdown={latestReport.report_markdown} />
        </>
      )}
    </div>
  );
}
