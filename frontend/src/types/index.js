/**
 * JSDoc type definitions adhering to the API contract.
 *
 * @typedef {Object} ScanResult
 * @property {'legitimate'|'phishing'} label
 * @property {number} score
 * @property {'low'|'medium'|'high'} level
 * @property {string[]} reasons
 * @property {string[]} [extracted_urls]
 * @property {boolean} [is_mock]
 */
export const RiskLevels = {
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high',
};
