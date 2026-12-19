import React from 'react';

export default function Home({ onOpenProject }) {
  return (
    <div className="mx-auto max-w-4xl p-8 space-y-6">
      <h1 className="text-2xl font-bold text-zinc-900">ClarityFlow Workspace</h1>
      <p className="text-sm text-zinc-600">
        Open <code>frontend/index.html</code> directly in any browser for the full standalone interactive app, or run the React + FastAPI stack.
      </p>
      <button
        type="button"
        onClick={() => onOpenProject({ name: 'New Client Project', clientName: 'Client' })}
        className="rounded-lg bg-zinc-900 px-5 py-2.5 text-sm font-semibold text-white"
      >
        Open Workspace
      </button>
    </div>
  );
}
