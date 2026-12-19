import React, { useState } from 'react';

export default function RequestInput({ onSubmit, loading }) {
  const [text, setText] = useState('');
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (text.trim()) onSubmit(text.trim());
      }}
      className="rounded-xl border border-zinc-200 bg-white p-5 space-y-3"
    >
      <label className="block text-sm font-semibold text-zinc-900">Client Request / Document Text</label>
      <textarea
        rows={6}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste client brief, email, or extracted PDF/DOCX content..."
        className="w-full rounded-lg border border-zinc-300 p-3 text-sm focus:border-teal-700 focus:outline-none"
      />
      <button
        type="submit"
        disabled={loading}
        className="rounded-lg bg-zinc-900 px-5 py-2.5 text-sm font-semibold text-white hover:bg-zinc-800 disabled:opacity-50"
      >
        {loading ? 'Analyzing...' : 'Run Requirements Analysis'}
      </button>
    </form>
  );
}
