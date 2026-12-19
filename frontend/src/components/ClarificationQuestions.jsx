import React from 'react';

export default function ClarificationQuestions({ questions = [] }) {
  const copyMessage = () => {
    const body = questions.map((q, i) => `${i + 1}. ${q.question}`).join('\n');
    navigator.clipboard?.writeText(`Hi, before we finalize scope, could you clarify:\n\n${body}`);
  };

  return (
    <div className="rounded-xl border border-zinc-200 bg-white p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-zinc-900">Client Clarification Questions</h2>
        <button
          type="button"
          onClick={copyMessage}
          className="rounded-lg border border-zinc-300 px-3 py-1.5 text-xs font-medium text-zinc-800 hover:bg-zinc-50"
        >
          Copy Client Questions
        </button>
      </div>
      <ul className="list-disc pl-5 space-y-1.5 text-xs text-zinc-700">
        {questions.map((q, idx) => (
          <li key={idx}><strong>[{q.category}]</strong> {q.question}</li>
        ))}
      </ul>
    </div>
  );
}
