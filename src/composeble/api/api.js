import axios from "axios";

export const API_BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000/api').replace(/\/+$/, '');

const api = axios.create({ baseURL: API_BASE });

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers = config.headers || {};
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

const unwrapList = (res) => (Array.isArray(res?.data) ? res.data : (res?.data?.data ?? []));

export const mapRegisterPayload = (raw = {}) => ({
    first_name: raw.name ?? raw.first_name,
    last_name: raw.surname ?? raw.last_name,
    patronymic: raw.patronymic ?? null,
    birth_date: raw.date_of_birth ?? raw.birth_date ?? null,
    country: raw.country ?? null,
    phone: raw.telephone_number ?? raw.phone ?? null,
    email: raw.email,
    passport_series: raw.passport_series ?? null,
    passport_number: raw.passport_number ?? null,
    password: raw.password,
});

export const normalizeUser = (u) => {
    if (!u) return null;
    return {
        ...u,
        name: u.first_name,
        surname: u.last_name,
        date_of_birth: u.birth_date,
        telephone_number: u.phone,
    };
};

export const registerRequest = async (rawUserData) => {
    const res = await api.post('/auth/register', mapRegisterPayload(rawUserData));
    return res.data;
};

export const loginRequest = async (credentials) => {
    const res = await api.post('/auth/login', credentials);
    return res.data;
};

export const fetchMe = async () => {
    const res = await api.get('/auth/me');
    return res.data;
};

export const logoutRequest = async () => {
    localStorage.removeItem('token');
};

export const fetchTours = async (params = {}) => {
    const res = await api.get('/tours', { params });
    return unwrapList(res);
};

export const fetchTourById = async (id) => {
    const res = await api.get(`/tours/${id}`);
    return res.data;
};

export const createTour = async (tour) => {
    const res = await api.post('/tours', tour);
    return res.data;
};

export const updateTour = async (id, tour) => {
    const res = await api.put(`/tours/${id}`, tour);
    return res.data;
};

export const deleteTour = async (id) => {
    const res = await api.delete(`/tours/${id}`);
    return res.data;
};

export const createBooking = async (payload) => {
    const res = await api.post('/bookings', payload);
    return res.data;
};

export const fetchMyBookings = async () => {
    const res = await api.get('/bookings/my');
    return unwrapList(res);
};

export const fetchAllBookings = async () => {
    const res = await api.get('/bookings');
    return unwrapList(res);
};

export const updateBookingStatus = async (id, status) => {
    const res = await api.patch(`/bookings/${id}/status`, { status });
    return res.data;
};

export const deleteBooking = async (id) => {
    const res = await api.delete(`/bookings/${id}`);
    return res.data;
};

export const aiRecommend = async (quiz) => {
    const res = await api.post('/ai/recommend', quiz);
    return res.data;
};

export default api;