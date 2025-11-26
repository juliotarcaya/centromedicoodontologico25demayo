/**
 * Dashboard JavaScript - Sistema de Historias Clínicas Odontológicas
 * Version: 2.0.0
 * Features: Dark Mode, Quick Search, CountUp Animations, Keyboard Shortcuts
 */

// ============================================================================
// MODO OSCURO CON PERSISTENCIA
// ============================================================================

class DarkModeManager {
    constructor() {
        this.toggle = document.getElementById('darkModeToggle');
        this.currentTheme = localStorage.getItem('theme') || 'light';
        this.init();
    }

    init() {
        // Aplicar tema guardado
        this.applyTheme(this.currentTheme);

        // Event listener para el toggle
        if (this.toggle) {
            this.toggle.addEventListener('click', () => this.toggleTheme());
        }
    }

    applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        this.currentTheme = theme;
    }

    toggleTheme() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.applyTheme(newTheme);
    }
}

// ============================================================================
// BÚSQUEDA RÁPIDA CON AUTOCOMPLETADO
// ============================================================================

class QuickSearchManager {
    constructor() {
        this.modal = document.getElementById('quickSearch');
        this.input = document.getElementById('quickSearchInput');
        this.results = document.getElementById('quickSearchResults');
        this.trigger = document.getElementById('searchTrigger');
        this.isOpen = false;
        this.selectedIndex = 0;

        // Datos de ejemplo (reemplazar con API real)
        this.searchData = [
            { type: 'paciente', icon: 'user', title: 'Juan Pérez', subtitle: 'DNI: 12345678', url: '/pacientes/1' },
            { type: 'paciente', icon: 'user', title: 'María García', subtitle: 'DNI: 87654321', url: '/pacientes/2' },
            { type: 'cita', icon: 'calendar', title: 'Cita: Juan Pérez', subtitle: 'Hoy 10:00 AM', url: '/turnos/1' },
            { type: 'cita', icon: 'calendar', title: 'Cita: María García', subtitle: 'Mañana 3:00 PM', url: '/turnos/2' },
            { type: 'tratamiento', icon: 'clipboard-list', title: 'Ortodoncia - Juan Pérez', subtitle: 'En progreso', url: '/tratamientos/1' },
        ];

        this.init();
    }

