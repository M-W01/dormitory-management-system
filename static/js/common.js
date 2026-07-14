/* common.js - 深色主题适配版本 */

// 退出登录
function logout() {
    showConfirm('退出登录', '确定要退出登录吗？', function() {
        $.ajax({
            url: '/api/admin/logout',
            method: 'POST',
            success: function() { window.location.href = '/admin/login'; },
            error: function() { window.location.href = '/admin/login'; }
        });
    });
}

function doLogout() {
    logout();
}

// Toast 通知系统
function showToast(message, type) {
    type = type || 'info';

    // 清理已有的 toast
    var existing = document.querySelectorAll('.toast.show');
    existing.forEach(function(t) { t.remove(); });

    var toast = document.createElement('div');
    toast.className = 'toast toast-' + type + ' show';
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');

    var icons = {
        success: 'fa-check-circle',
        error: 'fa-times-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };

    var iconClass = icons[type] || icons.info;

    toast.innerHTML = '<div class="toast-icon"><i class="fas ' + iconClass + '"></i></div>' +
        '<div class="toast-content"><div class="toast-message">' + message + '</div></div>' +
        '<button type="button" class="btn-close" onclick="this.closest(\'.toast\').remove()"><i class="fas fa-times"></i></button>';

    document.body.appendChild(toast);

    setTimeout(function() {
        toast.classList.remove('show');
        setTimeout(function() {
            if (toast.parentNode) toast.remove();
        }, 350);
    }, 3000);
}

// 确认对话框
function showConfirm(title, message, onConfirm) {
    var modalId = 'confirmModal_' + Date.now();
    var modalHtml = '<div class="modal fade" id="' + modalId + '" tabindex="-1" aria-hidden="true">' +
        '<div class="modal-dialog modal-dialog-centered">' +
        '<div class="modal-content">' +
        '<div class="modal-header">' +
        '<h5 class="modal-title">' + title + '</h5>' +
        '<button type="button" class="btn-close" data-bs-dismiss="modal"><i class="fas fa-times"></i></button>' +
        '</div>' +
        '<div class="modal-body"><p class="mb-0">' + message + '</p></div>' +
        '<div class="modal-footer">' +
        '<button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>' +
        '<button type="button" class="btn btn-danger" id="' + modalId + '_confirm">确认</button>' +
        '</div></div></div></div>';

    document.body.insertAdjacentHTML('beforeend', modalHtml);
    var modalEl = document.getElementById(modalId);
    var modal = new bootstrap.Modal(modalEl);

    document.getElementById(modalId + '_confirm').addEventListener('click', function() {
        modal.hide();
        if (typeof onConfirm === 'function') onConfirm();
    });

    modalEl.addEventListener('hidden.bs.modal', function() {
        modalEl.remove();
    });

    modal.show();
}

// 加载动画
function showLoading() {
    var overlay = document.getElementById('globalLoadingOverlay');
    if (!overlay) {
        overlay = document.createElement('div');
        overlay.id = 'globalLoadingOverlay';
        overlay.className = 'page-loading';
        overlay.innerHTML = '<div class="loader"></div>';
        document.body.appendChild(overlay);
    }
    overlay.classList.remove('hidden');
}

function hideLoading() {
    var overlay = document.getElementById('globalLoadingOverlay');
    if (overlay) overlay.classList.add('hidden');
}

// AJAX 错误处理
function handleAjaxError(xhr, defaultMessage) {
    defaultMessage = defaultMessage || '操作失败，请稍后重试';
    var message = defaultMessage;
    try {
        var resp = xhr.responseJSON || JSON.parse(xhr.responseText);
        message = resp.error || resp.message || defaultMessage;
    } catch (e) {
        if (xhr.statusText) message = xhr.statusText;
    }
    showToast(message, 'error');
    hideLoading();
}

// 通用工具函数
function formatDate(date) {
    if (!date) return '-';
    var d = new Date(date);
    if (isNaN(d.getTime())) return '-';
    return d.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' });
}

function formatCurrency(amount) {
    if (amount === null || amount === undefined || isNaN(parseFloat(amount))) return '-';
    return '¥' + parseFloat(amount).toFixed(2);
}

function debounce(func, wait) {
    var timeout;
    return function() {
        var context = this;
        var args = arguments;
        clearTimeout(timeout);
        timeout = setTimeout(function() {
            func.apply(context, args);
        }, wait);
    };
}

// 兼容旧版 showAlert
function showAlert(message, type, duration) {
    var map = { 'danger': 'error', 'success': 'success', 'warning': 'warning', 'info': 'info' };
    showToast(message, map[type] || type || 'info');
}

// 显示消息提示框（增强版）
function showCustomAlert(message, type, duration) {
    type = type || 'success';
    duration = duration || 3000;
    showAlert(message, type, duration);
}

// 表单提交前的验证
function validateForm(form) {
    var isValid = true;
    var requiredFields = form.querySelectorAll('[required]');

    requiredFields.forEach(function(field) {
        if (!field.value.trim()) {
            isValid = false;
            field.classList.add('is-invalid');

            var errorSpan = document.createElement('div');
            errorSpan.className = 'invalid-feedback';
            errorSpan.textContent = field.dataset.error || '此字段为必填项';

            if (!field.nextElementSibling || !field.nextElementSibling.classList.contains('invalid-feedback')) {
                field.parentNode.appendChild(errorSpan);
            }
        } else {
            field.classList.remove('is-invalid');
            var existing = field.parentNode.querySelector('.invalid-feedback');
            if (existing) {
                existing.remove();
            }
        }
    });

    return isValid;
}

// 平滑滚动到指定元素
function scrollToElement(element, offset) {
    offset = offset || 0;
    var elementPosition = element.getBoundingClientRect().top;
    var offsetPosition = elementPosition + window.pageYOffset - offset;

    window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
    });
}

// 阻止表单重复提交
var submittingForms = new Set();
function preventDoubleSubmit(formId) {
    var form = document.getElementById(formId);
    if (!form) return;

    form.addEventListener('submit', function(e) {
        if (submittingForms.has(formId)) {
            e.preventDefault();
            return;
        }

        if (validateForm(this)) {
            submittingForms.add(formId);

            var submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                var originalText = submitButton.innerHTML;
                submitButton.disabled = true;
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 处理中...';

                setTimeout(function() {
                    submitButton.disabled = false;
                    submitButton.innerHTML = originalText;
                    submittingForms.delete(formId);
                }, 3000);
            }
        }
    });
}

// 页面加载完成后初始化
window.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('form[id]').forEach(function(form) {
        preventDoubleSubmit(form.id);
    });
});
