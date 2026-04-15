/**
 * Reportes Estadísticos - JavaScript
 * Genera gráficos y análisis estadísticos del listado de farmacias
 */

const API_BASE = 'api';
let farmaciasData = [];

// Configuración de colores para los gráficos
const chartColors = {
    primary: '#667eea',
    secondary: '#764ba2',
    claro: '#E91E63',
    altice: '#2196F3',
    success: '#4CAF50',
    warning: '#FF9800',
    danger: '#F44336',
    info: '#00BCD4',
    purple: '#9C27B0',
    orange: '#FF5722'
};

// Gradientes para los gráficos
const createGradient = (ctx, color1, color2) => {
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, color1);
    gradient.addColorStop(1, color2);
    return gradient;
};

// Cargar datos al iniciar
document.addEventListener('DOMContentLoaded', async () => {
    await loadData();
    generateCharts();
    generateTables();
});

// Cargar datos de farmacias
async function loadData() {
    try {
        const response = await fetch(`${API_BASE}/farmacias.php`);
        if (!response.ok) throw new Error('Error al cargar datos');
        farmaciasData = await response.json();
        updateSummaryCards();
    } catch (error) {
        console.error('Error:', error);
        alert('Error al cargar los datos de farmacias');
    }
}

// Actualizar tarjetas de resumen
function updateSummaryCards() {
    const total = farmaciasData.length;
    const claro = farmaciasData.filter(f => f.isp === 'Claro').length;
    const altice = farmaciasData.filter(f => f.isp === 'Altice').length;
    const regiones = [...new Set(farmaciasData.map(f => f.region))].length;

    // Calcular categoría líder
    const categoryCounts = farmaciasData.reduce((acc, f) => {
        const cat = f.categoria || 'N/A';
        acc[cat] = (acc[cat] || 0) + 1;
        return acc;
    }, {});
    const topCategory = Object.entries(categoryCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || '--';

    // Calcular región/provincia principal
    const regionCounts = farmaciasData.reduce((acc, f) => {
        const reg = f.region || 'N/A';
        acc[reg] = (acc[reg] || 0) + 1;
        return acc;
    }, {});
    const topRegion = Object.entries(regionCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || '--';

    document.getElementById('totalFarmacias').textContent = total;
    document.getElementById('totalClaro').textContent = claro;
    document.getElementById('totalAltice').textContent = altice;
    document.getElementById('totalRegiones').textContent = regiones;
    document.getElementById('topCategory').textContent = topCategory;
    document.getElementById('topRegion').textContent = topRegion;

    document.getElementById('percentClaro').textContent = `${total > 0 ? ((claro / total) * 100).toFixed(1) : 0}% del total`;
    document.getElementById('percentAltice').textContent = `${total > 0 ? ((altice / total) * 100).toFixed(1) : 0}% del total`;
}

// Generar todos los gráficos
function generateCharts() {
    generateISPChart();
    generateCategoryChart();
    generateRegionChart();
    generateMunicipioChart();
}

// Gráfico de distribución por ISP
function generateISPChart() {
    const ctx = document.getElementById('ispChart').getContext('2d');

    const ispCounts = farmaciasData.reduce((acc, f) => {
        const isp = f.isp || 'Sin ISP';
        acc[isp] = (acc[isp] || 0) + 1;
        return acc;
    }, {});

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(ispCounts),
            datasets: [{
                data: Object.values(ispCounts),
                backgroundColor: [
                    chartColors.claro,
                    chartColors.altice,
                    chartColors.info
                ],
                borderWidth: 2,
                borderColor: '#0f172a'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#e2e8f0',
                        font: {
                            size: 12,
                            family: 'Inter'
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Gráfico de farmacias por categoría
function generateCategoryChart() {
    const ctx = document.getElementById('categoryChart').getContext('2d');

    const categoryCounts = farmaciasData.reduce((acc, f) => {
        const cat = f.categoria || 'Sin categoría';
        acc[cat] = (acc[cat] || 0) + 1;
        return acc;
    }, {});

    // Ordenar por cantidad
    const sortedCategories = Object.entries(categoryCounts)
        .sort((a, b) => b[1] - a[1]);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sortedCategories.map(c => c[0]),
            datasets: [{
                label: 'Cantidad de Farmacias',
                data: sortedCategories.map(c => c[1]),
                backgroundColor: createGradient(ctx, chartColors.primary, chartColors.secondary),
                borderColor: chartColors.primary,
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return `Farmacias: ${context.parsed.y}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter'
                        }
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                },
                x: {
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter'
                        }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Gráfico de distribución por región
function generateRegionChart() {
    const ctx = document.getElementById('regionChart').getContext('2d');

    const regionCounts = farmaciasData.reduce((acc, f) => {
        const region = f.region || 'Sin región';
        acc[region] = (acc[region] || 0) + 1;
        return acc;
    }, {});

    // Ordenar por cantidad
    const sortedRegions = Object.entries(regionCounts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10); // Top 10

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sortedRegions.map(r => r[0]),
            datasets: [{
                label: 'Cantidad de Farmacias',
                data: sortedRegions.map(r => r[1]),
                backgroundColor: chartColors.info,
                borderColor: chartColors.info,
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter'
                        }
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                },
                y: {
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter',
                            size: 11
                        }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Gráfico de top municipios
function generateMunicipioChart() {
    const ctx = document.getElementById('municipioChart').getContext('2d');

    const municipioCounts = farmaciasData.reduce((acc, f) => {
        const municipio = f.municipio || 'Sin municipio';
        acc[municipio] = (acc[municipio] || 0) + 1;
        return acc;
    }, {});

    // Ordenar y tomar top 10
    const sortedMunicipios = Object.entries(municipioCounts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sortedMunicipios.map(m => m[0]),
            datasets: [{
                label: 'Cantidad de Farmacias',
                data: sortedMunicipios.map(m => m[1]),
                backgroundColor: chartColors.success,
                borderColor: chartColors.success,
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter'
                        }
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                },
                y: {
                    ticks: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter',
                            size: 11
                        }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Generar tablas de datos
function generateTables() {
    generateRegionTable();
    generateCategoryTable();
}

// Tabla de resumen por región
function generateRegionTable() {
    const regionStats = {};
    const total = farmaciasData.length;

    farmaciasData.forEach(f => {
        const region = f.region || 'Sin región';
        if (!regionStats[region]) {
            regionStats[region] = {
                total: 0,
                claro: 0,
                altice: 0
            };
        }
        regionStats[region].total++;
        if (f.isp === 'Claro') regionStats[region].claro++;
        if (f.isp === 'Altice') regionStats[region].altice++;
    });

    const tbody = document.getElementById('regionTableBody');
    tbody.innerHTML = '';

    // Ordenar por total descendente
    const sortedRegions = Object.entries(regionStats)
        .sort((a, b) => b[1].total - a[1].total);

    sortedRegions.forEach(([region, stats]) => {
        const percentage = ((stats.total / total) * 100).toFixed(1);
        const row = `
            <tr>
                <td><strong>${region}</strong></td>
                <td>${stats.total}</td>
                <td>${stats.claro}</td>
                <td>${stats.altice}</td>
                <td>${percentage}%</td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}

// Tabla de distribución por categoría
function generateCategoryTable() {
    const categoryStats = {};
    const total = farmaciasData.length;

    farmaciasData.forEach(f => {
        const category = f.categoria || 'Sin categoría';
        if (!categoryStats[category]) {
            categoryStats[category] = {
                total: 0,
                claro: 0,
                altice: 0
            };
        }
        categoryStats[category].total++;
        if (f.isp === 'Claro') categoryStats[category].claro++;
        if (f.isp === 'Altice') categoryStats[category].altice++;
    });

    const tbody = document.getElementById('categoryTableBody');
    tbody.innerHTML = '';

    // Ordenar por total descendente
    const sortedCategories = Object.entries(categoryStats)
        .sort((a, b) => b[1].total - a[1].total);

    sortedCategories.forEach(([category, stats]) => {
        const percentage = ((stats.total / total) * 100).toFixed(1);
        const row = `
            <tr>
                <td><strong>${category}</strong></td>
                <td>${stats.total}</td>
                <td>${percentage}%</td>
                <td>${stats.claro}</td>
                <td>${stats.altice}</td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}

// Exportar a PDF
// Exportar Gráfico Individual a PDF
async function downloadChartPDF(chartId, title) {
    const canvas = document.getElementById(chartId);
    if (!canvas) return;

    // Encontrar el contenedor de la tarjeta
    const card = canvas.closest('.chart-card');

    // Clonar para modificar estilos para el PDF
    const element = card.cloneNode(true);

    // Eliminar el botón de exportar del clon
    const btn = element.querySelector('button');
    if (btn) btn.remove();

    // FIX: El canvas clonado está vacío. Lo reemplazamos con una imagen del original.
    const clonedCanvas = element.querySelector('canvas');
    if (clonedCanvas) {
        const img = document.createElement('img');
        img.src = canvas.toDataURL('image/png');
        img.style.width = '100%';
        img.style.height = 'auto';
        img.style.maxHeight = '300px'; // Respetar altura original
        clonedCanvas.parentNode.replaceChild(img, clonedCanvas);
    }

    // Ajustar estilos para el PDF
    element.style.background = '#0f172a';
    element.style.color = 'white';
    element.style.padding = '20px';
    element.style.width = '800px'; // Ancho fijo para el PDF
    element.style.borderRadius = '0';
    element.style.border = 'none';

    const opt = {
        margin: [10, 10, 10, 10],
        filename: `${title}_${new Date().toISOString().split('T')[0]}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true, logging: false, backgroundColor: '#0f172a' },
        jsPDF: { unit: 'mm', format: 'a4', orientation: 'landscape' }
    };

    try {
        await html2pdf().set(opt).from(element).save();
    } catch (error) {
        console.error('Error al generar PDF:', error);
        alert('Error al generar PDF individual.');
    }
}

// Exportar a Excel
function exportToExcel() {
    // Crear CSV simple
    let csv = 'Nombre,Dirección,Categoría,Región,Municipio,ISP,IP,Latitud,Longitud\n';

    farmaciasData.forEach(f => {
        csv += `"${f.nombre}","${f.direccion}","${f.categoria || ''}","${f.region}","${f.municipio}","${f.isp || ''}","${f.ip || ''}",${f.latitud},${f.longitud}\n`;
    });

    // Crear blob y descargar
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);

    link.setAttribute('href', url);
    link.setAttribute('download', `farmacias_reporte_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