    init() {
        // Event listeners
        if (this.trigger) {
            this.trigger.addEventListener('click', () => this.open());
        }

        if (this.input) {
            this.input.addEventListener('input', (e) => this.search(e.target.value));
            this.input.addEventListener('keydown', (e) => this.handleKeyboard(e));
        }

        if (this.modal) {
            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) {
                    this.close();
                }
            });
        }

        // Atajos de teclado globales
        document.addEventListener('keydown', (e) => {
            // Ctrl+K o Cmd+K para abrir búsqueda
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                this.open();
            }

            // ESC para cerrar
            if (e.key === 'Escape' && this.isOpen) {
                this.close();
            }
        });
    }

    open() {
        this.modal.classList.add('active');
        this.isOpen = true;
        this.input.focus();
        this.input.value = '';
        this.showEmptyState();
    }

    close() {
        this.modal.classList.remove('active');
        this.isOpen = false;
        this.input.value = '';
    }

    search(query) {
        if (!query.trim()) {
            this.showEmptyState();
            return;
        }

        const filteredResults = this.searchData.filter(item =>
            item.title.toLowerCase().includes(query.toLowerCase()) ||
            item.subtitle.toLowerCase().includes(query.toLowerCase())
        );

        this.renderResults(filteredResults);
    }

    showEmptyState() {
        this.results.innerHTML = `
            <div class="quick-search__empty">
                <i data-lucide="search" class="w-12 h-12 mx-auto mb-3 text-gray-300"></i>
                <p class="text-sm">Escribe para buscar...</p>
            </div>
        `;
        lucide.createIcons();
    }

    renderResults(results) {
        if (results.length === 0) {
            this.results.innerHTML = `
                <div class="quick-search__empty">
                    <i data-lucide="search-x" class="w-12 h-12 mx-auto mb-3 text-gray-300"></i>
                    <p class="text-sm">No se encontraron resultados</p>
                </div>
            `;
            lucide.createIcons();
            return;
        }

        this.selectedIndex = 0;
        this.results.innerHTML = results.map((item, index) => `
            <a href="${item.url}" class="quick-search__item ${index === 0 ? 'selected' : ''}" data-index="${index}">
                <div class="quick-search__icon">
                    <i data-lucide="${item.icon}" class="w-5 h-5"></i>
                </div>
                <div class="flex-1">
                    <p class="font-medium text-gray-900">${this.highlightMatch(item.title, this.input.value)}</p>
                    <p class="text-sm text-gray-500">${item.subtitle}</p>
                </div>
                <span class="text-xs text-gray-400">${this.getTypeLabel(item.type)}</span>
            </a>
        `).join('');

        lucide.createIcons();

        // Event listeners para los resultados
        this.results.querySelectorAll('.quick-search__item').forEach(item => {
            item.addEventListener('mouseenter', () => {
                this.selectItem(parseInt(item.dataset.index));
            });
        });
    }

    highlightMatch(text, query) {
        if (!query) return text;
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<mark class="bg-yellow-200">$1</mark>');
    }

    getTypeLabel(type) {
        const labels = {
            'paciente': 'Paciente',
            'cita': 'Cita',
            'tratamiento': 'Tratamiento'
        };
        return labels[type] || type;
    }

    handleKeyboard(e) {
        const items = this.results.querySelectorAll('.quick-search__item');
        if (items.length === 0) return;

        switch (e.key) {
            case 'ArrowDown':
                e.preventDefault();
                this.selectedIndex = (this.selectedIndex + 1) % items.length;
                this.selectItem(this.selectedIndex);
                break;

            case 'ArrowUp':
                e.preventDefault();
                this.selectedIndex = (this.selectedIndex - 1 + items.length) % items.length;
                this.selectItem(this.selectedIndex);
                break;

            case 'Enter':
                e.preventDefault();
                items[this.selectedIndex]?.click();
                break;
        }
    }

    selectItem(index) {
        this.results.querySelectorAll('.quick-search__item').forEach((item, i) => {
            item.classList.toggle('selected', i === index);
        });
        this.selectedIndex = index;
    }
}

// ============================================================================
// ANIMACIONES COUNTUP PARA MÉTRICAS
// ============================================================================

class CountUpAnimator {
    constructor() {
        this.elements = document.querySelectorAll('[data-countup]');
        this.init();
    }

    init() {
        // Observar cuando los elementos entran en viewport
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !entry.target.dataset.animated) {
                    this.animate(entry.target);
                    entry.target.dataset.animated = 'true';
                }
            });
        }, { threshold: 0.5 });

        this.elements.forEach(el => observer.observe(el));
    }

    animate(element) {
        const target = parseInt(element.dataset.countup) || 0;
        const duration = 2000; // 2 segundos
        const start = 0;
        const startTime = performance.now();

        const easeOutQuad = (t) => t * (2 - t);

        const updateCount = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const easedProgress = easeOutQuad(progress);
            const current = Math.floor(easedProgress * target);

            element.textContent = this.formatNumber(current);

            if (progress < 1) {
                requestAnimationFrame(updateCount);
            } else {
                element.textContent = this.formatNumber(target);
            }
        };

        requestAnimationFrame(updateCount);
    }

    formatNumber(num) {
        return num.toLocaleString('es-ES');
    }

    // Método para actualizar valores dinámicamente
    update(element, newValue) {
        element.dataset.countup = newValue;
        element.dataset.animated = 'false';
        this.animate(element);
    }
}

// ============================================================================
// GESTOR DE TOOLTIPS DINÁMICOS
// ============================================================================

class TooltipManager {
    constructor() {
        this.tooltips = document.querySelectorAll('.tooltip');
        this.init();
    }

