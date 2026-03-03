// AIOS Knowledge Graph Visualization
// Main application logic

let cy = null;
let showLabels = true;

// Initialize Cytoscape
function initCytoscape() {
    try {
        const container = document.getElementById('cy');
        
        if (!container) {
            console.error('Container element #cy not found');
            return;
        }
        
        // 检查 cytoscape 是否已加载
        if (typeof cytoscape === 'undefined') {
            console.error('Cytoscape library not loaded');
            return;
        }
        
        // 注册 cose-bilkent 布局（如果可用）
        if (typeof cytoscapeCoseBilkent !== 'undefined') {
            cytoscape.use(cytoscapeCoseBilkent);
            console.log('cose-bilkent layout registered');
        } else {
            console.warn('cose-bilkent layout not available, will use fallback layouts');
        }
        
        cy = cytoscape({
            container: container,
            
            style: [
                {
                    selector: 'node',
                    style: {
                        'background-color': 'data(color)',
                        'label': 'data(label)',
                        'width': 40,
                        'height': 40,
                        'font-size': 12,
                        'text-valign': 'center',
                        'text-halign': 'center',
                        'color': '#333',
                        'text-outline-width': 2,
                        'text-outline-color': '#fff',
                        'border-width': 2,
                        'border-color': '#fff',
                        'overlay-padding': 6,
                    }
                },
                {
                    selector: 'node:selected',
                    style: {
                        'border-width': 4,
                        'border-color': '#667eea',
                        'background-color': '#667eea',
                    }
                },
                {
                    selector: 'edge',
                    style: {
                        'width': 2,
                        'line-color': '#999',
                        'target-arrow-color': '#999',
                        'target-arrow-shape': 'triangle',
                        'curve-style': 'bezier',
                        'label': 'data(label)',
                        'font-size': 10,
                        'text-rotation': 'autorotate',
                        'text-margin-y': -10,
                        'color': '#666',
                        'text-outline-width': 2,
                        'text-outline-color': '#fff',
                    }
                },
                {
                    selector: 'edge[lineStyle="dashed"]',
                    style: {
                        'line-style': 'dashed',
                        'line-dash-pattern': [6, 3],
                    }
                },
                {
                    selector: 'edge:selected',
                    style: {
                        'line-color': '#667eea',
                        'target-arrow-color': '#667eea',
                        'width': 3,
                    }
                }
            ],
            
            layout: {
                name: 'grid',  // 使用 grid 作为默认布局，避免依赖 cose-bilkent
                animate: true,
                animationDuration: 1000,
            }
        });

        // Event handlers
        cy.on('tap', 'node', function(evt) {
            const node = evt.target;
            showNodeInfo(node);
            updateStats();
        });

        cy.on('tap', 'edge', function(evt) {
            const edge = evt.target;
            showEdgeInfo(edge);
            updateStats();
        });

        cy.on('tap', function(evt) {
            if (evt.target === cy) {
                closeInfo();
                updateStats();
            }
        });

        cy.on('select unselect', function() {
            updateStats();
        });
        
        console.log('Cytoscape initialized successfully');
        
    } catch (error) {
        console.error('Error initializing Cytoscape:', error);
    }
}

