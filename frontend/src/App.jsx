import React, { useState } from 'react';
import Navbar from './components/Navbar';
import ResearchTerminal from './components/ResearchTerminal';
import HistoryDatabase from './components/HistoryDatabase';
import SentimentTrends from './components/SentimentTrends';

export default function App() {
  const [activeTab, setActiveTab] = useState('research');
  const [latestReport, setLatestReport] = useState(null);

  return (
    <div className="app-container">
      <Navbar activeTab={activeTab} onSelectTab={setActiveTab} />
      <main className="main-content">
        {activeTab === 'research' && (
          <ResearchTerminal
            latestReport={latestReport}
            setLatestReport={setLatestReport}
          />
        )}
        {activeTab === 'history' && <HistoryDatabase />}
        {activeTab === 'sentiment' && <SentimentTrends />}
      </main>
    </div>
  );
}