    init() {
        // Los tooltips se manejan con CSS :hover
        // Pero podemos agregar funcionalidad adicional si es necesario
        this.tooltips.forEach(tooltip => {
            const content = tooltip.querySelector('.tooltip__content');
            if (content) {
                // Ajustar posición si se sale de la pantalla
                tooltip.addEventListener('mouseenter', () => {
                    const rect = content.getBoundingClientRect();
                    if (rect.left < 0) {
                        content.style.left = '0';
                        content.style.transform = 'translateX(0)';
                    }
                    if (rect.right > window.innerWidth) {
                        content.style.left = 'auto';
                        content.style.right = '0';
                        content.style.transform = 'translateX(0)';
                    }
                });
            }
        });
    }
}

// ============================================================================
// CARGA DE ESTADÍSTICAS REALES (ASYNC)
// ============================================================================

class StatsLoader {
    constructor() {
        this.apiUrl = '/api'; // Ajustar según tu API
        this.init();
    }

    async init() {
        try {
            await this.loadStats();
        } catch (error) {
            console.error('Error cargando estadísticas:', error);
            this.showError();
        }
    }

    async loadStats() {
        // Mostrar skeletons mientras carga
        this.showSkeletons();

        try {
            const token = localStorage.getItem('token');
            if (!token) {
                throw new Error('No hay token de autenticación');
            }

            // Fetch real de estadísticas desde la API
            const [pacientesRes, citasRes] = await Promise.all([
                fetch('/api/pacientes/estadisticas', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                }),
                fetch('/api/citas/estadisticas', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                })
            ]);

            if (!pacientesRes.ok || !citasRes.ok) {
                throw new Error('Error al cargar estadísticas');
            }

            const pacientesData = await pacientesRes.json();
            const citasData = await citasRes.json();

            // Mapear datos reales
            const stats = {
                pacientes: pacientesData.total,
                pacientesActivos: pacientesData.activos,
                nuevosEsteMes: pacientesData.nuevos_mes,
                citasHoy: citasData.hoy,
                citasPendientesHoy: citasData.pendientes,
                citasTotal: citasData.total,
                citasEsteMes: citasData.este_mes
            };

            // Actualizar valores
            this.updateStats(stats);
        } catch (error) {
            console.error('Error cargando estadísticas:', error);
            this.showError();
        }
    }

    showSkeletons() {
        document.querySelectorAll('[data-countup]').forEach(el => {
            const skeleton = document.createElement('div');
            skeleton.className = 'skeleton skeleton-text';
            skeleton.style.height = el.offsetHeight + 'px';
            el.style.display = 'none';
            el.parentNode.insertBefore(skeleton, el);
        });
    }

    updateStats(stats) {
        // Remover skeletons
        document.querySelectorAll('.skeleton').forEach(sk => sk.remove());
        document.querySelectorAll('[data-countup]').forEach(el => {
            el.style.display = '';
        });

        // Actualizar valores con animación
        const animator = new CountUpAnimator();

        // Obtener todos los elementos con data-countup en orden
        const countupElements = document.querySelectorAll('[data-countup]');

        if (countupElements.length >= 4) {
            // Tarjeta 1: Pacientes Registrados
            countupElements[0].dataset.countup = stats.pacientes;
            animator.animate(countupElements[0]);

            // Tarjeta 2: Citas de Hoy
            countupElements[1].dataset.countup = stats.citasHoy;
            animator.animate(countupElements[1]);

            // Subtexto de citas pendientes
            if (countupElements[2]) {
                countupElements[2].dataset.countup = stats.citasPendientesHoy;
                animator.animate(countupElements[2]);
            }

            // Tarjeta 3: Tratamientos (usar total de citas del mes como proxy)
            if (countupElements[3]) {
                countupElements[3].dataset.countup = stats.citasEsteMes;
                animator.animate(countupElements[3]);
            }

            // Tarjeta 4: Tratamientos en progreso (usar citas del mes)
            if (countupElements[4]) {
                countupElements[4].dataset.countup = Math.floor(stats.citasEsteMes / 2);
                animator.animate(countupElements[4]);
            }

            // Tarjeta 5: Ingresos (calcular estimado)
            if (countupElements[5]) {
                const ingresoEstimado = stats.citasEsteMes * 2000; // $2000 por cita promedio
                countupElements[5].dataset.countup = ingresoEstimado;
                animator.animate(countupElements[5]);
            }
        }
    }

    showError() {
        console.warn('No se pudieron cargar las estadísticas en tiempo real');
    }
}

