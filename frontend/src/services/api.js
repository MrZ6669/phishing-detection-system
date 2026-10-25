/**
 * API client communicating strictly with the Laravel Backend Gateway.
 * Direct communication with FastAPI is strictly prohibited.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export const scanEmail = async ({ subject, body, sender }) => {
  const response = await fetch(`${API_BASE_URL}/predict/email`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify({ subject, body, sender })
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.message || `Server returned error status ${response.status}`);
  }

  return response.json();
};

export const scanUrl = async (url) => {
  const response = await fetch(`${API_BASE_URL}/predict/url`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify({ url })
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.message || `Server returned error status ${response.status}`);
  }

  return response.json();
};

export const checkHealth = async () => {
  const response = await fetch(`${API_BASE_URL}/health`);
  return response.json();
};
