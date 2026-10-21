import React from 'react';
import { formatMarketCap, formatPrice, formatRatio } from '../utils/formatters';

export default function MarketOverview({ report }) {
  if (!report) return null;

  const stock = report.stock_data || {};
  const ticker = (report.ticker || stock.ticker || '').toUpperCase();
  const company = report.company || report.company_name || stock.company_name || '';
  const date = report.date || new Date().toISOString().split('T')[0];

  const currentPrice = stock.current_price;
  const currency = stock.currency || 'USD';
  const peRatio = stock.pe_ratio;
  const marketCap = stock.market_cap;
  const high = stock.fifty_two_week_high;
  const low = stock.fifty_two_week_low;

  const sentimentScore = report.sentiment_score !== undefined ? Number(report.sentiment_score) : 0.0;
  const sentimentLabel = (report.sentiment_label || 'neutral').toLowerCase();

  // Calculate percentage position for 52-week range marker
  let rangePercent = 50;
  if (currentPrice && high && low && high > low) {
    rangePercent = Math.min(100, Math.max(0, ((currentPrice - low) / (high - low)) * 100));
  }

  return (
    <div style={{ marginTop: '1.5rem' }}>
      <h3>Market Summary Overview</h3>
      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-label">Stock Ticker</div>
          <div className="metric-value" style={{ fontSize: '1.25rem' }}>
            {company} ({ticker})
          </div>
          <div className="metric-delta">As of {date}</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Current Price</div>
          <div className="metric-value">{formatPrice(currentPrice, currency)}</div>
          <div className="metric-delta">Real-time Yahoo Finance</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">P/E Ratio</div>
          <div className="metric-value">{formatRatio(peRatio)}</div>
          <div className="metric-delta">Price to Earnings</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Market Capitalization</div>
          <div className="metric-value">{formatMarketCap(marketCap)}</div>
          <div className="metric-delta">Total Valuation</div>
        </div>
      </div>

      {currentPrice && high && low && (
        <div className="range-visualizer">
          <span><strong>52-Week Low:</strong> {low.toFixed(2)} {currency}</span>
          <div className="range-track-container" title={`Current: ${currentPrice.toFixed(2)} ${currency}`}>
            <div className="range-marker" style={{ left: `${rangePercent}%` }} />
          </div>
          <span><strong>52-Week High:</strong> {high.toFixed(2)} {currency}</span>
          <span style={{ color: 'var(--accent-blue)', fontWeight: 600, marginLeft: '0.5rem' }}>
            (Current: {currentPrice.toFixed(2)})
          </span>
        </div>
      )}

      <hr />

      <div className="sentiment-badge-container">
        <h4>Sentiment Context:</h4>
        <span className={`sentiment-badge ${sentimentLabel}`}>
          {sentimentLabel.toUpperCase()} ({sentimentScore.toFixed(3)})
        </span>
      </div>
    </div>
  );
}
