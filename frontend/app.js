// ===== Configuration =====
const API_BASE_URL = 'api'; // Points to the new PHP api directory

// ===== Global Variables =====
let map;
let markers = [];
let farmacias = [];
let filteredFarmacias = [];
let currentPage = 1;
const itemsPerPage = 10;
let pharmaChart;

// ===== Initialize Application =====
async function initApp() {
    initMap();
    await fetchData();
    setupEventListeners();
}

// ===== Map Engine =====
function initMap() {
    map = L.map('map').setView([18.7357, -70.1627], 8); // Coordenadas centrales de RD

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
    }).addTo(map);

    map.on('click', (e) => {
        const { lat, lng } = e.latlng;
        // If modal is open, update fields
        if (document.getElementById('pharmaModal').classList.contains('active')) {
            document.getElementById('latitud').value = lat.toFixed(6);
            document.getElementById('longitud').value = lng.toFixed(6);
            showSuccess('Coordenadas capturadas del mapa');
        }
    });

    // Fix for Leaflet rendering in grid
    setTimeout(() => map.invalidateSize(), 500);
}

// ===== Data Management =====
async function fetchData() {
    try {
        const response = await fetch(`${API_BASE_URL}/farmacias.php`);
        if (!response.ok) throw new Error('Error de conexión');
        farmacias = await response.json();
        filteredFarmacias = [...farmacias];
        renderAll();
    } catch (error) {
        showError('No se pudo conectar con el servidor API');
    }
}

function renderAll() {
    renderStats();
    renderTable();
    renderMarkers();
}

// ===== UI Rendering =====
function renderStats() {
    const total = farmacias.length;
    const claroCount = farmacias.filter(f => (f.isp || '').toLowerCase().includes('claro')).length;
    // Altice son el resto o las que contengan 'altice' (asumiendo que son las principales)
    // Para ser precisos con tu solicitud de "azul para altice", contaremos explícitamente altice
    // y si quieres que "las demás" sean altice, ajusta la lógica. Por ahora conteo explícito.
    const alticeCount = farmacias.filter(f => (f.isp || '').toLowerCase().includes('altice')).length;

    document.getElementById('stat-total').textContent = total;
    if (document.getElementById('stat-claro')) document.getElementById('stat-claro').textContent = claroCount;
    if (document.getElementById('stat-altice')) document.getElementById('stat-altice').textContent = alticeCount;
}

