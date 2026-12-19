import React from 'react';

export default function EvidenceQuote({ quote, source }) {
  if (!quote) return null;
  return (
    <blockquote className="mt-2 rounded-md border-l-2 border-teal-700 bg-zinc-50 px-3 py-2 text-xs text-zinc-600">
      <p className="italic">"{quote}"</p>
      {source && <footer className="mt-1 font-medium text-zinc-500">Source: {source}</footer>}
    </blockquote>
  );
}
