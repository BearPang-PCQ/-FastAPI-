/**
 * API调用模块
 * 封装所有与后端API的交互
 */

class LibraryAPI {
    constructor() {
        this.baseURL = 'http://localhost:8000';
        this.token = localStorage.getItem('token');
    }

    // 设置认证令牌
    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    // 清除令牌
    clearToken() {
        this.token = null;
        localStorage.removeItem('token');
    }

    // 获取请求头
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        return headers;
    }

    // 通用请求方法
    async request(url, options = {}) {
        try {
            const response = await fetch(`${this.baseURL}${url}`, {
                headers: this.getHeaders(),
                ...options
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const err = new Error(errorData.detail || `HTTP ${response.status}`);
                err.status = response.status;
                err.data = errorData;
                throw err;
            }

            return await response.json();
        } catch (error) {
            console.error('API请求失败:', error);
            throw error;
        }
    }

    // 用户认证相关
    async login(username, password) {
        const data = await this.request('/api/users/login', {
            method: 'POST',
            body: JSON.stringify({ username, password })
        });
        this.setToken(data.access_token);
        return data;
    }

    async logout() {
        this.clearToken();
    }

    async getCurrentUser() {
        return await this.request('/api/users/me');
    }

    async register(userData) {
        return await this.request('/api/users/register', {
            method: 'POST',
            body: JSON.stringify(userData)
        });
    }

    // 图书管理相关
    async getBooks(skip = 0, limit = 100, category = null, is_active = true) {
        let url = `/api/books/?skip=${skip}&limit=${limit}&is_active=${is_active}`;
        if (category) {
            url += `&category=${encodeURIComponent(category)}`;
        }
        return await this.request(url);
    }

    async getBook(bookId) {
        return await this.request(`/api/books/${bookId}`);
    }

    async addBook(bookData) {
        return await this.request('/api/books/', {
            method: 'POST',
            body: JSON.stringify(bookData)
        });
    }

    async updateBook(bookId, bookData) {
        return await this.request(`/api/books/${bookId}`, {
            method: 'PUT',
            body: JSON.stringify(bookData)
        });
    }

    async deleteBook(bookId) {
        return await this.request(`/api/books/${bookId}`, {
            method: 'DELETE'
        });
    }

    async getCategories() {
        return await this.request('/api/books/categories/list');
    }

    // 借阅管理相关
    async borrowBook(bookId, dueDate) {
        return await this.request('/api/borrows/borrow', {
            method: 'POST',
            body: JSON.stringify({
                book_id: bookId,
                due_date: dueDate
            })
        });
    }

    async returnBook(recordId, notes = '') {
        return await this.request('/api/borrows/return', {
            method: 'POST',
            body: JSON.stringify({
                record_id: recordId,
                notes: notes
            })
        });
    }

    async getMyBorrows(isReturned = null) {
        let url = '/api/borrows/my-borrows';
        if (isReturned !== null) {
            url += `?is_returned=${isReturned}`;
        }
        return await this.request(url);
    }

    async getAllBorrows(skip = 0, limit = 100, isReturned = null) {
        let url = `/api/borrows/all-borrows?skip=${skip}&limit=${limit}`;
        if (isReturned !== null) {
            url += `&is_returned=${isReturned}`;
        }
        return await this.request(url);
    }

    async getOverdueBooks() {
        return await this.request('/api/borrows/overdue');
    }

    async extendBorrow(recordId, days = 7) {
        return await this.request(`/api/borrows/extend/${recordId}?days=${days}`, {
            method: 'POST'
        });
    }

    // 搜索功能相关
    async searchBooks(keyword, searchType = 'title', skip = 0, limit = 20) {
        return await this.request('/api/search/books', {
            method: 'POST',
            body: JSON.stringify({
                keyword: keyword,
                search_type: searchType
            })
        });
    }

    async getBooksByCategory(category, skip = 0, limit = 20) {
        return await this.request(`/api/search/books/by-category/${encodeURIComponent(category)}?skip=${skip}&limit=${limit}`);
    }

    async getAvailableBooks(skip = 0, limit = 20) {
        return await this.request(`/api/search/books/available?skip=${skip}&limit=${limit}`);
    }

    async getPopularBooks(skip = 0, limit = 20) {
        return await this.request(`/api/search/books/popular?skip=${skip}&limit=${limit}`);
    }

    async getNewBooks(skip = 0, limit = 20) {
        return await this.request(`/api/search/books/new?skip=${skip}&limit=${limit}`);
    }

    async getSimilarBooks(bookId, limit = 5) {
        return await this.request(`/api/search/books/similar/${bookId}?limit=${limit}`);
    }

    // 统计功能相关
    async getOverviewStatistics() {
        return await this.request('/api/statistics/overview');
    }

    async getBorrowRanking(limit = 10) {
        return await this.request(`/api/statistics/borrow-ranking?limit=${limit}`);
    }

    async getOverdueStatistics() {
        return await this.request('/api/statistics/overdue-statistics');
    }

    async getInventoryStatistics() {
        return await this.request('/api/statistics/inventory-statistics');
    }

    async getUserStatistics() {
        return await this.request('/api/statistics/user-statistics');
    }

    async getMonthlyReport(year = null, month = null) {
        let url = '/api/statistics/monthly-report';
        if (year) url += `?year=${year}`;
        if (month) url += `${year ? '&' : '?'}month=${month}`;
        return await this.request(url);
    }

    // 工具方法
    formatDate(dateString) {
        if (!dateString) return '-';
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN');
    }

    formatDateTime(dateString) {
        if (!dateString) return '-';
        const date = new Date(dateString);
        return date.toLocaleString('zh-CN');
    }

    isOverdue(dueDate) {
        if (!dueDate) return false;
        return new Date(dueDate) < new Date();
    }

    calculateDaysOverdue(dueDate) {
        if (!dueDate) return 0;
        const due = new Date(dueDate);
        const now = new Date();
        const diffTime = now - due;
        return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    }
}

// 创建全局API实例
window.api = new LibraryAPI();
