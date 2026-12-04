/**
 * TelcoInsight – Dashboard JavaScript
 * Mengelola sidebar toggle, animasi, dan utilitas umum
 */

document.addEventListener('DOMContentLoaded', function () {

    /* =====================================================
       SIDEBAR TOGGLE
    ===================================================== */
    const sidebar   = document.getElementById('sidebar');
    const overlay   = document.getElementById('sidebarOverlay');
    const toggleBtn = document.getElementById('sidebarToggle');

    function openSidebar() {
        sidebar?.classList.add('show');
        overlay?.classList.add('show');
        document.body.style.overflow = 'hidden';
    }

    function closeSidebar() {
        sidebar?.classList.remove('show');
        overlay?.classList.remove('show');
        document.body.style.overflow = '';
    }

    toggleBtn?.addEventListener('click', function () {
        if (sidebar?.classList.contains('show')) {
            closeSidebar();
        } else {
            openSidebar();
        }
    });

    overlay?.addEventListener('click', closeSidebar);

    // Tutup sidebar saat window melebar ke desktop
    window.addEventListener('resize', function () {
        if (window.innerWidth > 991) {
            closeSidebar();
        }
    });

    /* =====================================================
       DESKTOP SIDEBAR COLLAPSE
    ===================================================== */
    const collapseBtn = document.getElementById('sidebarCollapseBtn');
    if (localStorage.getItem('telcoinsight_sidebar_collapsed') === 'true') {
        document.body.classList.add('sidebar-collapsed');
    }
    collapseBtn?.addEventListener('click', function () {
        document.body.classList.toggle('sidebar-collapsed');
        const isCollapsed = document.body.classList.contains('sidebar-collapsed');
        localStorage.setItem('telcoinsight_sidebar_collapsed', isCollapsed);
        setTimeout(() => window.dispatchEvent(new Event('resize')), 220);
    });

    /* =====================================================
       LIGHT / DARK THEME TOGGLE
    ===================================================== */
    const themeToggle = document.getElementById('themeToggle');
    const themeIcon   = document.getElementById('themeIcon');

    function syncThemeIcon() {
        if (!themeIcon) return;
        const isDark = document.documentElement.classList.contains('dark');
        themeIcon.classList.toggle('fa-sun', isDark);
        themeIcon.classList.toggle('fa-moon', !isDark);
    }
    syncThemeIcon();

    themeToggle?.addEventListener('click', function () {
        const isDark = document.documentElement.classList.toggle('dark');
        localStorage.setItem('telcoinsight_theme', isDark ? 'dark' : 'light');
        syncThemeIcon();
    });

    /* =====================================================
       FULLSCREEN TOGGLE
    ===================================================== */
    const fullscreenBtn = document.getElementById('fullscreenBtn');
    fullscreenBtn?.addEventListener('click', function () {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen?.();
        } else {
            document.exitFullscreen?.();
        }
    });

    /* =====================================================
       AUTO-DISMISS FLASH MESSAGES
    ===================================================== */
    const alerts = document.querySelectorAll('.alert.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert?.close();
        }, 5000);
    });

    /* =====================================================
       ANIMASI MASUK UNTUK KPI CARDS
    ===================================================== */
    const kpiCards = document.querySelectorAll('.kpi-card');
    kpiCards.forEach(function (card, i) {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(function () {
            card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 80 * i);
    });

    /* =====================================================
       ANIMASI MASUK UNTUK CHART CARDS
    ===================================================== */
    const chartCards = document.querySelectorAll('.chart-card');
    chartCards.forEach(function (card, i) {
        card.style.opacity = '0';
        card.style.transform = 'translateY(16px)';
        setTimeout(function () {
            card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 60 * i + 200);
    });

    /* =====================================================
       PLOTLY GLOBAL CONFIG
    ===================================================== */
    // Override Plotly default locale
    if (typeof Plotly !== 'undefined') {
        window.plotlyConfig = {
            responsive: true,
            displayModeBar: true,
            modeBarButtonsToRemove: ['select2d', 'lasso2d', 'autoScale2d'],
            toImageButtonOptions: {
                format: 'png',
                scale: 2,
                filename: 'telcoinsight_chart'
            },
            locale: 'id'
        };
    }

    /* =====================================================
       TOOLTIP INITIALIZATION (Bootstrap)
    ===================================================== */
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(function (el) {
        new bootstrap.Tooltip(el);
    });

    /* =====================================================
       NUMBER COUNTER ANIMATION
    ===================================================== */
    function animateCounter(el, target, duration) {
        const isDecimal = String(target).includes('.');
        const decimals = isDecimal ? String(target).split('.')[1].length : 0;
        let start = 0;
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
            const value = start + eased * (target - start);

            el.textContent = isDecimal
                ? value.toFixed(decimals)
                : Math.round(value).toLocaleString('id-ID');

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }
        requestAnimationFrame(update);
    }

    // Animasikan KPI values saat halaman load
    document.querySelectorAll('.kpi-value[data-count]').forEach(function (el) {
        const target = parseFloat(el.dataset.count);
        if (!isNaN(target)) {
            animateCounter(el, target, 1200);
        }
    });

    /* =====================================================
       ACTIVE NAV LINK HIGHLIGHT
    ===================================================== */
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar-nav .nav-link').forEach(function (link) {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

});

/* =====================================================
   UTILITY FUNCTIONS (global)
===================================================== */

/**
 * Format angka menjadi format Indonesia
 */
function formatNumber(num, decimals = 0) {
    return num.toLocaleString('id-ID', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}

/**
 * Tampilkan toast notification
 */
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    const id = 'toast_' + Date.now();
    const html = `
        <div id="${id}" class="toast align-items-center text-bg-${type} border-0 show" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    toastContainer.insertAdjacentHTML('beforeend', html);
    setTimeout(function () {
        document.getElementById(id)?.remove();
    }, 4000);
}

function createToastContainer() {
    const div = document.createElement('div');
    div.id = 'toastContainer';
    div.style.cssText = 'position:fixed;bottom:20px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:8px;';
    document.body.appendChild(div);
    return div;
}

/**
 * Konfirmasi sebelum aksi berbahaya
 */
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}
