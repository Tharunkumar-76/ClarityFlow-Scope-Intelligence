import { useState } from 'react';
import { analyzeClientRequest } from '../services/api.js';

export function useAnalysis() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  async function runAnalysis(payload) {
    setLoading(true);
    setError(null);
    try {
      const data = await analyzeClientRequest(payload);
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }

  return { loading, result, error, runAnalysis };
}
