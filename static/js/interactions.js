// 页面加载完成后执行
$(document).ready(function() {
    // 隐藏页面加载动画
    setTimeout(function() {
        $('.page-loading').addClass('hidden');
    }, 500);

    // 初始化工具提示
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    })

    // 初始化弹出框
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'))
    var popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl)
    })

    // 为表格行添加进入动画
    setTimeout(function() {
        $('.modern-table tbody tr').addClass('fade-in-up');
    }, 100);

    // 表单提交加载状态
    $('form').on('submit', function() {
        var submitBtn = $(this).find('button[type="submit"]');
        if (submitBtn.length) {
            submitBtn.prop('disabled', true);
            submitBtn.html('<span class="loader-pulse"></span> 处理中...');
        }
    });

    // 模态框打开动画增强
    $('.modal').on('show.bs.modal', function() {
        $(this).find('.modal-content').addClass('fade-in-up');
    });

    // 为统计卡片添加进入动画
    setTimeout(function() {
        $('.stats-card').each(function(index) {
            setTimeout(() => {
                $(this).addClass('fade-in-up');
            }, index * 100);
        });
    }, 200);

    // 平滑滚动到锚点
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            // 验证targetId不是纯'#'且长度大于1
            if (targetId && targetId !== '#' && targetId.length > 1) {
                try {
                    const targetElement = document.querySelector(targetId);
                    if (targetElement) {
                        targetElement.scrollIntoView({
                            behavior: 'smooth'
                        });
                    }
                } catch (err) {
                    // 捕获选择器语法错误
                    console.warn('无效的选择器:', targetId);
                }
            }
        });
    });

    // 处理表格中的按钮悬停效果
    $('.table-actions button').hover(
        function() {
            $(this).addClass('scale-105');
        },
        function() {
            $(this).removeClass('scale-105');
        }
    );
});

// Toast 消息通知函数
function showToast(type, message, duration = 3000) {
    // 检查是否已存在相同类型的toast，如果有则移除
    $('.toast.show').remove();
    
    // 创建toast元素
    const toast = document.createElement('div');
    toast.className = `toast toast-${type} show`;
    toast.role = 'alert';
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    // 设置toast内容
    let icon = '';
    switch(type) {
        case 'success':
            icon = '<i class="fas fa-check-circle text-success"></i>';
            break;
        case 'error':
            icon = '<i class="fas fa-times-circle text-danger"></i>';
            break;
        case 'warning':
            icon = '<i class="fas fa-exclamation-triangle text-warning"></i>';
            break;
        case 'info':
            icon = '<i class="fas fa-info-circle text-info"></i>';
            break;
    }
    
    toast.innerHTML = `
        ${icon}
        <div class="toast-body">
            ${message}
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
    `;
    
    // 添加到body
    document.body.appendChild(toast);
    
    // 添加动画类
    setTimeout(() => {
        toast.classList.add('show');
    }, 10);
    
    // 设置自动关闭
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            if(toast.parentNode) {
                document.body.removeChild(toast);
            }
        }, 300);
    }, duration);
    
    // 点击关闭按钮
    toast.querySelector('.btn-close').addEventListener('click', function() {
        toast.classList.remove('show');
        setTimeout(() => {
            if(toast.parentNode) {
                document.body.removeChild(toast);
            }
        }, 300);
    });
}

// 骨架屏加载函数
function showSkeleton(target, type = 'text', duration = 1500) {
    const element = $(target);
    const originalContent = element.html();
    const originalStyle = element.attr('style') || '';
    
    // 保存原始内容和样式
    element.data('original-content', originalContent);
    element.data('original-style', originalStyle);
    
    // 根据类型设置骨架屏
    let skeletonHtml = '';
    switch(type) {
        case 'text':
            skeletonHtml = '<div class="skeleton" style="height: 1.2em; margin-bottom: 0.5em;"></div><div class="skeleton" style="height: 1.2em; width: 70%;"></div>';
            break;
        case 'card':
            skeletonHtml = '<div class="skeleton" style="height: 150px; margin-bottom: 1em;"></div><div class="skeleton" style="height: 1.5em; margin-bottom: 0.5em;"></div><div class="skeleton" style="height: 1em; margin-bottom: 0.5em; width: 80%;"></div><div class="skeleton" style="height: 36px; width: 40%;"></div>';
            break;
        case 'list':
            skeletonHtml = '';
            for(let i = 0; i < 5; i++) {
                skeletonHtml += '<div class="flex items-center gap-3 mb-3"><div class="skeleton" style="width: 40px; height: 40px; border-radius: 50%;"></div><div class="flex-1"><div class="skeleton" style="height: 1.2em; margin-bottom: 0.3em;"></div><div class="skeleton" style="height: 0.9em; width: 60%;"></div></div></div>';
            }
            break;
    }
    
    // 应用骨架屏
    element.addClass('overflow-hidden');
    element.html(skeletonHtml);
    
    // 设置自动移除骨架屏
    if(duration > 0) {
        setTimeout(() => {
            hideSkeleton(target);
        }, duration);
    }
}

// 隐藏骨架屏函数
function hideSkeleton(target) {
    const element = $(target);
    const originalContent = element.data('original-content');
    const originalStyle = element.data('original-style');
    
    // 恢复原始内容和样式
    if(originalContent !== undefined) {
        element.html(originalContent);
    }
    
    if(originalStyle !== undefined) {
        element.attr('style', originalStyle);
    } else {
        element.removeAttr('style');
    }
    
    element.removeClass('overflow-hidden');
    
    // 清除数据
    element.removeData('original-content');
    element.removeData('original-style');
}

// 复制到剪贴板函数
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('success', '复制成功');
    }, function() {
        showToast('error', '复制失败');
    });
}

// 数字动画效果函数
function animateNumber(element, targetValue, duration = 1000) {
    const startValue = 0;
    const increment = targetValue / (duration / 16);
    let currentValue = startValue;
    
    const timer = setInterval(function() {
        currentValue += increment;
        if(currentValue >= targetValue) {
            currentValue = targetValue;
            clearInterval(timer);
        }
        element.textContent = Math.floor(currentValue);
    }, 16);
}