function renderTable() {
    const tableBody = document.getElementById('mgmtTableBody');
    if (filteredFarmacias.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="3" style="text-align:center; padding: 40px; color: var(--text-secondary)">No se encontraron resultados</td></tr>';
        return;
    }

    // Pagination logic
    const start = (currentPage - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    const paginatedItems = filteredFarmacias.slice(start, end);

    tableBody.innerHTML = paginatedItems.map(f => `
        <tr>
            <td>
                <div onclick="viewPharmaDetails(${f.id})" style="font-weight: 700; color: var(--primary); font-size: 0.95rem; cursor: pointer; text-decoration: underline; text-underline-offset: 4px;">${f.nombre}</div>
                <div style="font-size: 0.75rem; color: var(--text-secondary); opacity: 0.8;">${f.categoria || 'Sin categoría'} • ${f.codigo || 'S/C'}</div>
            </td>
            <td>
                <div style="display: flex; flex-direction: column;">
                    <div style="display: flex; align-items: center; gap: 6px;">
                        <span class="ip-code" style="font-size: 0.9rem; border: none; background: rgba(255,255,255,0.05); padding: 4px 8px; border-radius: 4px; width: fit-content;">${f.ip || 'Sin IP'}</span>
                        ${(() => {
            let statusClass = 'error';
            let statusTitle = 'Desconocido';
            if (f.estado_conexion === 1) { statusClass = 'online'; statusTitle = 'En línea'; }
            else if (f.estado_conexion === 0) { statusClass = 'offline'; statusTitle = 'Sin conexión'; }
            else if (f.estado_conexion === 2) { statusClass = 'latency'; statusTitle = 'Latencia Alta'; }

            return `<span class="status-dot ${statusClass}" title="${statusTitle} (${f.fecha_ultimo_chequeo || 'Nunca'})" style="width: 8px; height: 8px; border-radius: 50%; display: inline-block;"></span>`;
        })()}
                    </div>
                    <span style="font-size: 0.7rem; color: var(--text-secondary); margin-top: 2px;">${f.isp || 'S/P'}</span>
                </div>
            </td>
            <td>
                <div class="actions-cell" style="justify-content: flex-end; gap: 4px;">
                    <button class="btn-icon" onclick="openWhatsAppModal(${f.id})" title="Exportar WhatsApp" style="color: #25D366;">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
                    </button>
                    <button class="btn-icon" onclick="focusPharma(${f.id})" title="Ver en mapa">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" stroke-width="2"/><circle cx="12" cy="10" r="3" stroke-width="2"/></svg>
                    </button>
                    <button class="btn-icon" onclick="editPharma(${f.id})" title="Modificar">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z" stroke-width="2" stroke-linecap="round"/></svg>
                    </button>
                    <button class="btn-icon report" onclick="openCaseModal(${f.id})" title="Reportar Caso" style="color: #fca5a5;">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0zM12 9v4m0 4h.01" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
                    </button>
                </div>
            </td>
        </tr>
    `).join('');

    renderPagination();
}

// Definición de iconos personalizados
const blueIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

const redIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

let markerClusterGroup;

function renderMarkers() {
    // Clear old markers
    if (markerClusterGroup) {
        map.removeLayer(markerClusterGroup);
    }

    markerClusterGroup = L.markerClusterGroup();
    markers = [];

    const bounds = L.latLngBounds();

    filteredFarmacias.forEach((f, i) => {
        if (f.latitud && f.longitud) {
            const marker = L.marker([f.latitud, f.longitud])
                .bindPopup(`
                    <div style="font-family: inherit; min-width: 200px;">
                        <h4 style="margin-bottom: 8px; color: var(--primary); border-bottom: 1px solid #eee; padding-bottom: 5px;">${f.nombre}</h4>
                        <div style="display: grid; gap: 4px; font-size: 0.85rem;">
                            <div><strong>Dirección:</strong> ${f.direccion}</div>
                            <div><strong>Categoría:</strong> <span style="background: #f0f0f0; padding: 2px 6px; border-radius: 4px;">${f.categoria || 'N/A'}</span></div>
                            <div><strong>Teléfono:</strong> ${f.contacto || 'N/A'}</div>
                            <div><strong>IP:</strong> <code>${f.ip || 'N/A'}</code></div>
                            <div><strong>ISP:</strong> ${f.isp || 'N/A'}</div>
                        </div>
                    </div>
                `);
            markerClusterGroup.addLayer(marker);
            markers.push(marker);
            bounds.extend([f.latitud, f.longitud]);
        }
    });

    map.addLayer(markerClusterGroup);

    if (markers.length > 0) {
        map.fitBounds(bounds, { padding: [50, 50] });
    }
}

// Redundant function removed as chart section was deleted

// ===== Event Handlers =====
function setupEventListeners() {
    // Search Filter
    document.getElementById('pharmaSearch').addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        filteredFarmacias = farmacias.filter(f =>
            f.nombre.toLowerCase().includes(query) ||
            (f.codigo || '').toLowerCase().includes(query) ||
            (f.ip || '').toLowerCase().includes(query)
        );
        currentPage = 1; // Reset to first page on search
        renderTable();
        renderMarkers();
    });

    // Modal Control
    const modal = document.getElementById('pharmaModal');
    document.getElementById('btnNewPharma').addEventListener('click', () => {
        document.getElementById('modalTitle').textContent = 'Registrar Nueva Farmacia';
        modal.classList.add('active');
    });

    // Reports Button
    document.getElementById('btnReports').addEventListener('click', () => {
        window.location.href = 'reportes.html';
    });

    // About Modal Control
    const aboutModal = document.getElementById('aboutModal');
    document.getElementById('btnAbout').addEventListener('click', () => {
        aboutModal.classList.add('active');
    });

    const closeAbout = () => aboutModal.classList.remove('active');
    document.getElementById('closeAboutModal').addEventListener('click', closeAbout);
    document.getElementById('okAboutBtn').addEventListener('click', closeAbout);

    const closeModal = () => {
        modal.classList.remove('active');
        delete modal.dataset.editId;
        document.getElementById('addFarmaciaForm').reset();
    };

    document.getElementById('closeModal').addEventListener('click', closeModal);
    document.getElementById('cancelModal').addEventListener('click', closeModal);

    // Case Modal Control
    const caseModal = document.getElementById('caseModal');
    const closeCaseModal = () => {
        caseModal.classList.remove('active');
        document.getElementById('caseForm').reset();
        document.getElementById('casePharmaId').value = '';
    };

    document.getElementById('closeCaseModal').addEventListener('click', closeCaseModal);
    document.getElementById('cancelCaseModal').addEventListener('click', closeCaseModal);

    // Dynamic mailto update listeners
    ['caseTitle', 'caseErrorType', 'caseDescription'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.addEventListener('input', updateMailtoLink);
    });

    // Case Form Submit - Disabled server upload as per request
    document.getElementById('caseForm').addEventListener('submit', (e) => {
        e.preventDefault();
        document.getElementById('mailtoBtn').click();
    });

    // WhatsApp Modal Listeners
    const waModal = document.getElementById('whatsappModal');
    const closeWa = () => {
        waModal.classList.remove('active');
        document.getElementById('whatsappForm').reset();
    };

    document.getElementById('closeWhatsappModal').addEventListener('click', closeWa);
    document.getElementById('cancelWhatsappModal').addEventListener('click', closeWa);

    document.getElementById('whatsappForm').addEventListener('submit', (e) => {
        e.preventDefault();
        const id = document.getElementById('waPharmaId').value;
        let number = document.getElementById('waNumber').value;

        console.log('Intentando enviar WhatsApp for ID:', id, 'Number:', number);

        // Sanitize number: remove non-numeric characters
        number = number.replace(/\D/g, '');

        if (!number) {
            alert('Por favor ingrese un número válido');
            return;
        }

        const pharma = farmacias.find(f => f.id == id);

        if (pharma) {
            const text = `*DATOS DE FARMACIA*\n\n` +
                `*Nombre:* ${pharma.nombre}\n` +
                `*Código:* ${pharma.codigo || 'N/A'}\n` +
                `*Contacto:* ${pharma.contacto || 'N/A'}\n` +
                `*Dirección:* ${pharma.direccion}\n` +
                `*Ubicación:* https://www.google.com/maps/search/?api=1&query=${pharma.latitud},${pharma.longitud}`;

            const url = `https://wa.me/${number}?text=${encodeURIComponent(text)}`;
            console.log('Opening URL:', url);
            window.open(url, '_blank');
            closeWa();
        } else {
            console.error('Farmacia no encontrada para ID:', id);
            alert('Error: No se encontraron los datos de la farmacia.');
        }
    });

    // Form Submit
    document.getElementById('addFarmaciaForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('savePharmaBtn');
        btn.disabled = true;
        btn.innerText = 'Guardando...';

        const data = {
            nombre: document.getElementById('nombre').value,
            direccion: document.getElementById('direccion').value,
            codigo: document.getElementById('codigo').value,
            contacto: document.getElementById('contacto').value,
            categoria: document.getElementById('categoria').value,
            estado: document.getElementById('estado').value,
            region: document.getElementById('region').value,
            provincia: document.getElementById('provincia').value,
            ip: document.getElementById('ip').value,
            isp: document.getElementById('isp').value,
            latitud: parseFloat(document.getElementById('latitud').value),
            longitud: parseFloat(document.getElementById('longitud').value)
        };

        const editId = modal.dataset.editId;
        const method = editId ? 'PUT' : 'POST';
        const url = editId ? `${API_BASE_URL}/farmacias.php?id=${editId}` : `${API_BASE_URL}/farmacias.php`;

        try {
            const res = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            if (res.ok) {
                showSuccess(editId ? 'Registro actualizado' : 'Farmacia registrada con éxito');
                closeModal();
                await fetchData();
            } else {
                const errorData = await res.json();
                console.error('Server Error:', errorData);
                let errorMsg = 'Error desconocido del servidor';
                if (errorData.detail) {
                    if (typeof errorData.detail === 'string') {
                        errorMsg = errorData.detail;
                    } else if (Array.isArray(errorData.detail)) {
                        errorMsg = errorData.detail.map(e => `${e.loc.join('.')}: ${e.msg}`).join('\n');
                    }
                }
                throw new Error(errorMsg);
            }
        } catch (err) {
            console.error(err);
            showError(`No se pudo guardar: ${err.message}`);
        } finally {
            btn.disabled = false;
            btn.innerText = 'Guardar Registro';
        }
    });
}

