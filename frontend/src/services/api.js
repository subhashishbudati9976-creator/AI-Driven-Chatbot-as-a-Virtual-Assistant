import axios from 'axios';

// Base API instance with default timeout and header defaults
const API = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout for LLM responses
});

/**
 * Fetch health status of the backend API and database connection.
 */
export const checkHealth = async () => {
  const response = await API.get('/health');
  return response.data;
};

/**
 * Create a new chat session.
 * @param {string} title Optional title for the new session
 */
export const createSession = async (title = "New Conversation") => {
  const response = await API.post('/sessions', { title });
  return response.data;
};

/**
 * Fetch list of all chat sessions.
 */
export const fetchSessions = async () => {
  const response = await API.get('/sessions');
  return response.data;
};

/**
 * Fetch details and message history for a specific session ID.
 * @param {string} sessionId
 */
export const fetchSessionDetails = async (sessionId) => {
  const response = await API.get(`/sessions/${sessionId}`);
  return response.data;
};

/**
 * Delete a session and its message history.
 * @param {string} sessionId
 */
export const deleteSession = async (sessionId) => {
  const response = await API.delete(`/sessions/${sessionId}`);
  return response.data;
};

/**
 * Send a user message to the virtual assistant.
 * @param {string} content Message text
 * @param {string|null} sessionId Session ID or null
 */
export const sendChatMessage = async (content, sessionId = null) => {
  const response = await API.post('/chat', {
    content,
    session_id: sessionId,
  });
  return response.data;
};

export default API;
