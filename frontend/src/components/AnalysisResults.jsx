import React from 'react';
import RequirementCard from './RequirementCard.jsx';

export default function AnalysisResults({ requirements = [], onMakeMeasurable }) {
  return (
    <div className="space-y-3">
      <h2 className="text-sm font-semibold text-zinc-900">Extracted Requirements ({requirements.length})</h2>
      <div className="grid gap-3">
        {requirements.map((req) => (
          <RequirementCard key={req.code} requirement={req} onMakeMeasurable={onMakeMeasurable} />
        ))}
      </div>
    </div>
  );
}