// ============================================================================
// NOTIFICACIONES TOAST
// ============================================================================

class ToastNotifications {
    constructor() {
        this.container = this.createContainer();
    }

    createContainer() {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'fixed top-4 right-4 z-50 space-y-2';
            document.body.appendChild(container);
        }
        return container;
    }

    show(message, type = 'info', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `alert alert--${type} flex items-center gap-2 shadow-lg animate-fade-in`;

        const icons = {
            success: 'check-circle',
            error: 'alert-circle',
            warning: 'alert-triangle',
            info: 'info'
        };

        toast.innerHTML = `
            <i data-lucide="${icons[type]}" class="w-5 h-5"></i>
            <span>${message}</span>
        `;

        this.container.appendChild(toast);
        lucide.createIcons();

        // Auto-remover después de duration
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }
}

// ============================================================================
// GESTOR DE AGENDA DEL DÍA
// ============================================================================

class AgendaDiaManager {
    constructor() {
        this.diaOffset = 0; // 0=hoy, 1=mañana, 2=pasado
        this.profesionalId = null;
        this.token = localStorage.getItem('token');

        // Número de WhatsApp de la clínica (configuración)
        this.WHATSAPP_CLINICA = '5493516313549';

        // Referencias DOM
        this.listaCitas = document.getElementById('listaCitas');
        this.filtroProfesional = document.getElementById('filtroProfesional');
        this.btnHoy = document.getElementById('btnHoy');
        this.btnManana = document.getElementById('btnManana');
        this.btnPasado = document.getElementById('btnPasado');

        this.init();
    }

    async init() {
        if (!this.listaCitas) return; // Si no existe el elemento, no inicializar

        await this.cargarProfesionales();
        await this.cargarCitas();
        this.setupEventListeners();
    }

