import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
})

export async function fetchData(path, params = {}) {
  const response = await apiClient.get(path, { params })
  return response.data
}

export async function postData(path, payload) {
  const response = await apiClient.post(path, payload)
  return response.data
}

export async function patchData(path, payload) {
  const response = await apiClient.patch(path, payload)
  return response.data
}