// Load graph data from API
async function loadGraph() {
    const apiUrl = document.getElementById('apiUrl').value;
    const maxNodes = document.getElementById('maxNodes').value;
    const errorMsg = document.getElementById('errorMsg');
    const loading = document.getElementById('loading');
    
    errorMsg.innerHTML = '';
    loading.style.display = 'block';
    
    // 确保 cy 已初始化
    if (!cy) {
        console.warn('Cytoscape not initialized, initializing now...');
        initCytoscape();
        
        // 如果仍然为 null，显示错误
        if (!cy) {
            errorMsg.innerHTML = `<div class="error">可视化引擎初始化失败</div>`;
            loading.style.display = 'none';
            return;
        }
    }
    
    try {
        const response = await fetch(`${apiUrl}/visualization/graph?max_nodes=${maxNodes}`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        
        // Transform data for Cytoscape
        const elements = [];
        
        // Add nodes
        data.nodes.forEach(node => {
            elements.push({
                group: 'nodes',
                data: {
                    id: node.data.id,
                    label: node.data.label,
                    type: node.data.type,
                    confidence: node.data.confidence,
                    color: node.style['background-color'] || '#95a5a6'
                }
            });
        });
        
        // Add edges
        data.edges.forEach(edge => {
            elements.push({
                group: 'edges',
                data: {
                    source: edge.data.source,
                    target: edge.data.target,
                    label: edge.data.label,
                    confidence: edge.data.confidence,
                    lineStyle: edge.style['line-style']
                }
            });
        });
        
        // Update graph
        cy.elements().remove();
        cy.add(elements);
        
        // Apply layout
        applyLayout();
        
        // Update stats
        updateStats();
        
        loading.style.display = 'none';
        
    } catch (error) {
        console.error('Error loading graph:', error);
        errorMsg.innerHTML = `<div class="error">加载失败: ${error.message}</div>`;
        loading.style.display = 'none';
    }
}

// Apply selected layout
function applyLayout() {
    if (!cy) return;
    
    const layoutName = document.getElementById('layoutSelect').value;
    
    // 检查 cose-bilkent 是否可用
    const hasCoseBilkent = typeof cytoscapeCoseBilkent !== 'undefined';
    
    const layoutOptions = {
        'cose-bilkent': hasCoseBilkent ? {
            name: 'cose-bilkent',
            animate: true,
            animationDuration: 1000,
            nodeDimensionsIncludeLabels: true,
            idealEdgeLength: 100,
            nodeRepulsion: 4500,
            gravity: 0.25,
        } : {
            // 如果 cose-bilkent 不可用，使用 cose 作为替代
            name: 'cose',
            animate: true,
            animationDuration: 1000,
        },
        'circle': {
            name: 'circle',
            animate: true,
            animationDuration: 1000,
        },
        'grid': {
            name: 'grid',
            animate: true,
            animationDuration: 1000,
            rows: undefined,
            cols: undefined,
        },
        'concentric': {
            name: 'concentric',
            animate: true,
            animationDuration: 1000,
            concentric: function(node) {
                return node.degree();
            },
            levelWidth: function() {
                return 2;
            }
        }
    };
    
    const layout = cy.layout(layoutOptions[layoutName]);
    layout.run();
}

// Show node information
function showNodeInfo(node) {
    const infoPanel = document.getElementById('infoPanel');
    const infoTitle = document.getElementById('infoTitle');
    const infoContent = document.getElementById('infoContent');
    
    infoTitle.textContent = node.data('label');
    
    const neighbors = node.neighborhood('node').length;
    const degree = node.degree();
    
    infoContent.innerHTML = `
        <div class="info-item">
            <span class="info-label">ID:</span>
            <span class="info-value">${node.data('id')}</span>
        </div>
        <div class="info-item">
            <span class="info-label">类型:</span>
            <span class="info-value">${node.data('type')}</span>
        </div>
        <div class="info-item">
            <span class="info-label">置信度:</span>
            <span class="info-value">${(node.data('confidence') * 100).toFixed(1)}%</span>
        </div>
        <div class="info-item">
            <span class="info-label">邻居数:</span>
            <span class="info-value">${neighbors}</span>
        </div>
        <div class="info-item">
            <span class="info-label">度数:</span>
            <span class="info-value">${degree}</span>
        </div>
    `;
    
    infoPanel.classList.add('active');
}

// Show edge information
function showEdgeInfo(edge) {
    const infoPanel = document.getElementById('infoPanel');
    const infoTitle = document.getElementById('infoTitle');
    const infoContent = document.getElementById('infoContent');
    
    const sourceNode = cy.getElementById(edge.data('source'));
    const targetNode = cy.getElementById(edge.data('target'));
    
    infoTitle.textContent = edge.data('label');
    
    infoContent.innerHTML = `
        <div class="info-item">
            <span class="info-label">源节点:</span>
            <span class="info-value">${sourceNode.data('label')}</span>
        </div>
        <div class="info-item">
            <span class="info-label">目标节点:</span>
            <span class="info-value">${targetNode.data('label')}</span>
        </div>
        <div class="info-item">
            <span class="info-label">关系类型:</span>
            <span class="info-value">${edge.data('label')}</span>
        </div>
        <div class="info-item">
            <span class="info-label">置信度:</span>
            <span class="info-value">${(edge.data('confidence') * 100).toFixed(1)}%</span>
        </div>
        <div class="info-item">
            <span class="info-label">推断关系:</span>
            <span class="info-value">${edge.data('lineStyle') === 'dashed' ? '是' : '否'}</span>
        </div>
    `;
    
    infoPanel.classList.add('active');
}

// Close info panel
function closeInfo() {
    document.getElementById('infoPanel').classList.remove('active');
}

// Update statistics
function updateStats() {
    if (!cy) return;
    
    const nodeCount = cy.nodes().length;
    const edgeCount = cy.edges().length;
    const selectedCount = cy.$(':selected').length;
    
    document.getElementById('nodeCount').textContent = nodeCount;
    document.getElementById('edgeCount').textContent = edgeCount;
    document.getElementById('selectedCount').textContent = selectedCount;
}

// Toolbar functions
function fitGraph() {
    if (!cy) return;
    cy.fit(null, 50);
}

function centerGraph() {
    if (!cy) return;
    cy.center();
}

function zoomIn() {
    if (!cy) return;
    cy.zoom(cy.zoom() * 1.2);
    cy.center();
}

function zoomOut() {
    if (!cy) return;
    cy.zoom(cy.zoom() * 0.8);
    cy.center();
}

function toggleLabels() {
    if (!cy) return;
    
    showLabels = !showLabels;
    
    if (showLabels) {
        cy.style()
            .selector('node')
            .style('label', 'data(label)')
            .selector('edge')
            .style('label', 'data(label)')
            .update();
    } else {
        cy.style()
            .selector('node')
            .style('label', '')
            .selector('edge')
            .style('label', '')
            .update();
    }
}

function resetView() {
    if (!cy) return;
    cy.fit(null, 50);
    cy.zoom(1);
    cy.center();
}

function exportImage() {
    if (!cy) {
        alert('可视化引擎未初始化');
        return;
    }
    
    const png = cy.png({
        output: 'blob',
        bg: 'white',
        full: true,
        scale: 2
    });
    
    const url = URL.createObjectURL(png);
    const link = document.createElement('a');
    link.href = url;
    link.download = `knowledge-graph-${Date.now()}.png`;
    link.click();
    URL.revokeObjectURL(url);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initCytoscape();
    updateStats();
});
