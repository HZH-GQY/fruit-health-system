// ==================== 加载状态管理 ====================

/**
 * 加载状态管理器
 * 提供统一的加载状态显示和隐藏功能
 */
const LoadingManager = {
    // 活动的加载状态
    activeLoaders: new Set(),
    
    /**
     * 显示加载状态
     * @param {string} containerId - 容器元素ID
     * @param {string} message - 加载消息
     * @param {string} type - 加载类型 (spinner|dots|bar)
     */
    show(containerId, message = '加载中...', type = 'spinner') {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`找不到容器: ${containerId}`);
            return null;
        }
        
        // 创建加载元素
        const loaderId = `loader_${containerId}_${Date.now()}`;
        const loader = document.createElement('div');
        loader.id = loaderId;
        loader.className = 'loading-overlay';
        
        let loaderHTML = '';
        switch (type) {
            case 'dots':
                loaderHTML = `
                    <div class="loading-dots">
                        <div class="dot"></div>
                        <div class="dot"></div>
                        <div class="dot"></div>
                    </div>
                    <div class="loading-message">${message}</div>
                `;
                break;
            case 'bar':
                loaderHTML = `
                    <div class="loading-bar">
                        <div class="loading-bar-progress"></div>
                    </div>
                    <div class="loading-message">${message}</div>
                `;
                break;
            case 'spinner':
            default:
                loaderHTML = `
                    <div class="loading-spinner"></div>
                    <div class="loading-message">${message}</div>
                `;
                break;
        }
        
        loader.innerHTML = loaderHTML;
        
        // 添加到容器
        container.style.position = 'relative';
        container.appendChild(loader);
        
        // 记录活动的加载器
        this.activeLoaders.add(loaderId);
        
        return loaderId;
    },
    
    /**
     * 隐藏加载状态
     * @param {string} loaderId - 加载器ID
     */
    hide(loaderId) {
        if (!loaderId) return;
        
        const loader = document.getElementById(loaderId);
        if (loader) {
            // 添加淡出动画
            loader.style.opacity = '0';
            setTimeout(() => {
                if (loader.parentElement) {
                    loader.parentElement.removeChild(loader);
                }
            }, 300);
        }
        
        // 从活动列表中移除
        this.activeLoaders.delete(loaderId);
    },
    
    /**
     * 隐藏容器中的所有加载状态
     * @param {string} containerId - 容器元素ID
     */
    hideAll(containerId) {
        const container = document.getElementById(containerId);
        if (!container) return;
        
        const loaders = container.querySelectorAll('.loading-overlay');
        loaders.forEach(loader => {
            loader.style.opacity = '0';
            setTimeout(() => {
                if (loader.parentElement) {
                    loader.parentElement.removeChild(loader);
                }
            }, 300);
            this.activeLoaders.delete(loader.id);
        });
    },
    
    /**
     * 更新加载消息
     * @param {string} loaderId - 加载器ID
     * @param {string} message - 新消息
     */
    updateMessage(loaderId, message) {
        if (!loaderId) return;
        
        const loader = document.getElementById(loaderId);
        if (loader) {
            const messageEl = loader.querySelector('.loading-message');
            if (messageEl) {
                messageEl.textContent = message;
            }
        }
    },
    
    /**
     * 显示进度条加载状态
     * @param {string} containerId - 容器元素ID
     * @param {number} progress - 进度 (0-100)
     * @param {string} message - 加载消息
     */
    showProgress(containerId, progress = 0, message = '加载中...') {
        const loaderId = this.show(containerId, message, 'bar');
        this.updateProgress(loaderId, progress);
        return loaderId;
    },
    
    /**
     * 更新进度条
     * @param {string} loaderId - 加载器ID
     * @param {number} progress - 进度 (0-100)
     */
    updateProgress(loaderId, progress) {
        if (!loaderId) return;
        
        const loader = document.getElementById(loaderId);
        if (loader) {
            const progressBar = loader.querySelector('.loading-bar-progress');
            if (progressBar) {
                progressBar.style.width = `${Math.min(100, Math.max(0, progress))}%`;
            }
        }
    },
    
    /**
     * 显示内联加载状态（不覆盖整个容器）
     * @param {string} containerId - 容器元素ID
     * @param {string} message - 加载消息
     */
    showInline(containerId, message = '加载中...') {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`找不到容器: ${containerId}`);
            return null;
        }
        
        const loaderId = `loader_inline_${containerId}_${Date.now()}`;
        const loader = document.createElement('div');
        loader.id = loaderId;
        loader.className = 'loading-inline';
        loader.innerHTML = `
            <div class="loading-spinner-small"></div>
            <span>${message}</span>
        `;
        
        container.innerHTML = '';
        container.appendChild(loader);
        
        this.activeLoaders.add(loaderId);
        
        return loaderId;
    },
    
    /**
     * 检查是否有活动的加载状态
     */
    hasActiveLoaders() {
        return this.activeLoaders.size > 0;
    },
    
    /**
     * 清除所有加载状态
     */
    clearAll() {
        this.activeLoaders.forEach(loaderId => {
            this.hide(loaderId);
        });
        this.activeLoaders.clear();
    }
};

