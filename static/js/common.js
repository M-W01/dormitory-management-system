// 退出登录功能
function logout() {
    if (confirm('确定要退出登录吗？')) {
        $.ajax({
            url: '/api/admin/logout',
            method: 'POST',
            success: function() {
                window.location.href = '/admin/login';
            },
            error: function() {
                window.location.href = '/admin/login';
            }
        });
    }
}

function doLogout() {
    logout();
}

// 显示消息提示框
function showAlert(message, type = 'success', duration = 3000) {
    // 移除现有的提示框
    const existingAlert = document.querySelector('.custom-alert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    // 创建新的提示框
    const alertContainer = document.getElementById('alert-container');
    const alert = document.createElement('div');
    alert.className = `custom-alert alert-${type} alert-dismissible fade show`;
    alert.setAttribute('role', 'alert');
    
    // 设置不同类型的图标
    let iconClass = 'fas fa-check-circle';
    if (type === 'error') iconClass = 'fas fa-exclamation-circle';
    else if (type === 'warning') iconClass = 'fas fa-exclamation-triangle';
    else if (type === 'info') iconClass = 'fas fa-info-circle';
    
    alert.innerHTML = `
        <div class="alert-icon">
            <i class="${iconClass}"></i>
        </div>
        <div class="alert-content">
            <div class="alert-message">${message}</div>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    alertContainer.appendChild(alert);
    
    // 添加动画类
    setTimeout(() => {
        alert.classList.add('alert-visible');
    }, 10);
    
    // 自动关闭
    if (duration > 0) {
        setTimeout(() => {
            alert.classList.remove('alert-visible');
            setTimeout(() => {
                alert.remove();
            }, 300);
        }, duration);
    }
}

// 表单提交前的验证
function validateForm(form) {
    let isValid = true;
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            isValid = false;
            field.classList.add('is-invalid');
            
            // 添加错误提示
            const errorSpan = document.createElement('div');
            errorSpan.className = 'invalid-feedback';
            errorSpan.textContent = field.dataset.error || '此字段为必填项';
            
            if (!field.nextElementSibling || !field.nextElementSibling.classList.contains('invalid-feedback')) {
                field.parentNode.appendChild(errorSpan);
            }
        } else {
            field.classList.remove('is-invalid');
            const errorSpan = field.parentNode.querySelector('.invalid-feedback');
            if (errorSpan) {
                errorSpan.remove();
            }
        }
    });
    
    return isValid;
}

// 平滑滚动到指定元素
function scrollToElement(element, offset = 0) {
    const elementPosition = element.getBoundingClientRect().top;
    const offsetPosition = elementPosition + window.pageYOffset - offset;
    
    window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
    });
}

// 格式化日期
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}

// 阻止表单重复提交
let submittingForms = new Set();
function preventDoubleSubmit(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    form.addEventListener('submit', function(e) {
        if (submittingForms.has(formId)) {
            e.preventDefault();
            return;
        }
        
        if (validateForm(this)) {
            submittingForms.add(formId);
            
            // 禁用提交按钮
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                const originalText = submitButton.innerHTML;
                submitButton.disabled = true;
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 处理中...';
                
                // 表单提交完成后恢复按钮状态
                setTimeout(() => {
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
    // 为所有带有id的表单初始化防止重复提交
    document.querySelectorAll('form[id]').forEach(form => {
        preventDoubleSubmit(form.id);
    });
    
    // 为所有删除按钮添加确认
    document.querySelectorAll('.delete-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('确定要删除此项吗？此操作不可撤销。')) {
                e.preventDefault();
            }
        });
    });
});