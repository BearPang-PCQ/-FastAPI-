/**
 * 主应用逻辑
 * 处理页面交互和业务逻辑
 */

class LibraryApp {
    constructor() {
        this.currentUser = null;
        this.currentPage = 'dashboard';
        this.init();
    }

    // 初始化应用
    async init() {
        this.bindEvents();
        await this.checkAuth();
    }

    // 绑定事件
    bindEvents() {
        // 登录表单
        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleLogin();
        });

        // 打开注册
        const openReg = document.getElementById('openRegisterBtn');
        if (openReg) {
            openReg.addEventListener('click', () => {
                document.getElementById('registerModal').classList.add('active');
            });
        }
        // 关闭注册
        const closeReg = document.getElementById('closeRegisterModal');
        const cancelReg = document.getElementById('cancelRegister');
        ;[closeReg, cancelReg].forEach(btn => btn && btn.addEventListener('click', () => {
            document.getElementById('registerModal').classList.remove('active');
            document.getElementById('registerForm').reset();
        }));
        // 提交注册
        const regForm = document.getElementById('registerForm');
        if (regForm) {
            regForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleRegister();
            });
        }

        // 退出登录
        document.getElementById('logoutBtn').addEventListener('click', () => {
            this.handleLogout();
        });

        // 主题切换
        const themeBtn = document.getElementById('themeToggle');
        if (themeBtn) {
            themeBtn.addEventListener('click', () => this.toggleTheme());
        }

        // 导航按钮
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchPage(e.target.dataset.page);
            });
        });

        // 添加图书按钮
        document.getElementById('addBookBtn').addEventListener('click', () => {
            this.showAddBookModal();
        });

        // 添加图书表单
        document.getElementById('addBookForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleAddBook();
        });

        // 关闭模态框
        document.querySelectorAll('.close-btn, #cancelAddBook').forEach(btn => {
            btn.addEventListener('click', () => {
                this.hideAddBookModal();
            });
        });

        // 搜索功能
        document.getElementById('searchBtn').addEventListener('click', () => {
            this.handleSearch();
        });

        // 图书搜索
        document.getElementById('bookSearch').addEventListener('input', (e) => {
            this.filterBooks(e.target.value);
        });

        // 分类筛选
        document.getElementById('categoryFilter').addEventListener('change', (e) => {
            this.filterBooksByCategory(e.target.value);
        });

        // 标签页切换
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });
    }

    // 检查认证状态
    async checkAuth() {
        // 初始化主题
        this.initTheme();
        if (api.token) {
            try {
                this.currentUser = await api.getCurrentUser();
                this.showMainPage();
                await this.loadDashboard();
            } catch (error) {
                console.error('认证失败:', error);
                this.showLoginPage();
            }
        } else {
            this.showLoginPage();
        }
    }

    // 主题
    initTheme() {
        const saved = localStorage.getItem('theme') || 'light';
        document.body.classList.toggle('dark', saved === 'dark');
        this.updateThemeIcon();
    }

    toggleTheme() {
        const isDark = document.body.classList.toggle('dark');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
        this.updateThemeIcon();
    }

    updateThemeIcon() {
        const btn = document.getElementById('themeToggle');
        if (!btn) return;
        btn.innerHTML = document.body.classList.contains('dark')
            ? '<i class="fas fa-sun"></i>'
            : '<i class="fas fa-moon"></i>';
    }

    // 处理登录
    async handleLogin() {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;

        try {
            await api.login(username, password);
            this.currentUser = await api.getCurrentUser();
            this.showMainPage();
            await this.loadDashboard();
            this.showMessage('登录成功！', 'success');
        } catch (error) {
            this.showMessage('登录失败: ' + error.message, 'error');
        }
    }

    // 处理注册
    async handleRegister() {
        const form = document.getElementById('registerForm');
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        try {
            await api.register(data);
            this.showMessage('注册成功，请登录', 'success');
            document.getElementById('registerModal').classList.remove('active');
            form.reset();
        } catch (e) {
            this.showMessage('注册失败: ' + e.message, 'error');
        }
    }

    // 处理退出
    handleLogout() {
        api.logout();
        this.currentUser = null;
        this.showLoginPage();
        this.showMessage('已退出登录', 'info');
    }

    // 显示登录页面
    showLoginPage() {
        document.getElementById('loginPage').style.display = 'block';
        document.getElementById('mainPage').style.display = 'none';
    }

    // 显示主页面
    showMainPage() {
        document.getElementById('loginPage').style.display = 'none';
        document.getElementById('mainPage').style.display = 'block';
        this.updateUserInfo();
    }

    // 更新用户信息
    updateUserInfo() {
        if (this.currentUser) {
            document.getElementById('userInfo').textContent = 
                `${this.currentUser.full_name} (${this.currentUser.is_admin ? '管理员' : '学生'})`;
        }
    }

    // 切换页面
    switchPage(pageName) {
        // 更新导航按钮状态
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-page="${pageName}"]`).classList.add('active');

        // 显示对应页面
        document.querySelectorAll('.content-page').forEach(page => {
            page.classList.remove('active');
        });
        document.getElementById(pageName).classList.add('active');

        this.currentPage = pageName;

        // 加载页面数据
        this.loadPageData(pageName);
    }

    // 加载页面数据
    async loadPageData(pageName) {
        switch (pageName) {
            case 'dashboard':
                await this.loadDashboard();
                break;
            case 'books':
                await this.loadBooks();
                break;
            case 'borrows':
                await this.loadBorrows();
                break;
            case 'search':
                await this.loadSearchPage();
                break;
            case 'statistics':
                await this.loadStatistics();
                break;
        }
    }

    // 加载首页数据
    async loadDashboard() {
        try {
            const stats = await api.getOverviewStatistics();
            
            document.getElementById('totalBooks').textContent = Number(stats.total_books ?? 0);
            document.getElementById('totalUsers').textContent = Number(stats.total_users ?? 0);
            document.getElementById('totalBorrows').textContent = Number(stats.total_borrows ?? 0);
            document.getElementById('overdueBooks').textContent = Number(stats.overdue_books ?? 0);

            // 加载最近借阅（管理员查看全站，学生查看个人）
            await this.loadRecentBorrows();
        } catch (error) {
            // 非管理员或token问题：先尝试公共概览，保证数字不为"-"
            try {
                const stats = await api.request('/api/statistics/public-overview');
                document.getElementById('totalBooks').textContent = Number(stats.total_books ?? 0);
                document.getElementById('totalUsers').textContent = Number(stats.total_users ?? 0);
                document.getElementById('totalBorrows').textContent = Number(stats.total_borrows ?? 0);
                document.getElementById('overdueBooks').textContent = Number(stats.overdue_books ?? 0);
            } catch (_) {
                // 仍失败则回退到学生降级逻辑
                await this.loadDashboardStudentFallback();
            }
            // 降级后也加载近期借阅
            await this.loadRecentBorrows();
        }
    }

    async loadDashboardStudentFallback() {
        try {
            // 总图书数：使用可借图书接口的 total 字段做近似展示
            const available = await api.getAvailableBooks(0, 20);
            document.getElementById('totalBooks').textContent = available.total ?? '-';
        } catch (_) {
            document.getElementById('totalBooks').textContent = '-';
        }

        // 学生无权查看用户总数与总借阅数
        document.getElementById('totalUsers').textContent = '-';
        document.getElementById('totalBorrows').textContent = '-';

        try {
            const myOverdue = await api.getOverdueBooks();
            document.getElementById('overdueBooks').textContent = myOverdue.length;
        } catch (_) {
            document.getElementById('overdueBooks').textContent = '-';
        }

        // 最近借阅改为显示“我的借阅”
        await this.loadRecentBorrows();
    }

    // 加载最近借阅
    async loadRecentBorrows() {
        const container = document.getElementById('recentBorrows');
        const renderError = (msg = '加载失败，可重试') => {
            container.innerHTML = `<div class="loading">${msg}</div>`;
        };
        try {
            let borrows = [];
            if (this.currentUser?.is_admin) {
                try {
                    borrows = await api.getAllBorrows(0, 5);
                } catch (e) {
                    // 管理员接口失败时，降级为我的借阅
                    borrows = await api.getMyBorrows();
                    borrows = borrows.slice(0, 5);
                }
            } else {
                borrows = await api.getMyBorrows();
                borrows = borrows.slice(0, 5);
            }
            
            if (!Array.isArray(borrows)) borrows = [];
            
            if (borrows.length === 0) {
                container.innerHTML = '<p>暂无借阅记录</p>';
                return;
            }

            const table = `
                <table>
                    <thead>
                        <tr>
                            <th>图书</th>
                            <th>借阅人</th>
                            <th>借阅日期</th>
                            <th>状态</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${borrows.map(borrow => `
                            <tr>
                                <td>${borrow.book?.title || '未知图书'}</td>
                                <td>${this.currentUser?.is_admin ? (borrow.user?.full_name || '未知用户') : this.currentUser.full_name}</td>
                                <td>${api.formatDate(borrow.borrow_date)}</td>
                                <td>
                                    <span class="status-badge ${borrow.is_returned ? 'status-available' : (api.isOverdue(borrow.due_date) ? 'status-overdue' : 'status-borrowed')}">
                                        ${borrow.is_returned ? '已归还' : (api.isOverdue(borrow.due_date) ? '逾期' : '借阅中')}
                                    </span>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            container.innerHTML = table;
        } catch (error) {
            console.error('加载最近借阅失败:', error);
            renderError('加载失败，可刷新重试');
        }
    }

    // 加载图书列表
    async loadBooks() {
        try {
            const books = await api.getBooks();
            this.renderBooksTable(books);
            await this.loadCategories();
        } catch (error) {
            console.error('加载图书列表失败:', error);
            this.showMessage('加载图书列表失败', 'error');
        }
    }

    // 渲染图书表格
    renderBooksTable(books) {
        const tbody = document.getElementById('booksTableBody');
        
        if (books.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7">暂无图书数据</td></tr>';
            return;
        }

        tbody.innerHTML = books.map(book => `
            <tr>
                <td>${book.title}</td>
                <td>${book.author}</td>
                <td>${book.category || '-'}</td>
                <td>${book.isbn}</td>
                <td>${book.total_copies}</td>
                <td>${book.available_copies}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="app.borrowBook(${book.id})" 
                            ${book.available_copies <= 0 ? 'disabled' : ''}>
                        <i class="fas fa-book"></i> 借阅
                    </button>
                    ${this.currentUser?.is_admin ? `
                        <button class="btn btn-secondary btn-sm" onclick="app.openEditBook(${book.id})">
                            <i class="fas fa-edit"></i> 编辑
                        </button>
                        <button class="btn btn-danger btn-sm" onclick="app.deleteBook(${book.id})">
                            <i class="fas fa-trash"></i> 删除
                        </button>
                    ` : ''}
                </td>
            </tr>
        `).join('');
    }

    // 打开编辑弹窗
    async openEditBook(bookId) {
        try {
            const book = await api.getBook(bookId);
            // 复用添加图书弹窗，在表单中填充
            document.getElementById('bookTitle').value = book.title || '';
            document.getElementById('bookAuthor').value = book.author || '';
            document.getElementById('bookIsbn').value = book.isbn || '';
            document.getElementById('bookCategory').value = book.category || '';
            document.getElementById('bookPublisher').value = book.publisher || '';
            document.getElementById('bookCopies').value = book.total_copies || 1;
            document.getElementById('bookDescription').value = book.description || '';
            const modal = document.getElementById('addBookModal');
            modal.classList.add('active');

            // 临时替换表单提交行为为更新
            const form = document.getElementById('addBookForm');
            const originalHandler = form.onsubmit;
            form.onsubmit = async (e) => {
                e.preventDefault();
                const formData = new FormData(form);
                const bookData = Object.fromEntries(formData.entries());
                bookData.total_copies = parseInt(bookData.total_copies);
                try {
                    await api.updateBook(bookId, bookData);
                    this.showMessage('图书更新成功！', 'success');
                    modal.classList.remove('active');
                    form.reset();
                    // 恢复提交事件
                    form.onsubmit = originalHandler;
                    await this.loadBooks();
                } catch (err) {
                    this.showMessage('更新失败: ' + err.message, 'error');
                }
            };

            // 关闭时恢复默认提交
            const restore = () => { form.onsubmit = originalHandler; };
            document.getElementById('cancelAddBook').addEventListener('click', restore, { once: true });
            document.querySelector('#addBookModal .close-btn').addEventListener('click', restore, { once: true });
        } catch (e) {
            this.showMessage('加载图书信息失败', 'error');
        }
    }

    // 加载分类列表
    async loadCategories() {
        try {
            const categories = await api.getCategories();
            const select = document.getElementById('categoryFilter');
            select.innerHTML = '<option value="">所有分类</option>' +
                categories.map(cat => `<option value="${cat}">${cat}</option>`).join('');
        } catch (error) {
            console.error('加载分类失败:', error);
        }
    }

    // 筛选图书
    filterBooks(keyword) {
        const rows = document.querySelectorAll('#booksTableBody tr');
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            if (text.includes(keyword.toLowerCase())) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    }

    // 按分类筛选图书
    async filterBooksByCategory(category) {
        try {
            const books = await api.getBooks(0, 100, category || null);
            this.renderBooksTable(books);
        } catch (error) {
            console.error('筛选图书失败:', error);
        }
    }

    // 借阅图书
    async borrowBook(bookId) {
        if (!this.currentUser) {
            this.showMessage('请先登录', 'error');
            return;
        }

        const dueDate = new Date();
        dueDate.setDate(dueDate.getDate() + 30); // 30天后归还

        try {
            await api.borrowBook(bookId, dueDate.toISOString());
            this.showMessage('借阅成功！', 'success');
            await this.loadBooks(); // 刷新图书列表
        } catch (error) {
            this.showMessage('借阅失败: ' + error.message, 'error');
        }
    }

    // 加载借阅记录
    async loadBorrows() {
        try {
            const borrows = await api.getMyBorrows();
            this.renderBorrowsTable(borrows);
        } catch (error) {
            console.error('加载借阅记录失败:', error);
            this.showMessage('加载借阅记录失败', 'error');
        }
    }

    // 渲染借阅表格
    renderBorrowsTable(borrows) {
        const tbody = document.getElementById('borrowsTableBody');
        
        if (borrows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6">暂无借阅记录</td></tr>';
            return;
        }

        tbody.innerHTML = borrows.map(borrow => `
            <tr>
                <td>${borrow.book?.title || '未知图书'}</td>
                <td>${borrow.user?.full_name || '未知用户'}</td>
                <td>${api.formatDate(borrow.borrow_date)}</td>
                <td>${api.formatDate(borrow.due_date)}</td>
                <td>
                    <span class="status-badge ${borrow.is_returned ? 'status-available' : 
                        (api.isOverdue(borrow.due_date) ? 'status-overdue' : 'status-borrowed')}">
                        ${borrow.is_returned ? '已归还' : 
                          (api.isOverdue(borrow.due_date) ? '逾期' : '借阅中')}
                    </span>
                </td>
                <td>
                    ${!borrow.is_returned ? `
                        <button class="btn btn-success btn-sm" onclick="app.returnBook(${borrow.id})">
                            <i class="fas fa-undo"></i> 归还
                        </button>
                        <button class="btn btn-secondary btn-sm" onclick="app.extendBorrow(${borrow.id})">
                            <i class="fas fa-clock"></i> 续借
                        </button>
                    ` : '-'}
                </td>
            </tr>
        `).join('');
    }

    // 归还图书
    async returnBook(recordId) {
        try {
            await api.returnBook(recordId);
            this.showMessage('归还成功！', 'success');
            await this.loadBorrows(); // 刷新借阅记录
        } catch (error) {
            this.showMessage('归还失败: ' + error.message, 'error');
        }
    }

    // 续借图书
    async extendBorrow(recordId) {
        try {
            await api.extendBorrow(recordId, 7);
            this.showMessage('续借成功！', 'success');
            await this.loadBorrows(); // 刷新借阅记录
        } catch (error) {
            this.showMessage('续借失败: ' + error.message, 'error');
        }
    }

    // 加载搜索页面
    async loadSearchPage() {
        // 搜索页面不需要预加载数据
    }

    // 处理搜索
    async handleSearch() {
        const keyword = document.getElementById('searchKeyword').value.trim();
        const searchType = document.getElementById('searchType').value;

        if (!keyword) {
            this.showMessage('请输入搜索关键词', 'error');
            return;
        }

        try {
            const result = await api.searchBooks(keyword, searchType);
            this.renderSearchResults(result);
        } catch (error) {
            console.error('搜索失败:', error);
            this.showMessage('搜索失败: ' + error.message, 'error');
        }
    }

    // 渲染搜索结果
    renderSearchResults(result) {
        const container = document.getElementById('searchResults');
        
        if (result.books.length === 0) {
            container.innerHTML = '<p>未找到相关图书</p>';
            return;
        }

        const html = `
            <h3>搜索结果 (共 ${result.total} 本)</h3>
            <div class="books-list">
                ${result.books.map(book => `
                    <div class="book-item">
                        <div class="book-info">
                            <h4>${book.title}</h4>
                            <p><strong>作者:</strong> ${book.author}</p>
                            <p><strong>分类:</strong> ${book.category || '-'}</p>
                            <p><strong>ISBN:</strong> ${book.isbn}</p>
                            <p><strong>可借册数:</strong> ${book.available_copies}</p>
                        </div>
                        <div class="book-actions">
                            <button class="btn btn-primary" onclick="app.borrowBook(${book.id})" 
                                    ${book.available_copies <= 0 ? 'disabled' : ''}>
                                <i class="fas fa-book"></i> 借阅
                            </button>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
        container.innerHTML = html;
    }

    // 加载统计页面
    async loadStatistics() {
        try {
            // 管理员接口
            const [ranking, overview] = await Promise.all([
                api.getBorrowRanking(),
                api.getOverviewStatistics()
            ]);
            this.renderBorrowRanking(ranking);
            this.renderCategoryStats(overview.category_stats);
        } catch (error) {
            // 非管理员降级：使用公开统计接口
            try {
                const [popularResp, categories] = await Promise.all([
                    api.getPopularBooks(0, 10),
                    api.request('/api/search/categories')
                ]);
                const popular = Array.isArray(popularResp)
                    ? popularResp
                    : (popularResp?.books || []);
                // 将热门图书映射为排行榜结构
                const rankingFallback = popular.map((b, i) => ({
                    rank: i + 1,
                    title: b.title,
                    author: b.author,
                    borrow_count: '-',
                    available_copies: b.available_copies
                }));
                this.renderBorrowRanking(rankingFallback);
                this.renderCategoryStats(categories.map(c => ({
                    category: c.category,
                    book_count: c.book_count,
                    available_count: c.available_count
                })));
            } catch (e2) {
                console.error('加载统计数据失败:', e2);
                this.showMessage('加载统计数据失败', 'error');
            }
        }
    }

    // 渲染借阅排行榜
    renderBorrowRanking(ranking) {
        const container = document.getElementById('borrowRanking');
        
        if (ranking.length === 0) {
            container.innerHTML = '<p>暂无数据</p>';
            return;
        }

        const table = `
            <table>
                <thead>
                    <tr>
                        <th>排名</th>
                        <th>书名</th>
                        <th>作者</th>
                        <th>借阅次数</th>
                        <th>可借册数</th>
                    </tr>
                </thead>
                <tbody>
                    ${ranking.map(book => `
                        <tr>
                            <td>${book.rank}</td>
                            <td>${book.title}</td>
                            <td>${book.author}</td>
                            <td>${book.borrow_count}</td>
                            <td>${book.available_copies}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        container.innerHTML = table;
    }

    // 渲染分类统计
    renderCategoryStats(stats) {
        const container = document.getElementById('categoryStats');
        
        if (stats.length === 0) {
            container.innerHTML = '<p>暂无数据</p>';
            return;
        }

        const table = `
            <table>
                <thead>
                    <tr>
                        <th>分类</th>
                        <th>图书数量</th>
                        <th>可借册数</th>
                    </tr>
                </thead>
                <tbody>
                    ${stats.map(stat => `
                        <tr>
                            <td>${stat.category}</td>
                            <td>${stat.book_count}</td>
                            <td>${stat.available_count}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        container.innerHTML = table;
    }

    // 显示添加图书模态框
    showAddBookModal() {
        if (!this.currentUser?.is_admin) {
            this.showMessage('权限不足', 'error');
            return;
        }
        document.getElementById('addBookModal').classList.add('active');
    }

    // 隐藏添加图书模态框
    hideAddBookModal() {
        document.getElementById('addBookModal').classList.remove('active');
        document.getElementById('addBookForm').reset();
    }

    // 处理添加图书
    async handleAddBook() {
        const formData = new FormData(document.getElementById('addBookForm'));
        const bookData = Object.fromEntries(formData.entries());
        
        // 转换数据类型
        bookData.total_copies = parseInt(bookData.total_copies);
        if (bookData.publish_date) {
            bookData.publish_date = new Date(bookData.publish_date).toISOString();
        }

        try {
            await api.addBook(bookData);
            this.showMessage('图书添加成功！', 'success');
            this.hideAddBookModal();
            await this.loadBooks(); // 刷新图书列表
        } catch (error) {
            this.showMessage('添加图书失败: ' + error.message, 'error');
        }
    }

    // 切换标签页
    switchTab(tabName) {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // 根据标签页加载不同数据
        if (tabName === 'all-borrows' && this.currentUser?.is_admin) {
            this.loadAllBorrows();
        } else {
            this.loadBorrows();
        }
    }

    // 加载所有借阅记录（管理员）
    async loadAllBorrows() {
        try {
            const borrows = await api.getAllBorrows();
            this.renderBorrowsTable(borrows);
        } catch (error) {
            console.error('加载所有借阅记录失败:', error);
            this.showMessage('加载借阅记录失败', 'error');
        }
    }

    // 显示消息提示
    showMessage(message, type = 'info') {
        const messageEl = document.getElementById('message');
        messageEl.textContent = message;
        messageEl.className = `message ${type} show`;
        
        setTimeout(() => {
            messageEl.classList.remove('show');
        }, 3000);
    }
}

// 启动应用
document.addEventListener('DOMContentLoaded', () => {
    window.app = new LibraryApp();
});
