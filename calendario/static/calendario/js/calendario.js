// calendario/static/calendario/js/calendario.js

document.addEventListener('DOMContentLoaded', function() {
    // Estado global de la aplicación
    const appState = {
        isLoading: false,
        currentFilters: {},
        calendarInitialized: false,
        isCalendarPage: false
    };

    // Variables globales
    let calendar = null;

    // Detectar si estamos en una página que requiere el calendario
    function detectarContexto() {
        const calendarEl = document.getElementById('calendar');
        const isCalendarPage = !!calendarEl;

        appState.isCalendarPage = isCalendarPage;
        return isCalendarPage;
    }

    // Inicializar FullCalendar solo si estamos en la página correcta
    function inicializarCalendario() {
        // Verificar si estamos en una página que necesita el calendario
        if (!detectarContexto()) {
            console.log('No es una página de calendario, omitiendo inicialización');
            return null;
        }

        const calendarEl = document.getElementById('calendar');

        if (!calendarEl) {
            console.error('Elemento del calendario no encontrado');
            return null;
        }

        console.log('Inicializando calendario...');

        calendar = new FullCalendar.Calendar(calendarEl, {
            locale: 'es',
            initialView: 'dayGridMonth',
            headerToolbar: {
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek,timeGridDay,listWeek'
            },
            buttonText: {
                today: 'Hoy',
                month: 'Mes',
                week: 'Semana',
                day: 'Día',
                list: 'Agenda'
            },
            events: function(fetchInfo, successCallback, failureCallback) {
                // Obtener filtros actuales
                const filtrosActivos = obtenerFiltrosActuales();

                // Hacer petición a la API con los filtros actuales
                fetch(`/calendario/api/eventos/?start=${fetchInfo.start.toISOString()}&end=${fetchInfo.end.toISOString()}`)
                    .then(response => {
                        if (!response.ok) {
                            throw new Error('Error en la respuesta del servidor');
                        }
                        return response.json();
                    })
                    .then(data => {
                        // El servidor ya aplica los filtros, pero por seguridad filtramos también en cliente
                        const eventosFiltrados = data.filter(evento => {
                            const tipo = evento.extendedProps?.tipo;
                            switch(tipo) {
                                case 'personal': return filtrosActivos.personales;
                                case 'deporte': return filtrosActivos.deportes;
                                case 'psicologia': return filtrosActivos.psicologia;
                                case 'psu': return filtrosActivos.psu;
                                case 'cad': return filtrosActivos.cad;
                                default: return true;
                            }
                        });
                        successCallback(eventosFiltrados);
                    })
                    .catch(error => {
                        console.error('Error cargando eventos:', error);
                        mostrarNotificacion('Error al cargar eventos. Por favor, recarga la página.', 'error');
                        failureCallback(error);
                    });
            },
            loading: function(isLoading) {
                appState.isLoading = isLoading;
                toggleLoadingState(isLoading);
            },
            eventClick: function(info) {
                info.jsEvent.preventDefault();
                mostrarDetallesEvento(info.event);
            },
            dateClick: function(info) {
                crearEventoRapido(info.date);
            },
            eventDidMount: function(info) {
                personalizarEvento(info);
            },
            eventMouseEnter: function(info) {
                resaltarEvento(info.el, true);
            },
            eventMouseLeave: function(info) {
                resaltarEvento(info.el, false);
            },
            select: function(info) {
                crearEventoEnRango(info.start, info.end);
            },
            editable: true,
            selectable: true,
            selectMirror: true,
            dayMaxEvents: true,
            weekends: true,
            firstDay: 1, // Lunes como primer día
            businessHours: {
                daysOfWeek: [1, 2, 3, 4, 5],
                startTime: '08:00',
                endTime: '20:00',
            },
            allDaySlot: true,
            slotMinTime: '06:00',
            slotMaxTime: '22:00',
            height: 'auto',
            contentHeight: 'auto',
            handleWindowResize: true,
            windowResize: function(view) {
                adaptarVistaResponsive(view);
            },
            eventDrop: function(info) {
                actualizarEventoDragDrop(info.event, info.oldEvent);
            },
            eventResize: function(info) {
                actualizarEventoResize(info.event, info.oldEvent);
            }
        });

        calendar.render();
        appState.calendarInitialized = true;

        // Inicializar componentes específicos del calendario
        inicializarComponentesCalendario();

        console.log('Calendario inicializado correctamente');
        return calendar;
    }

    // Obtener filtros actuales del DOM
    function obtenerFiltrosActuales() {
        // Obtener elementos de manera más robusta
        const getCheckboxState = (id) => {
            const element = document.getElementById(id);
            return element ? element.checked : true; // Default true si no existe
        };

        return {
            'deportes': getCheckboxState('filter-deportes'),
            'psicologia': getCheckboxState('filter-psicologia'),
            'psu': getCheckboxState('filter-psu'),
            'cad': getCheckboxState('filter-cad'),
            'personales': getCheckboxState('filter-personales')
        };
    }

    // Inicializar solo componentes relacionados con el calendario
    function inicializarComponentesCalendario() {
        // ===== SISTEMA DE NAVEGACIÓN MEJORADO =====
        const navPrev = document.getElementById('prev-date');
        const navNext = document.getElementById('next-date');
        const navToday = document.getElementById('today-btn');

        if (navPrev) {
            navPrev.addEventListener('click', function() {
                if (calendar) {
                    calendar.prev();
                    actualizarFechaDisplay();
                    animarNavegacion('prev');
                }
            });
        }

        if (navNext) {
            navNext.addEventListener('click', function() {
                if (calendar) {
                    calendar.next();
                    actualizarFechaDisplay();
                    animarNavegacion('next');
                }
            });
        }

        if (navToday) {
            navToday.addEventListener('click', function() {
                if (calendar) {
                    calendar.today();
                    actualizarFechaDisplay();
                    animarNavegacion('today');
                }
            });
        }

        // ===== SISTEMA DE FILTROS AVANZADO =====
        inicializarSistemaFiltros();

        // ===== SISTEMA DE MODAL MEJORADO =====
        inicializarSistemaModal();

        // Cargar filtros guardados
        cargarFiltrosGuardados();
    }

    // Inicializar sistema de filtros solo si existe
    function inicializarSistemaFiltros() {
        const filterToggle = document.getElementById('filter-toggle');
        const filterMenu = document.getElementById('filter-menu');
        const applyFilters = document.getElementById('apply-filters');
        const resetFilters = document.getElementById('reset-filters');

        if (!filterToggle || !filterMenu) {
            return; // No hay sistema de filtros en esta página
        }

        // Cerrar menú de filtros al hacer clic fuera
        document.addEventListener('click', function(event) {
            if (!filterMenu.contains(event.target) && !filterToggle.contains(event.target)) {
                filterMenu.style.display = 'none';
            }
        });

        filterToggle.addEventListener('click', function(event) {
            event.stopPropagation();
            filterMenu.style.display = filterMenu.style.display === 'block' ? 'none' : 'block';
        });

        if (applyFilters) {
            applyFilters.addEventListener('click', function() {
                aplicarFiltros();
                filterMenu.style.display = 'none';
                mostrarNotificacion('Filtros aplicados correctamente', 'success');
            });
        }

        if (resetFilters) {
            resetFilters.addEventListener('click', function() {
                resetearFiltros();
                mostrarNotificacion('Filtros restablecidos', 'info');
            });
        }
    }

    // Inicializar sistema modal solo si existe
    function inicializarSistemaModal() {
        const modal = document.getElementById('event-modal');
        const modalClose = document.querySelector('.close');
        const modalCloseBtn = document.getElementById('modal-close');

        if (!modal) {
            return; // No hay modal en esta página
        }

        if (modalClose) {
            modalClose.addEventListener('click', cerrarModal);
        }

        if (modalCloseBtn) {
            modalCloseBtn.addEventListener('click', cerrarModal);
        }

        // Cerrar modal con ESC
        document.addEventListener('keydown', function(event) {
            if (event.key === 'Escape') {
                cerrarModal();
            }
        });

        // Cerrar modal al hacer clic fuera
        window.addEventListener('click', function(event) {
            if (event.target === modal) {
                cerrarModal();
            }
        });
    }

    // ===== FUNCIONES PRINCIPALES MEJORADAS =====

    function actualizarFechaDisplay() {
        if (!calendar) return;

        const view = calendar.view;
        const title = view.title;
        const displayElement = document.getElementById('current-date-display');

        if (displayElement) {
            displayElement.textContent = title;
        }
    }

    function aplicarFiltros() {
        if (!calendar) return;

        // DEBUG: Ver estado real de los checkboxes
        debugCheckboxes();

        const filtros = obtenerFiltrosActuales();
        appState.currentFilters = filtros;

        console.log('Aplicando filtros:', filtros);

        // 1. Guardar en servidor
        guardarFiltrosEnServidor(filtros)
            .then(() => {
                // 2. Forzar recarga COMPLETA del calendario
                console.log('Recargando calendario...');

                // Método 1: Refetch events (más suave)
                calendar.refetchEvents();

                // Método 2: Redireccionar para recarga completa (más drástico)
                // setTimeout(() => {
                //     window.location.reload();
                // }, 500);

                mostrarNotificacion('Filtros aplicados correctamente', 'success');
            })
            .catch(error => {
                console.error('Error aplicando filtros:', error);
                mostrarNotificacion('Error al aplicar filtros', 'error');
            });

        // 3. Guardar en localStorage
        guardarPreferenciasFiltros(filtros);
    }

    function debugCheckboxes() {
        const checkboxes = [
            'filter-deportes',
            'filter-psicologia',
            'filter-psu',
            'filter-cad',
            'filter-personales'
        ];

        console.log('=== DEBUG CHECKBOXES ===');
        checkboxes.forEach(id => {
            const checkbox = document.getElementById(id);
            if (checkbox) {
                console.log(`${id}: checked=${checkbox.checked}, value=${checkbox.value}`);
            } else {
                console.log(`${id}: NO ENCONTRADO`);
            }
        });
        console.log('========================');
    }

// Modificar guardarFiltrosEnServidor para retornar Promise
    function guardarFiltrosEnServidor(filtros) {
        return new Promise((resolve, reject) => {
            const formData = new FormData();
            formData.append('mostrar_deportes', filtros.deportes);
            formData.append('mostrar_psicologia', filtros.psicologia);
            formData.append('mostrar_psu', filtros.psu);
            formData.append('mostrar_cad', filtros.cad);
            formData.append('mostrar_personales', filtros.personales);

            fetch('/calendario/api/filtros/actualizar/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCSRFToken()
                },
                body: formData
            })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        console.log('Filtros guardados en servidor');
                        resolve(data);
                    } else {
                        reject(new Error(data.message || 'Error desconocido'));
                    }
                })
                .catch(error => {
                    console.error('Error guardando filtros:', error);
                    reject(error);
                });
        });
    }

    function resetearFiltros() {
        const checkboxes = [
            'filter-deportes', 'filter-psicologia',
            'filter-psu', 'filter-cad', 'filter-personales'
        ];

        checkboxes.forEach(id => {
            const checkbox = document.getElementById(id);
            if (checkbox) checkbox.checked = true;
        });

        aplicarFiltros();
    }

    function cargarFiltrosGuardados() {
        // Solo cargar filtros si estamos en una página de calendario
        if (!appState.isCalendarPage) return;

        try {
            const filtrosGuardados = localStorage.getItem('calendario_filtros');
            if (filtrosGuardados) {
                const filtros = JSON.parse(filtrosGuardados);
                Object.keys(filtros).forEach(key => {
                    const checkbox = document.getElementById(`filter-${key}`);
                    if (checkbox) {
                        checkbox.checked = filtros[key];
                    }
                });
                // Solo aplicar filtros si el calendario está inicializado
                if (appState.calendarInitialized) {
                    aplicarFiltros();
                }
            }
        } catch (error) {
            console.warn('No se pudieron cargar los filtros guardados:', error);
        }
    }

    function guardarPreferenciasFiltros(filtros) {
        // Guardar en localStorage para persistencia
        try {
            localStorage.setItem('calendario_filtros', JSON.stringify(filtros));
        } catch (error) {
            console.warn('No se pudieron guardar los filtros:', error);
        }
    }

    function mostrarDetallesEvento(evento) {
        const modal = document.getElementById('event-modal');
        const modalTitle = document.getElementById('modal-title');
        const modalDetails = document.getElementById('modal-event-details');
        const modalActions = document.getElementById('modal-actions');

        if (!modal || !modalTitle || !modalDetails) return;

        modalTitle.textContent = evento.title;

        // Construir detalles del evento con mejor formato
        let detallesHTML = `
        <div class="event-detail-section">
            <h4>Información del Evento</h4>
            <div class="event-detail-grid">
                <div class="event-detail-item">
                    <strong>Tipo:</strong>
                    <span class="event-type-badge" data-type="${evento.extendedProps?.tipo || 'desconocido'}">
                        ${obtenerTipoEvento(evento.extendedProps?.tipo)}
                    </span>
                </div>
    `;

        // Fechas y horarios
        if (evento.start) {
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Inicio:</strong>
                <span>${formatearFecha(evento.start)}</span>
            </div>
        `;
        }

        if (evento.end) {
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Fin:</strong>
                <span>${formatearFecha(evento.end)}</span>
            </div>
        `;
        }

        // Mostrar horas específicas si están disponibles
        if (evento.extendedProps?.hora_inicio && evento.extendedProps?.hora_fin) {
            const horaInicio = evento.extendedProps.hora_inicio.substring(0, 5); // Formato HH:MM
            const horaFin = evento.extendedProps.hora_fin.substring(0, 5);

            detallesHTML += `
            <div class="event-detail-item">
                <strong>Horario:</strong>
                <span>${horaInicio} - ${horaFin}</span>
            </div>
        `;
        }

        // Duración calculada
        if (evento.start && evento.end) {
            const duracion = calcularDuracion(evento.start, evento.end);
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Duración:</strong>
                <span>${duracion}</span>
            </div>
        `;
        }

        // Detalles específicos por tipo
        if (evento.extendedProps?.tipo === 'personal') {
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Prioridad:</strong>
                <span class="priority-badge priority-${evento.extendedProps.prioridad || 'media'}">
                    ${evento.extendedProps.prioridad || 'Media'}
                </span>
            </div>
            <div class="event-detail-item">
                <strong>Categoría:</strong>
                <span>${evento.extendedProps.tipo_evento || 'Personal'}</span>
            </div>
        `;

            if (evento.extendedProps.description) {
                detallesHTML += `
                <div class="event-detail-item full-width">
                    <strong>Descripción:</strong>
                    <div class="event-description">${evento.extendedProps.description}</div>
                </div>
            `;
            }

            // Acciones para eventos personales
            if (modalActions && evento.id && evento.id.startsWith('personal_')) {
                const eventId = evento.id.split('_')[1];
                modalActions.innerHTML = `
                <a href="/calendario/evento/editar/${eventId}/" 
                   class="btn btn-primary btn-sm">
                    <i class="fas fa-edit"></i> Editar
                </a>
                <a href="/calendario/evento/eliminar/${eventId}/" 
                   class="btn btn-danger btn-sm" 
                   onclick="return confirm('¿Estás seguro de que deseas eliminar este evento?')">
                    <i class="fas fa-trash"></i> Eliminar
                </a>
            `;
            }
        }

        // Información adicional para otros tipos de eventos
        if (evento.extendedProps?.lugar) {
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Lugar:</strong>
                <span>${evento.extendedProps.lugar}</span>
            </div>
        `;
        }

        if (evento.extendedProps?.instructor && evento.extendedProps.instructor !== 'No especificado') {
            detallesHTML += `
            <div class="event-detail-item">
                <strong>Instructor/Profesor:</strong>
                <span>${evento.extendedProps.instructor}</span>
            </div>
        `;
        }

        detallesHTML += `</div></div>`;
        modalDetails.innerHTML = detallesHTML;

        // Limpiar acciones si no son eventos personales
        if (modalActions && (!evento.id || !evento.id.startsWith('personal_'))) {
            modalActions.innerHTML = '';
        }

        // Mostrar modal
        modal.style.display = 'block';
    }

    function crearEventoRapido(fecha) {
        const fechaStr = fecha.toISOString().split('T')[0];
        window.location.href = `/calendario/evento/nuevo/?fecha=${fechaStr}`;
    }

    function crearEventoEnRango(start, end) {
        const startStr = start.toISOString().split('T')[0];
        const endStr = end.toISOString().split('T')[0];
        window.location.href = `/calendario/evento/nuevo/?fecha_inicio=${startStr}&fecha_fin=${endStr}`;
    }

    function cerrarModal() {
        const modal = document.getElementById('event-modal');
        if (modal) {
            modal.style.display = 'none';
            // Limpiar contenido
            const modalDetails = document.getElementById('modal-event-details');
            const modalActions = document.getElementById('modal-actions');
            if (modalDetails) modalDetails.innerHTML = '';
            if (modalActions) modalActions.innerHTML = '';
        }
    }

    // ===== FUNCIONES DE UX MEJORADAS =====

    function personalizarEvento(info) {
        const eventType = info.event.extendedProps?.tipo;

        // Estilo base
        info.el.style.borderLeft = `4px solid ${info.event.backgroundColor}`;
        info.el.style.fontWeight = '500';
        info.el.style.transition = 'all 0.3s ease';

        // Tooltip mejorado
        info.el.title = `${info.event.title}\nTipo: ${obtenerTipoEvento(eventType)}`;

        // Agregar icono según tipo
        const icono = obtenerIconoTipoEvento(eventType);
        if (icono) {
            const iconElement = document.createElement('i');
            iconElement.className = `event-icon ${icono}`;
            iconElement.style.marginRight = '4px';

            const titleElement = info.el.querySelector('.fc-event-title');
            if (titleElement) {
                titleElement.prepend(iconElement);
            }
        }
    }

    function resaltarEvento(elemento, isHover) {
        if (isHover) {
            elemento.style.transform = 'translateY(-2px)';
            elemento.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
            elemento.style.zIndex = '1000';
        } else {
            elemento.style.transform = 'translateY(0)';
            elemento.style.boxShadow = 'none';
            elemento.style.zIndex = 'auto';
        }
    }

    function toggleLoadingState(isLoading) {
        const calendarEl = document.getElementById('calendar');
        const loadingIndicator = document.getElementById('loading-indicator');

        if (isLoading) {
            calendarEl?.classList.add('loading');
            if (loadingIndicator) loadingIndicator.style.display = 'block';
        } else {
            calendarEl?.classList.remove('loading');
            if (loadingIndicator) loadingIndicator.style.display = 'none';
        }
    }

    function animarNavegacion(direccion) {
        const calendarEl = document.getElementById('calendar');
        if (!calendarEl) return;

        calendarEl.style.opacity = '0.7';
        calendarEl.style.transform = `translateX(${direccion === 'prev' ? '-10px' : '10px'})`;

        setTimeout(() => {
            calendarEl.style.opacity = '1';
            calendarEl.style.transform = 'translateX(0)';
        }, 300);
    }

    function adaptarVistaResponsive(view) {
        const isMobile = window.innerWidth < 768;

        if (isMobile && calendar) {
            // Ajustes para móvil
            calendar.setOption('headerToolbar', {
                left: 'prev,next',
                center: 'title',
                right: 'today'
            });
        } else if (calendar) {
            // Vista completa para desktop
            calendar.setOption('headerToolbar', {
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek,timeGridDay,listWeek'
            });
        }
    }

    function mostrarNotificacion(mensaje, tipo = 'info') {
        // Solo mostrar notificaciones si estamos en una página de calendario
        if (!appState.isCalendarPage) return;

        // Crear notificación toast
        const toast = document.createElement('div');
        toast.className = `calendar-toast toast-${tipo}`;
        toast.innerHTML = `
            <div class="toast-content">
                <i class="fas ${obtenerIconoNotificacion(tipo)}"></i>
                <span>${mensaje}</span>
            </div>
        `;

        // Estilos básicos para el toast
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${tipo === 'success' ? '#4cb979' : type === 'error' ? '#e9683b' : '#5454e9'};
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 10000;
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;

        document.body.appendChild(toast);

        // Animación de entrada
        setTimeout(() => {
            toast.style.transform = 'translateX(0)';
        }, 100);

        // Auto-remover después de 4 segundos
        setTimeout(() => {
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 4000);
    }

    // ===== FUNCIONES UTILITARIAS MEJORADAS =====

    function obtenerTipoEvento(tipo) {
        const tipos = {
            'personal': 'Evento Personal',
            'deporte': 'Actividad Deportiva',
            'psicologia': 'Cita Psicológica',
            'psu': 'Proyecto Social',
            'cad': 'Actividad CAD'
        };
        return tipos[tipo] || 'Evento';
    }

    function obtenerIconoTipoEvento(tipo) {
        const iconos = {
            'personal': 'fas fa-user',
            'deporte': 'fas fa-dumbbell',
            'psicologia': 'fas fa-heart',
            'psu': 'fas fa-hands-helping',
            'cad': 'fas fa-palette'
        };
        return iconos[tipo] || 'fas fa-calendar';
    }

    function obtenerIconoNotificacion(tipo) {
        const iconos = {
            'success': 'fa-check-circle',
            'error': 'fa-exclamation-circle',
            'warning': 'fa-exclamation-triangle',
            'info': 'fa-info-circle'
        };
        return iconos[tipo] || 'fa-info-circle';
    }

    function formatearFecha(fecha) {
        const fechaObj = new Date(fecha);
        const ahora = new Date();
        const esHoy = fechaObj.toDateString() === ahora.toDateString();

        if (esHoy) {
            return `Hoy, ${fechaObj.toLocaleTimeString('es-ES', {
                hour: '2-digit',
                minute: '2-digit'
            })}`;
        }

        return fechaObj.toLocaleString('es-ES', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    function calcularDuracion(inicio, fin) {
        const diffMs = new Date(fin) - new Date(inicio);
        const diffHoras = Math.floor(diffMs / (1000 * 60 * 60));
        const diffMinutos = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));

        if (diffHoras > 0) {
            return `${diffHoras}h ${diffMinutos > 0 ? `${diffMinutos}m` : ''}`;
        } else {
            return `${diffMinutos}m`;
        }
    }

    function getCSRFToken() {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, 10) === ('csrftoken=')) {
                    cookieValue = decodeURIComponent(cookie.substring(10));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // ===== MANEJO DE DRAG & DROP =====

    function actualizarEventoDragDrop(evento, eventoAnterior) {
        // Aquí puedes implementar la actualización via AJAX
        console.log('Evento movido:', evento.title, 'de', eventoAnterior.start, 'a', evento.start);

        mostrarNotificacion(`Evento "${evento.title}" actualizado`, 'success');
    }

    function actualizarEventoResize(evento, eventoAnterior) {
        // Aquí puedes implementar la actualización via AJAX
        console.log('Evento redimensionado:', evento.title, 'nueva duración:', evento.start, '-', evento.end);

        mostrarNotificacion(`Duración de "${evento.title}" actualizada`, 'success');
    }

    // ===== INICIALIZACIÓN PRINCIPAL =====

    // Inicializar el calendario (solo si es necesario)
    inicializarCalendario();

    // Verificar que todos los elementos necesarios estén presentes
    if (appState.isCalendarPage && !calendar) {
        console.error('No se pudo inicializar el calendario');
        mostrarNotificacion('Error al cargar el calendario', 'error');
    } else if (appState.isCalendarPage) {
        console.log('Calendario inicializado correctamente');
    } else {
        console.log('Página no relacionada con calendario - Script cargado correctamente');
    }
});