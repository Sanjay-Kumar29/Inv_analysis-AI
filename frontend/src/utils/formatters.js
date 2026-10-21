/**
 * Formats large market cap numbers to human-readable strings ($T, $B, $M)
 * Matches Streamlit app.py format_market_cap()
 */
export function formatMarketCap(number) {
  if (number === null || number === undefined || number === '') return 'N/A';
  const num = Number(number);
  if (isNaN(num)) return String(number);

  if (num >= 1e12) {
    return `$${(num / 1e12).toFixed(2)}T`;
  } else if (num >= 1e9) {
    return `$${(num / 1e9).toFixed(2)}B`;
  } else if (num >= 1e6) {
    return `$${(num / 1e6).toFixed(2)}M`;
  } else {
    return `$${num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }
}

/**
 * Formats stock price with currency
 */
export function formatPrice(price, currency = 'USD') {
  if (price === null || price === undefined || price === '') return 'N/A';
  const num = Number(price);
  if (isNaN(num)) return 'N/A';
  return `${num.toFixed(2)} ${currency}`;
}

/**
 * Formats ratios (e.g. PE ratio) to 2 decimals
 */
export function formatRatio(val) {
  if (val === null || val === undefined || val === '') return 'N/A';
  const num = Number(val);
  if (isNaN(num)) return 'N/A';
  return num.toFixed(2);
}
