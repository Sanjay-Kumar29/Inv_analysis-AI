import React, { useState, useEffect } from 'react';
import { ScrollText, Loader2, AlertCircle, Info } from 'lucide-react';
import { getHistory, getReport } from '../services/api';
import { formatPrice, formatRatio } from '../utils/formatters';
import MarkdownReport from './MarkdownReport';

export default function HistoryDatabase() {
  const [historyList, setHistoryList] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const [selectedCompany, setSelectedCompany] = useState('');
  const [loadedReport, setLoadedReport] = useState(null);
  const [isLoadingReport, setIsLoadingReport] = useState(false);
  const [reportError, setReportError] = useState(null);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getHistory();
      setHistoryList(data || []);
      if (data && data.length > 0) {
        // Auto-select the first company
        const firstCompany = data[0].company;
        setSelectedCompany(firstCompany);
        loadCompanyReport(firstCompany);
      }
    } catch (err) {
      setError(err.message || 'Failed to retrieve report history from database.');
    } finally {
      setIsLoading(false);
    }
  };

  const loadCompanyReport = async (company) => {
    if (!company) return;
    setIsLoadingReport(true);
    setReportError(null);
    try {
      const report = await getReport(company);
      setLoadedReport(report);
    } catch (err) {
      setReportError(err.message || 'Report could not be retrieved.');
      setLoadedReport(null);
    } finally {
      setIsLoadingReport(false);
    }
  };

  const handleCompanyChange = (e) => {
    const comp = e.target.value;
    setSelectedCompany(comp);
    loadCompanyReport(comp);
  };

  // Extract unique sorted companies
  const companyOptions = Array.from(new Set(historyList.map((item) => item.company))).sort();

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <span>📜</span> Research History Archive
        </h1>
        <p className="page-desc">
          Browse previously compiled research reports stored in the database.
        </p>
      </div>

      <hr />

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={20} />
          <span>{error}</span>
        </div>
      )}

      {isLoading ? (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '2rem 0', color: 'var(--text-secondary)' }}>
          <Loader2 className="animate-spin" size={22} />
          <span>Loading historical reports from database...</span>
        </div>
      ) : historyList.length === 0 ? (
        <div className="alert alert-info">
          <Info size={20} />
          <span>No reports found in database archive. Go to the Research page to run your first analysis!</span>
        </div>
      ) : (
        <>
          <h3>Past Reports Index</h3>
          <div className="data-table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Ticker</th>
                  <th>Analysis Date</th>
                  <th>Sentiment Score</th>
                  <th>Last Price</th>
                </tr>
              </thead>
              <tbody>
                {historyList.map((doc, idx) => {
                  const stock = doc.stock_data || {};
                  const price = stock.current_price;
                  const currency = stock.currency || 'USD';
                  const score = Number(doc.sentiment_score !== undefined ? doc.sentiment_score : 0).toFixed(2);

                  return (
                    <tr
                      key={doc._id || idx}
                      onClick={() => {
                        setSelectedCompany(doc.company);
                        loadCompanyReport(doc.company);
                      }}
                      style={{ cursor: 'pointer' }}
                      title="Click to view report"
                    >
                      <td style={{ fontWeight: 600, color: 'var(--accent-blue)' }}>{doc.company}</td>
                      <td>{stock.ticker || 'N/A'}</td>
                      <td>{doc.date || 'N/A'}</td>
                      <td>{score}</td>
                      <td>{price ? formatPrice(price, currency) : 'N/A'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <hr />

          <h3>Load Full Historical Report</h3>
          <div style={{ margin: '1rem 0' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              Select a company report to load:
            </label>
            <select
              className="select-input"
              value={selectedCompany}
              onChange={handleCompanyChange}
              disabled={isLoadingReport}
            >
              {companyOptions.map((comp) => (
                <option key={comp} value={comp}>
                  {comp}
                </option>
              ))}
            </select>
          </div>

          {isLoadingReport && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '1.5rem 0', color: 'var(--text-secondary)' }}>
              <Loader2 className="animate-spin" size={20} />
              <span>Fetching report from database...</span>
            </div>
          )}

          {reportError && (
            <div className="alert alert-error">
              <AlertCircle size={20} />
              <span>{reportError}</span>
            </div>
          )}

          {loadedReport && !isLoadingReport && (
            <div style={{ marginTop: '1.5rem' }}>
              <h2>
                {loadedReport.company} ({loadedReport.stock_data?.ticker?.toUpperCase() || ''})
              </h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>
                Analysis compiled on: {loadedReport.date}
              </p>

              <div className="metrics-grid">
                <div className="metric-card">
                  <div className="metric-label">Database Score</div>
                  <div className="metric-value">
                    {Number(loadedReport.sentiment_score || 0).toFixed(2)}
                  </div>
                </div>

                <div className="metric-card">
                  <div className="metric-label">Saved Market Price</div>
                  <div className="metric-value">
                    {loadedReport.stock_data?.current_price
                      ? formatPrice(loadedReport.stock_data.current_price, loadedReport.stock_data.currency)
                      : 'N/A'}
                  </div>
                </div>

                <div className="metric-card">
                  <div className="metric-label">Database P/E Ratio</div>
                  <div className="metric-value">
                    {formatRatio(loadedReport.stock_data?.pe_ratio)}
                  </div>
                </div>
              </div>

              <hr />

              <MarkdownReport markdown={loadedReport.report_markdown} />
            </div>
          )}
        </>
      )}
    </div>
  );
}
