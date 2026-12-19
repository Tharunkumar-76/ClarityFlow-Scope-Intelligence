import React from 'react';

export default function DeliverablesChecklist({ items = [] }) {
  return (
    <div className="rounded-xl border border-zinc-200 bg-white p-5 space-y-2">
      <h2 className="text-sm font-semibold text-zinc-900">Handoff Deliverables</h2>
      <ul className="space-y-1.5 text-xs text-zinc-700">
        {items.map((item, idx) => (
          <li key={idx} className="flex items-center gap-2">
            <span className="text-teal-700 font-bold">✓</span>
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
