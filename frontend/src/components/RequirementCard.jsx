import React from 'react';
import EvidenceQuote from './EvidenceQuote.jsx';
import { findAmbiguousTerms } from '../utils/formatters.js';

export default function RequirementCard({ requirement, onMakeMeasurable }) {
  const vague = findAmbiguousTerms(requirement.description);
  return (
    <div className="rounded-xl border border-zinc-200 bg-white p-4">
      <div className="flex items-center justify-between gap-2">
        <span className="font-mono text-xs font-semibold text-teal-700">{requirement.code}</span>
        <span className="rounded-full bg-zinc-100 px-2.5 py-0.5 text-xs font-medium text-zinc-700">
          {requirement.status}
        </span>
      </div>
      <h3 className="mt-1 text-sm font-semibold text-zinc-900">{requirement.title}</h3>
      <p className="mt-1 text-xs text-zinc-600">{requirement.description}</p>
      {vague.length > 0 && onMakeMeasurable && (
        <button
          type="button"
          onClick={() => onMakeMeasurable(requirement.code)}
          className="mt-2 rounded-md border border-amber-300 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-900 hover:bg-amber-100"
        >
          Make Measurable ({vague.join(', ')})
        </button>
      )}
      <EvidenceQuote quote={requirement.evidence_quote} source={requirement.source} />
    </div>
  );
}