    async cargarProfesionales() {
        try {
            const response = await fetch('/api/profesionales', {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (!response.ok) throw new Error('Error al cargar profesionales');

            const profesionales = await response.json();

            // Llenar el select
            profesionales.forEach(prof => {
                const option = document.createElement('option');
                option.value = prof.id;
                option.textContent = `${prof.nombre} ${prof.apellido}${prof.especialidad ? ' - ' + prof.especialidad : ''}`;
                this.filtroProfesional.appendChild(option);
            });
        } catch (error) {
            console.error('Error cargando profesionales:', error);
        }
    }

    async cargarCitas() {
        try {
            const fecha = this.calcularFecha(this.diaOffset);
            let url = `/api/citas?fecha_desde=${fecha}&fecha_hasta=${fecha}&limit=50`;

            if (this.profesionalId) {
                url += `&profesional_id=${this.profesionalId}`;
            }

            const response = await fetch(url, {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (!response.ok) throw new Error('Error al cargar citas');

            const citas = await response.json();
            this.renderCitas(citas);
        } catch (error) {
            console.error('Error cargando citas:', error);
            this.mostrarError();
        }
    }

    renderCitas(citas) {
        if (citas.length === 0) {
            this.listaCitas.innerHTML = `
                <div class="empty-state">
                    <i data-lucide="calendar-x" class="empty-state-icon"></i>
                    <p class="text-gray-500 font-medium mb-4">No hay citas programadas</p>
                    <a href="/turnos" class="btn-modern btn-primary-modern inline-flex items-center gap-2">
                        <i data-lucide="plus" class="w-4 h-4"></i>
                        Agendar cita
                    </a>
                </div>
            `;
            lucide.createIcons();
            return;
        }

        this.listaCitas.innerHTML = citas.map(cita => this.renderCitaCard(cita)).join('');
        lucide.createIcons();
    }

    renderCitaCard(cita) {
        const fecha = new Date(cita.fecha_hora);
        const horaInicio = fecha.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });

        const fechaFin = new Date(fecha.getTime() + cita.duracion_minutos * 60000);
        const horaFin = fechaFin.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });

        // Normalizar estado
        const estadoNormalizado = cita.estado.toLowerCase().replace(' ', '_');

        // Obtener emoji de estado
        const estadoEmoji = {
            'pendiente': '🟡',
            'confirmada': '🔵',
            'en_curso': '🟢',
            'completada': '✅',
            'cancelada': '🔴',
            'no_asistio': '⚫'
        }[estadoNormalizado] || '⚪';

        // Obtener texto de estado
        const estadoTexto = {
            'pendiente': 'Pendiente',
            'confirmada': 'Confirmada',
            'en_curso': 'En Curso',
            'completada': 'Completada',
            'cancelada': 'Cancelada',
            'no_asistio': 'No Asistió'
        }[estadoNormalizado] || cita.estado;

        return `
            <div class="cita-card estado-${estadoNormalizado}">
                <div class="flex items-start justify-between gap-3 mb-3">
                    <div class="flex items-center gap-3 flex-1">
                        <div class="h-12 w-12 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-lg flex-shrink-0">
                            <i data-lucide="user" class="w-6 h-6 text-white"></i>
                        </div>
                        <div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 text-base truncate">${cita.paciente_nombre || 'Paciente desconocido'}</p>
                            <p class="text-sm text-gray-600 font-medium">
                                <i data-lucide="clock" class="w-4 h-4 inline mr-1"></i>
                                ${horaInicio} - ${horaFin}
                            </p>
                        </div>
                    </div>
                    <span class="badge-estado ${estadoNormalizado} flex-shrink-0">
                        ${estadoEmoji} ${estadoTexto}
                    </span>
                </div>

                <div class="space-y-2 mb-3">
                    <p class="text-sm text-gray-700 flex items-center gap-2">
                        <i data-lucide="stethoscope" class="w-4 h-4 text-gray-400"></i>
                        <span class="font-medium">${cita.profesional_nombre || 'Profesional no asignado'}</span>
                    </p>
                    ${cita.motivo ? `
                    <p class="text-sm text-gray-700 flex items-center gap-2">
                        <i data-lucide="clipboard-list" class="w-4 h-4 text-gray-400"></i>
                        <span>${cita.motivo}</span>
                    </p>
                    ` : ''}
                </div>

                <!-- Botones de comunicación -->
                ${this.renderBotonesComunicacion(cita)}
            </div>
        `;
    }