/**
 * 按钮加载状态管理
 */
const ButtonLoader = {
    /**
     * 显示按钮加载状态
     * @param {string|HTMLElement} button - 按钮元素或ID
     * @param {string} loadingText - 加载时显示的文本
     */
    show(button, loadingText = '处理中...') {
        const btn = typeof button === 'string' ? document.getElementById(button) : button;
        if (!btn) return;
        
        // 保存原始状态
        btn.dataset.originalText = btn.textContent;
        btn.dataset.originalDisabled = btn.disabled;
        
        // 设置加载状态
        btn.disabled = true;
        btn.classList.add('btn-loading');
        btn.innerHTML = `
            <span class="btn-spinner"></span>
            <span>${loadingText}</span>
        `;
    },
    
    /**
     * 隐藏按钮加载状态
     * @param {string|HTMLElement} button - 按钮元素或ID
     */
    hide(button) {
        const btn = typeof button === 'string' ? document.getElementById(button) : button;
        if (!btn) return;
        
        // 恢复原始状态
        btn.textContent = btn.dataset.originalText || '确定';
        btn.disabled = btn.dataset.originalDisabled === 'true';
        btn.classList.remove('btn-loading');
        
        // 清除数据属性
        delete btn.dataset.originalText;
        delete btn.dataset.originalDisabled;
    },
    
    /**
     * 切换按钮加载状态
     * @param {string|HTMLElement} button - 按钮元素或ID
     * @param {boolean} loading - 是否显示加载状态
     * @param {string} loadingText - 加载时显示的文本
     */
    toggle(button, loading, loadingText = '处理中...') {
        if (loading) {
            this.show(button, loadingText);
        } else {
            this.hide(button);
        }
    }
};

/**
 * 骨架屏加载
 */
const SkeletonLoader = {
    /**
     * 显示骨架屏
     * @param {string} containerId - 容器元素ID
     * @param {string} type - 骨架屏类型 (card|list|table)
     * @param {number} count - 数量
     */
    show(containerId, type = 'card', count = 3) {
        const container = document.getElementById(containerId);
        if (!container) return;
        
        let skeletonHTML = '';
        
        switch (type) {
            case 'list':
                for (let i = 0; i < count; i++) {
                    skeletonHTML += `
                        <div class="skeleton-item">
                            <div class="skeleton-line" style="width: 80%"></div>
                            <div class="skeleton-line" style="width: 60%"></div>
                        </div>
                    `;
                }
                break;
            case 'table':
                skeletonHTML = `
                    <div class="skeleton-table">
                        ${Array(count).fill().map(() => `
                            <div class="skeleton-row">
                                <div class="skeleton-cell"></div>
                                <div class="skeleton-cell"></div>
                                <div class="skeleton-cell"></div>
                            </div>
                        `).join('')}
                    </div>
                `;
                break;
            case 'card':
            default:
                for (let i = 0; i < count; i++) {
                    skeletonHTML += `
                        <div class="skeleton-card">
                            <div class="skeleton-image"></div>
                            <div class="skeleton-line" style="width: 90%"></div>
                            <div class="skeleton-line" style="width: 70%"></div>
                        </div>
                    `;
                }
                break;
        }
        
        container.innerHTML = `<div class="skeleton-container">${skeletonHTML}</div>`;
    },
    
    /**
     * 隐藏骨架屏
     * @param {string} containerId - 容器元素ID
     */
    hide(containerId) {
        const container = document.getElementById(containerId);
        if (!container) return;
        
        const skeleton = container.querySelector('.skeleton-container');
        if (skeleton) {
            skeleton.style.opacity = '0';
            setTimeout(() => {
                if (skeleton.parentElement) {
                    skeleton.parentElement.removeChild(skeleton);
                }
            }, 300);
        }
    }
};

// 导出到全局
window.LoadingManager = LoadingManager;
window.ButtonLoader = ButtonLoader;
window.SkeletonLoader = SkeletonLoader;