// ===== Helper Functions =====
function focusPharma(id) {
    const pharma = farmacias.find(f => f.id === id);
    if (pharma) {
        map.setView([pharma.latitud, pharma.longitud], 16);
        const marker = markers.find(m => m.getLatLng().lat.toFixed(6) === pharma.latitud.toFixed(6));
        if (marker) marker.openPopup();
    }
}

function editPharma(id) {
    const pharma = farmacias.find(f => f.id === id);
    console.log("Editando farmacia:", pharma);
    if (pharma) {
        const modal = document.getElementById('pharmaModal');
        modal.dataset.editId = id;
        document.getElementById('modalTitle').textContent = 'Modificar Farmacia';
        document.getElementById('nombre').value = pharma.nombre;
        document.getElementById('direccion').value = pharma.direccion;
        document.getElementById('codigo').value = pharma.codigo || '';
        document.getElementById('contacto').value = pharma.contacto || '';
        document.getElementById('categoria').value = pharma.categoria || '';
        document.getElementById('estado').value = pharma.estado || 'Abierta';
        document.getElementById('region').value = pharma.region || '';
        document.getElementById('provincia').value = pharma.provincia || '';
        document.getElementById('ip').value = pharma.ip || '';
        document.getElementById('isp').value = pharma.isp || '';
        document.getElementById('latitud').value = pharma.latitud;
        document.getElementById('longitud').value = pharma.longitud;
        modal.classList.add('active');
    }
}

