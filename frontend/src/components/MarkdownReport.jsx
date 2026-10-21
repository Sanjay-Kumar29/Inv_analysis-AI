import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export default function MarkdownReport({ markdown }) {
  if (!markdown) {
    return (
      <div className="markdown-body">
        <p style={{ color: 'var(--text-secondary)' }}>No report text compiled.</p>
      </div>
    );
  }

  return (
    <div className="markdown-body">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>
        {markdown}
      </ReactMarkdown>
    </div>
  );
}
