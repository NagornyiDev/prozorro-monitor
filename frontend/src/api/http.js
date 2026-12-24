import axios from 'axios'

export const http = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})

// Автоматичне додавання JWT-токена до захищених запитів
http.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

http.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem('token')
        }
        return Promise.reject(error)
    }
)