async function deletePharma(id) {
    if (!confirm('¿Seguro que deseas eliminar este registro?')) return;
    try {
        const res = await fetch(`${API_BASE_URL}/farmacias.php?id=${id}`, { method: 'DELETE' });
        if (res.ok) {
            showSuccess('Registro eliminado');
            await fetchData();
        }
    } catch (err) {
        showError('No se pudo eliminar');
    }
}

function showSuccess(msg) {
    console.log('✓ ' + msg);
}

function showError(msg) {
    alert('Error: ' + msg);
}

function openWhatsAppModal(id) {
    document.getElementById('waPharmaId').value = id;
    document.getElementById('whatsappModal').classList.add('active');
}

// ===== Pagination =====
function renderPagination() {
    const container = document.getElementById('paginationControls');
    if (!container) return;

    const totalPages = Math.ceil(filteredFarmacias.length / itemsPerPage);

    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }

    let buttons = '';

    // Prev Button
    buttons += `<button class="btn-page" ${currentPage === 1 ? 'disabled' : ''} onclick="changePage(${currentPage - 1})">&laquo;</button>`;

    // Page Numbers
    for (let i = 1; i <= totalPages; i++) {
        // Show first, last, current, and adjacent pages
        if (i === 1 || i === totalPages || (i >= currentPage - 1 && i <= currentPage + 1)) {
            buttons += `<button class="btn-page ${i === currentPage ? 'active' : ''}" onclick="changePage(${i})">${i}</button>`;
        } else if (i === currentPage - 2 || i === currentPage + 2) {
            buttons += `<span class="page-dots">...</span>`;
        }
    }

    // Next Button
    buttons += `<button class="btn-page" ${currentPage === totalPages ? 'disabled' : ''} onclick="changePage(${currentPage + 1})">&raquo;</button>`;

    container.innerHTML = buttons;
}

window.changePage = function (page) {
    const totalPages = Math.ceil(filteredFarmacias.length / itemsPerPage);
    if (page < 1 || page > totalPages) return;
    currentPage = page;
    renderTable();
}

