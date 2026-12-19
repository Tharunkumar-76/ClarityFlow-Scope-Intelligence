import React from 'react';

export default function BriefEditor({ brief, onChange }) {
  return (
    <div className="rounded-xl border border-zinc-200 bg-white p-5 space-y-2">
      <h2 className="text-sm font-semibold text-zinc-900">Project Scope Brief</h2>
      <textarea
        rows={6}
        value={brief || ''}
        onChange={(e) => onChange?.(e.target.value)}
        className="w-full rounded-lg border border-zinc-300 p-3 text-sm"
      />
    </div>
  );
}
