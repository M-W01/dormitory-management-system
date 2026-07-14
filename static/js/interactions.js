/* interactions.js - 深色主题交互增强 */

$(document).ready(function() {
    // 1. 页面加载完成后隐藏 .page-loading
    setTimeout(function() {
        $('.page-loading').addClass('hidden');
    }, 500);

    // 初始化工具提示
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // 初始化弹出框
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // 2. 表格行悬停增强
    $('.table tbody tr').each(function() {
        this.style.transition = 'background-color 0.2s ease, box-shadow 0.2s ease';
    });

    // 表格行入场动画
    setTimeout(function() {
        $('.table tbody tr').addClass('fade-in-up');
    }, 100);

    // 3. 按钮点击反馈
    $(document).on('mousedown', '.btn:not(:disabled)', function() {
        $(this).css('transform', 'scale(0.96)');
    }).on('mouseup mouseleave', '.btn:not(:disabled)', function() {
        $(this).css('transform', '');
    });

    // 表单提交加载状态
    $('form').on('submit', function() {
        var submitBtn = $(this).find('button[type="submit"]');
        if (submitBtn.length) {
            submitBtn.prop('disabled', true);
            submitBtn.html('<span class="loader-pulse"></span> 处理中...');
        }
    });

    // 4. 模态框动画增强
    $('.modal').on('show.bs.modal', function() {
        $(this).find('.modal-content').addClass('fade-in-up');
    }).on('hidden.bs.modal', function() {
        $(this).find('.modal-content').removeClass('fade-in-up');
    });

    // 为统计卡片添加进入动画
    setTimeout(function() {
        $('.stats-card').each(function(index) {
            var el = $(this);
            setTimeout(function() {
                el.addClass('fade-in-up');
            }, index * 100);
        });
    }, 200);

    // 5. 表单输入增强 - 聚焦时标签高亮
    $('.form-control').on('focus', function() {
        $(this).closest('.mb-3, .form-group').find('.form-label').css({
            'color': 'var(--accent-primary)',
            'transition': 'color 0.2s ease'
        });
    }).on('blur', function() {
        $(this).closest('.mb-3, .form-group').find('.form-label').css({
            'color': ''
        });
    });

    // 平滑滚动到锚点
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            var targetId = this.getAttribute('href');
            if (targetId && targetId !== '#' && targetId.length > 1) {
                try {
                    var targetElement = document.querySelector(targetId);
                    if (targetElement) {
                        targetElement.scrollIntoView({ behavior: 'smooth' });
                    }
                } catch (err) {
                    console.warn('无效的选择器:', targetId);
                }
            }
        });
    });

    // 处理表格中的按钮悬停效果
    $('.table-actions button').hover(
        function() {
            $(this).css('transform', 'scale(1.05)');
        },
        function() {
            $(this).css('transform', '');
        }
    );
});

// 骨架屏加载函数
function showSkeleton(target, type, duration) {
    var skeletonClass = 'skeleton-loader';
    var content = '';

    switch (type) {
        case 'table':
            content = '<div class="' + skeletonClass + '" style="height: 200px;"></div>';
            break;
        case 'card':
            content = '<div class="' + skeletonClass + '" style="height: 100px;"></div>';
            break;
        case 'text':
            content = '<div class="' + skeletonClass + '" style="height: 20px; width: 80%;"></div>';
            break;
        default:
            content = '<div class="' + skeletonClass + '" style="height: 100px;"></div>';
    }

    $(target).html(content);

    if (duration) {
        setTimeout(function() {
            hideSkeleton(target);
        }, duration);
    }
}

// 隐藏骨架屏函数
function hideSkeleton(target) {
    $(target).find('.skeleton-loader').remove();
}

// 复制到剪贴板函数
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        window.showToast('复制成功', 'success');
    }, function() {
        window.showToast('复制失败', 'error');
    });
}

// 数字动画效果函数
function animateNumber(element, targetValue, duration) {
    duration = duration || 1000;
    var startValue = 0;
    var startTime = null;
    var step = function(timestamp) {
        if (!startTime) startTime = timestamp;
        var progress = Math.min((timestamp - startTime) / duration, 1);
        var currentValue = Math.floor(progress * (targetValue - startValue) + startValue);
        $(element).text(currentValue.toLocaleString());
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}