function updateMailtoLink() {
    const title = document.getElementById('caseTitle').value || 'Sin Título';
    const errorType = document.getElementById('caseErrorType').value || 'Sin Tipo';
    const description = document.getElementById('caseDescription').value || 'Sin descripción';
    const pharmaName = document.getElementById('casePharmaName').textContent;
    const pharmaIP = document.getElementById('casePharmaIP').textContent;
    const pharmaContact = document.getElementById('casePharmaContact').textContent;

    const subject = encodeURIComponent(`Caso: ${title} | ${errorType}`);
    const body = encodeURIComponent(
        `DATOS DE LA FARMACIA\n` +
        `---------------------\n` +
        `Nombre: ${pharmaName}\n` +
        `IP/Estado: ${pharmaIP}\n` +
        `Contacto: ${pharmaContact}\n\n` +
        `DESCRIPCIÓN DEL PROBLEMA\n` +
        `-------------------------\n` +
        `${description}\n\n` +
        `--- ADJUNTOS ---\n` +
        `Si necesita adjuntar evidencias (fotos, capturas), por favor adjúntelas manualmente a este correo.\n\n` +
        `Enviado desde el Portal de Farmacias PROMESE/CAL`
    );

    const mailtoBtn = document.getElementById('mailtoBtn');
    if (mailtoBtn) {
        mailtoBtn.href = `mailto:mesadeayuda@promesecal.gob.do?subject=${subject}&body=${body}`;


    }
}

function viewPharmaDetails(id) {
    const pharma = farmacias.find(f => f.id === id);
    if (!pharma) return;

    // Populate Modal
    document.getElementById('viewName').textContent = pharma.nombre;
    document.getElementById('viewCode').textContent = pharma.codigo || 'N/A';
    document.getElementById('viewContact').textContent = pharma.contacto || 'N/A';
    document.getElementById('viewAddress').textContent = pharma.direccion;
    document.getElementById('viewCategory').textContent = pharma.categoria || 'N/A';
    document.getElementById('viewStatus').textContent = pharma.estado || 'Abierta';
    document.getElementById('viewRegion').textContent = pharma.region || 'N/A';
    document.getElementById('viewProvince').textContent = pharma.provincia || 'N/A';
    document.getElementById('viewIP').textContent = pharma.ip || 'N/A';
    document.getElementById('viewISP').textContent = pharma.isp || 'N/A';
    document.getElementById('viewCoords').textContent = `${pharma.latitud}, ${pharma.longitud}`;

    // Show Modal
    const modal = document.getElementById('viewPharmaModal');
    modal.classList.add('active');

    // Setup Close handlers (if not already set)
    const closeBtn = document.getElementById('closeViewModal');
    const okBtn = document.getElementById('okViewBtn');

    // Remove previous listeners to avoid duplicates if any (simple approach)
    const closeHandler = () => modal.classList.remove('active');

    closeBtn.onclick = closeHandler;
    okBtn.onclick = closeHandler;
}

window.viewPharmaDetails = viewPharmaDetails;

function openCaseModal(id) {
    const pharma = farmacias.find(f => f.id === id);
    if (pharma) {
        document.getElementById('casePharmaId').value = pharma.id;
        document.getElementById('casePharmaName').textContent = pharma.nombre;
        document.getElementById('casePharmaCode').textContent = pharma.codigo || 'N/A';
        document.getElementById('casePharmaIP').textContent = pharma.ip || 'N/A';
        document.getElementById('casePharmaContact').textContent = pharma.contacto || 'N/A';

        document.getElementById('caseModal').classList.add('active');

        // Inicializar el link de mailto con los datos de la farmacia
        updateMailtoLink();
    }
}

// Expose functions to global scope for HTML onclick handlers
window.checkPharmaStatus = null; // Removed
window.openWhatsAppModal = openWhatsAppModal;
window.editPharma = editPharma;
window.deletePharma = deletePharma;
window.focusPharma = focusPharma;
window.openCaseModal = openCaseModal;

// Start Up
document.addEventListener('DOMContentLoaded', initApp);
