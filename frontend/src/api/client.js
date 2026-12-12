import axios from 'axios';

const toSnakeCase = (key) => key.replace(/[A-Z]/g, (letter) => `_${letter.toLowerCase()}`);
const toCamelCase = (key) => key.replace(/_([a-z])/g, (_, letter) => letter.toUpperCase());

function mapKeys(value, transformKey) {
  if (Array.isArray(value)) return value.map((item) => mapKeys(item, transformKey));
  if (value === null || typeof value !== 'object') return value;
  return Object.fromEntries(
    Object.entries(value).map(([key, item]) => [transformKey(key), mapKeys(item, transformKey)]),
  );
}

const apiBaseUrl =
  import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://localhost:8000' : '');
const api = axios.create({ baseURL: apiBaseUrl });

api.interceptors.request.use((config) => {
  if (config.params) config.params = mapKeys(config.params, toSnakeCase);
  if (
    config.data &&
    typeof config.data === 'object' &&
    !(typeof FormData !== 'undefined' && config.data instanceof FormData)
  ) {
    config.data = mapKeys(config.data, toSnakeCase);
  }
  return config;
});

api.interceptors.response.use(
  (response) => {
    response.data = mapKeys(response.data, toCamelCase);
    return response;
  },
  (error) => {
    error.userMessage = error.response?.data?.message || error.message || 'Request failed';
    return Promise.reject(error);
  },
);

export default api;
