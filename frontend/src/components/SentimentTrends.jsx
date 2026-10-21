import React, { useState, useEffect } from 'react';
import { TrendingUp, Loader2, AlertCircle, Info, AlertTriangle } from 'lucide-react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { getHistory, getSentiment } from '../services/api';

export default function SentimentTrends() {
  const [companyList, setCompanyList] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState('');
  const [trendData, setTrendData] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingTrend, setIsLoadingTrend] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    initCompanies();
  }, []);

  const initCompanies = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const history = await getHistory();
      if (history && history.length > 0) {
        const unique = Array.from(new Set(history.map((doc) => doc.company))).sort();
        setCompanyList(unique);
        if (unique.length > 0) {
          setSelectedCompany(unique[0]);
          loadSentiment(unique[0]);
        }
      } else {
        setCompanyList([]);
      }
    } catch (err) {
      setError(err.message || 'Could not fetch reports list from database.');
    } finally {
      setIsLoading(false);
    }
  };

  const loadSentiment = async (company) => {
    if (!company) return;
    setIsLoadingTrend(true);
    try {
      const data = await getSentiment(company);
      // Format data and sort by date ascending
      const formatted = (data || []).map((entry) => ({
        date: entry.date,
        score: Number(entry.score !== undefined ? entry.score : 0),
        sentiment: (entry.sentiment || 'neutral').toUpperCase()
      }));
      formatted.sort((a, b) => (a.date > b.date ? 1 : -1));
      setTrendData(formatted);
    } catch (err) {
      setError(err.message || 'Failed to query trends database.');
      setTrendData([]);
    } finally {
      setIsLoadingTrend(false);
    }
  };

  const handleCompanyChange = (e) => {
    const comp = e.target.value;
    setSelectedCompany(comp);
    loadSentiment(comp);
  };

  // Custom tooltip for dark theme
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const item = payload[0].payload;
      return (
        <div
          style={{
            backgroundColor: 'var(--bg-secondary)',
            border: '1px solid var(--border-color)',
            padding: '0.75rem 1rem',
            borderRadius: '8px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
            fontSize: '0.9rem'
          }}
        >
          <p style={{ color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>{label}</p>
          <p style={{ color: 'var(--accent-blue)', fontWeight: 700 }}>
            Score: {item.score.toFixed(3)}
          </p>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-primary)', textTransform: 'uppercase' }}>
            Sentiment: {item.sentiment}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <span>📈</span> Sentiment Trend Analysis
        </h1>
        <p className="page-desc">
          Visualize stock sentiment momentum over time based on historical agent assessments.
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
          <span>Loading sentiment logs...</span>
        </div>
      ) : companyList.length === 0 ? (
        <div className="alert alert-info">
          <Info size={20} />
          <span>No research history available. Run an agent execution first to seed database statistics.</span>
        </div>
      ) : (
        <>
          <div style={{ margin: '1rem 0' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              Select stock to chart sentiment trends:
            </label>
            <select
              className="select-input"
              value={selectedCompany}
              onChange={handleCompanyChange}
              disabled={isLoadingTrend}
            >
              {companyList.map((comp) => (
                <option key={comp} value={comp}>
                  {comp}
                </option>
              ))}
            </select>
          </div>

          {isLoadingTrend && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '1.5rem 0', color: 'var(--text-secondary)' }}>
              <Loader2 className="animate-spin" size={20} />
              <span>Querying historical sentiment records...</span>
            </div>
          )}

          {!isLoadingTrend && trendData.length === 0 && (
            <div className="alert alert-error">
              <AlertTriangle size={20} />
              <span>No sentiment trends logged for '{selectedCompany}'.</span>
            </div>
          )}

          {!isLoadingTrend && trendData.length > 0 && (
            <>
              <div className="chart-container">
                <div className="chart-title">Sentiment Score Trend for {selectedCompany}</div>
                <div style={{ width: '100%', height: 350 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={trendData} margin={{ top: 20, right: 30, left: 0, bottom: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
                      <XAxis
                        dataKey="date"
                        stroke="#8b949e"
                        tick={{ fill: '#8b949e', fontSize: 12 }}
                      />
                      <YAxis
                        domain={[-1.05, 1.05]}
                        stroke="#8b949e"
                        tick={{ fill: '#8b949e', fontSize: 12 }}
                        ticks={[-1.0, -0.5, 0, 0.5, 1.0]}
                      />
                      <Tooltip content={<CustomTooltip />} />
                      <Line
                        type="monotone"
                        dataKey="score"
                        stroke="#58a6ff"
                        strokeWidth={3}
                        dot={{ r: 5, fill: '#58a6ff', stroke: '#161b22', strokeWidth: 2 }}
                        activeDot={{ r: 7, fill: '#58a6ff' }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <h3>Historical Record Log</h3>
              <div className="data-table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Sentiment Score</th>
                      <th>Sentiment Label</th>
                    </tr>
                  </thead>
                  <tbody>
                    {trendData.map((row, idx) => (
                      <tr key={idx}>
                        <td>{row.date}</td>
                        <td style={{ fontWeight: 600 }}>{row.score.toFixed(3)}</td>
                        <td>
                          <span className={`sentiment-badge ${row.sentiment.toLowerCase()}`}>
                            {row.sentiment}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
}