    renderBotonesComunicacion(cita) {
        // Escapar comillas simples en los nombres y motivo para evitar errores en onclick
        const pacienteNombre = (cita.paciente_nombre || '').replace(/'/g, "\\'");
        const profesionalNombre = (cita.profesional_nombre || '').replace(/'/g, "\\'");
        const motivo = (cita.motivo || '').replace(/'/g, "\\'");

        return `
            <div class="flex gap-2 pt-3 border-t border-gray-200">
                <button onclick="window.dashboard.agendaDia.contactarWhatsApp(${cita.paciente_id}, '${pacienteNombre}', '${cita.fecha_hora}', '${profesionalNombre}', '${motivo}')"
                    class="btn-comunicacion btn-whatsapp flex-1">
                    <i data-lucide="message-circle" class="w-4 h-4"></i>
                    WhatsApp
                </button>
                <button onclick="window.dashboard.agendaDia.contactarEmail(${cita.paciente_id}, '${pacienteNombre}', '${cita.fecha_hora}')"
                    class="btn-comunicacion btn-email flex-1">
                    <i data-lucide="mail" class="w-4 h-4"></i>
                    Email
                </button>
            </div>
        `;
    }

    async contactarWhatsApp(pacienteId, pacienteNombre, fechaHora, profesionalNombre, motivo) {
        try {
            // Obtener datos completos del paciente
            const response = await fetch(`/api/pacientes/${pacienteId}`, {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (!response.ok) throw new Error('Error al obtener datos del paciente');

            const paciente = await response.json();

            // Validar que el paciente tenga teléfono
            if (!paciente.telefono) {
                window.dashboard.toast.show('El paciente no tiene teléfono registrado', 'warning');
                return;
            }

            // Normalizar el teléfono del paciente
            const telefonoNormalizado = this.normalizarTelefonoArgentina(paciente.telefono);

            if (!telefonoNormalizado) {
                window.dashboard.toast.show('Formato de teléfono inválido', 'error');
                return;
            }

            // Formatear fecha y hora
            const fecha = new Date(fechaHora);
            const opciones = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
            const fechaLarga = fecha.toLocaleDateString('es-ES', opciones);
            const horaTexto = fecha.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });

            // Mensaje de recordatorio amigable para el paciente
            let mensaje = `Hola ${pacienteNombre} 👋\n\n`;
            mensaje += `Le recordamos su cita programada:\n\n`;
            mensaje += `📅 *Fecha:* ${fechaLarga.charAt(0).toUpperCase() + fechaLarga.slice(1)}\n`;
            mensaje += `🕒 *Hora:* ${horaTexto} hs\n`;

            if (profesionalNombre) {
                mensaje += `👨‍⚕️ *Profesional:* ${profesionalNombre}\n`;
            }

            if (motivo) {
                mensaje += `🦷 *Motivo:* ${motivo}\n`;
            }

            mensaje += `\n📍 *Clínica Odontológica*\n`;
            mensaje += `📞 ${this.WHATSAPP_CLINICA}\n\n`;
            mensaje += `Por favor confirme su asistencia.\n`;
            mensaje += `¡Le esperamos! 😊`;

            // Abrir WhatsApp con el chat del PACIENTE
            const url = `https://wa.me/${telefonoNormalizado}?text=${encodeURIComponent(mensaje)}`;

            console.log('WhatsApp URL:', url); // Debug
            console.log('Teléfono paciente:', telefonoNormalizado); // Debug
            window.open(url, '_blank');

            // Mostrar confirmación
            window.dashboard.toast.show(`Abriendo WhatsApp con ${pacienteNombre}`, 'success');
        } catch (error) {
            console.error('Error contactando por WhatsApp:', error);
            window.dashboard.toast.show('Error al abrir WhatsApp', 'error');
        }
    }

    normalizarTelefonoArgentina(telefono) {
        if (!telefono) return null;

        // Limpiar: quitar todo excepto números
        let limpio = telefono.replace(/\D/g, '');

        if (!limpio) return null;

        // Si ya tiene código de país completo (549 + área + número)
        if (limpio.startsWith('549') && limpio.length >= 12) {
            return limpio;
        }

        // Si empieza con 54 pero no tiene el 9, agregarlo
        if (limpio.startsWith('54') && limpio.length >= 11) {
            // Insertar el 9 después del 54
            return '549' + limpio.substring(2);
        }

        // Si empieza con 15 (formato viejo de celular argentino), quitarlo
        if (limpio.startsWith('15')) {
            limpio = limpio.substring(2);
        }

        // Si el número tiene 10 dígitos (formato sin código de país)
        // Ejemplo: 3512313616 -> 5493512313616
        if (limpio.length === 10) {
            return '549' + limpio;
        }

        // Si el número tiene menos de 10 dígitos, agregar 9 y el código de país
        if (limpio.length < 10) {
            return '549' + limpio;
        }

        // Default: agregar código de país Argentina + 9 para celular
        return '549' + limpio;
    }

    async contactarEmail(pacienteId, pacienteNombre, fechaHora) {
        try {
            const response = await fetch(`/api/pacientes/${pacienteId}`, {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            if (!response.ok) throw new Error('Error al obtener datos del paciente');

            const paciente = await response.json();

            if (!paciente.email) {
                window.dashboard.toast.show('El paciente no tiene email registrado', 'warning');
                return;
            }

            const fecha = new Date(fechaHora);
            const fechaTexto = fecha.toLocaleDateString('es-ES', { day: '2-digit', month: '2-digit', year: 'numeric' });
            const horaTexto = fecha.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });

            const asunto = 'Recordatorio de Cita - Clínica Odontológica';
            const cuerpo = `Estimado/a ${pacienteNombre},\n\nLe recordamos que tiene una cita programada para el día ${fechaTexto} a las ${horaTexto}.\n\nPor favor, confirme su asistencia.\n\nSaludos cordiales,\nClínica Odontológica`;

            const url = `mailto:${paciente.email}?subject=${encodeURIComponent(asunto)}&body=${encodeURIComponent(cuerpo)}`;

            window.location.href = url;
        } catch (error) {
            console.error('Error contactando por email:', error);
            window.dashboard.toast.show('Error al abrir cliente de email', 'error');
        }
    }

    calcularFecha(offset) {
        const fecha = new Date();
        fecha.setDate(fecha.getDate() + offset);
        return fecha.toISOString().split('T')[0]; // YYYY-MM-DD
    }

    setupEventListeners() {
        // Botones de día
        [this.btnHoy, this.btnManana, this.btnPasado].forEach(btn => {
            if (btn) {
                btn.addEventListener('click', async (e) => {
                    // Remover active de todos
                    document.querySelectorAll('.btn-filter-dia').forEach(b => b.classList.remove('active'));
                    // Agregar active al clickeado
                    btn.classList.add('active');

                    // Actualizar offset
                    this.diaOffset = parseInt(btn.dataset.offset);

                    // Recargar citas
                    await this.cargarCitas();
                });
            }
        });

        // Select de profesional
        if (this.filtroProfesional) {
            this.filtroProfesional.addEventListener('change', async (e) => {
                this.profesionalId = e.target.value || null;
                await this.cargarCitas();
            });
        }
    }

    mostrarError() {
        this.listaCitas.innerHTML = `
            <div class="empty-state">
                <i data-lucide="alert-circle" class="empty-state-icon text-danger"></i>
                <p class="text-gray-500 font-medium">Error al cargar las citas</p>
            </div>
        `;
        lucide.createIcons();
    }
}

// ============================================================================
// INICIALIZACIÓN GLOBAL
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Inicializar todos los módulos
    const darkMode = new DarkModeManager();
    const quickSearch = new QuickSearchManager();
    const countUp = new CountUpAnimator();
    const tooltips = new TooltipManager();
    const statsLoader = new StatsLoader();
    const toast = new ToastNotifications();
    const agendaDia = new AgendaDiaManager();

    // Hacer disponible globalmente para usar en otros scripts
    window.dashboard = {
        darkMode,
        quickSearch,
        countUp,
        tooltips,
        toast,
        agendaDia
    };

    // Reinicializar iconos de Lucide después de cargas dinámicas
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }

    // Log de inicialización
    console.log('✅ Dashboard 2025 inicializado correctamente');
    console.log('📊 Módulos activos:', Object.keys(window.dashboard));
});

// ============================================================================
// UTILIDADES GLOBALES
// ============================================================================

/**
 * Formatear números con separadores de miles
 */
function formatNumber(num) {
    return new Intl.NumberFormat('es-ES').format(num);
}

/**
 * Formatear moneda
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('es-ES', {
        style: 'currency',
        currency: 'ARS'
    }).format(amount);
}

/**
 * Formatear fechas relativas
 */
function formatRelativeTime(date) {
    const now = new Date();
    const diff = now - new Date(date);
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    if (minutes < 1) return 'Ahora';
    if (minutes < 60) return `Hace ${minutes} min`;
    if (hours < 24) return `Hace ${hours} h`;
    if (days < 7) return `Hace ${days} días`;
    return new Date(date).toLocaleDateString('es-ES');
}

// Exportar utilidades
window.utils = {
    formatNumber,
    formatCurrency,
    formatRelativeTime
};
