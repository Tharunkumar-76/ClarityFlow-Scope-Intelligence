export function formatCurrency(amount, currency = 'USD') {
  const value = Math.round(Number(amount) || 0);
  try {
    return new Intl.NumberFormat(undefined, {
      style: 'currency',
      currency: String(currency || 'USD').toUpperCase(),
      maximumFractionDigits: 0,
    }).format(value);
  } catch {
    return `${currency} ${value.toLocaleString()}`;
  }
}

export const AMBIGUOUS_TERMS = [
  'fast', 'modern', 'seamless', 'user-friendly', 'intuitive',
  'scalable', 'clean', 'nice', 'quick', 'easy', 'asap', 'robust',
];

export function findAmbiguousTerms(text = '') {
  const lower = String(text).toLowerCase();
  return AMBIGUOUS_TERMS.filter((term) => lower.includes(term));
}
