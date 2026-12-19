import React from 'react';
import RequestInput from '../components/RequestInput.jsx';
import AnalysisResults from '../components/AnalysisResults.jsx';
import ClarificationQuestions from '../components/ClarificationQuestions.jsx';
import { useAnalysis } from '../hooks/useAnalysis.js';

export default function Workspace({ project, onBack }) {
  const { loading, result, runAnalysis } = useAnalysis();
  return (
    <div className="mx-auto max-w-5xl p-6 space-y-6">
      <button type="button" onClick={onBack} className="text-xs font-medium text-zinc-500 hover:text-zinc-900">
        ← Back to Dashboard
      </button>
      <h1 className="text-xl font-bold text-zinc-900">{project.name}</h1>
      <RequestInput
        loading={loading}
        onSubmit={(rawText) => runAnalysis({ projectName: project.name, clientName: project.clientName, rawText })}
      />
      {result && (
        <>
          <AnalysisResults requirements={result.requirements} />
          <ClarificationQuestions questions={result.clarification_questions} />
        </>
      )}
    </div>
  );
}
