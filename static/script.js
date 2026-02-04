// Configuration
const API_BASE_URL = '/api/v1';
const ITEMS_PER_PAGE = 12;

// State Management
let state = {
    currentPage: 1,
    currentSection: 'products',
    products: [],
    warehouseItems: [],
    theme: 'dark',
    currentProductId: null,
    currentWarehouseItemId: null
};

// DOM Elements
const elements = {
    loading: document.getElementById('loading'),
    navMenu: document.getElementById('navMenu'),
    navToggle: document.getElementById('navToggle'),
    themeToggle: document.getElementById('themeToggle'),
    healthStatus: document.getElementById('healthStatus'),
    sections: document.querySelectorAll('.section'),
    navItems: document.querySelectorAll('.nav-item'),
    productsGrid: document.getElementById('productsGrid'),
    productSearch: document.getElementById('productSearch'),
    currentPage: document.getElementById('currentPage'),
    prevPage: document.getElementById('prevPage'),
    nextPage: document.getElementById('nextPage'),
    warehouseSearch: document.getElementById('warehouseSearch'),
    searchBtn: document.getElementById('searchBtn'),
    addItemBtn: document.getElementById('addItemBtn'),
    warehouseTable: document.querySelector('#warehouseTable tbody'),
    addItemModal: document.getElementById('addItemModal'),
    addItemForm: document.getElementById('addItemForm'),
    deliveryWeight: document.getElementById('deliveryWeight'),
    weightSlider: document.getElementById('weightSlider'),
    deliveryDistance: document.getElementById('deliveryDistance'),
    distanceSlider: document.getElementById('distanceSlider'),
    deliveryMethod: document.getElementById('deliveryMethod'),
    isUrgent: document.getElementById('isUrgent'),
    hasLift: document.getElementById('hasLift'),
    deliveryFloor: document.getElementById('deliveryFloor'),
    calculateBtn: document.getElementById('calculateBtn'),
    baseCost: document.getElementById('baseCost'),
    weightCost: document.getElementById('weightCost'),
    distanceCost: document.getElementById('distanceCost'),
    urgentCost: document.getElementById('urgentCost'),
    floorCost: document.getElementById('floorCost'),
    totalCost: document.getElementById('totalCost'),
    deliveryDays: document.getElementById('deliveryDays'),
    deliveryTime: document.getElementById('deliveryTime'),
    generateReportBtn: document.getElementById('generateReportBtn'),
    reportResults: document.getElementById('reportResults'),
    updatePriceModal: document.getElementById('updatePriceModal'),
    updatePriceForm: document.getElementById('updatePriceForm'),
    newPrice: document.getElementById('newPrice'),
    notificationContainer: document.getElementById('notificationContainer'),
    scrollToTop: document.getElementById('scrollToTop')
};

// API Service
const api = {
    async healthCheck() {
        try {
            const response = await fetch('/api/health');
            return response.ok;
        } catch {
            return false;
        }
    },

    async getProducts(skip = 0, limit = ITEMS_PER_PAGE) {
        const response = await fetch(`${API_BASE_URL}/products/?skip=${skip}&limit=${limit}`);
        return response.json();
    },

    async updatePrice(productId, newPrice) {
        const response = await fetch(`${API_BASE_URL}/products/${productId}/update-price`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ new_price: newPrice })
        });
        if (!response.ok) throw new Error('Failed to update price');
        return response.json();
    },

    async searchWarehouse(query, skip = 0, limit = 100) {
        const params = new URLSearchParams({ query, skip, limit });
        const response = await fetch(`${API_BASE_URL}/warehouse/search?${params}`);
        return response.json();
    },

    async addWarehouseItem(data) {
        const response = await fetch(`${API_BASE_URL}/warehouse/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!response.ok) throw new Error('Failed to add item');
        return response.json();
    },

    async updateWarehouseQuantity(itemId, quantity) {
        const response = await fetch(`${API_BASE_URL}/warehouse/${itemId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ quantity })
        });
        if (!response.ok) throw new Error('Failed to update quantity');
        return response.json();
    },

    async calculateDelivery(data) {
        const response = await fetch(`${API_BASE_URL}/delivery/calculate-cost/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return response.json();
    },

    async createPriceReport() {
        const response = await fetch(`${API_BASE_URL}/prices/create-report/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        return response.json();
    }
};

// (Rest of user-provided script.js: ui helpers, handlers, WarehouseApp class, DOMContentLoaded init, service worker registration with '/sw.js')

class JYSKApp {
    constructor() {
        this.apiBase = API_BASE_URL; // Работаем с тем же доменом
        this.currentSection = 'delivery';
        this.init();
    }

    init() {
        this.setupNavigation();
        this.setupDeliveryCalculator();
        this.setupWarehouse();
        this.setupPrices();
        this.setupProducts();
        this.setupEventListeners();
    }

    // Navigation
    setupNavigation() {
        const navButtons = document.querySelectorAll('.nav-btn');
        navButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const section = e.target.closest('.nav-btn').dataset.section;
                this.switchSection(section);
            });
        });
    }

    switchSection(sectionName) {
        // Hide all sections
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });
        
        // Remove active class from all nav buttons
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        // Show selected section
        document.getElementById(sectionName).classList.add('active');
        
        // Add active class to clicked button
        document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');
        
        this.currentSection = sectionName;
        
        // Load data for specific sections
        if (sectionName === 'products') {
            this.loadProducts();
        }
    }

    // Delivery Calculator
    setupDeliveryCalculator() {
        const deliveryForm = document.getElementById('delivery-form');
        if (deliveryForm) {
            deliveryForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.calculateDelivery();
            });
        }
    }

    async calculateDelivery() {
        const formData = {
            weight: parseFloat(document.getElementById('weight').value),
            distance: parseFloat(document.getElementById('distance').value),
            delivery_method: document.getElementById('method').value,
            is_urgent: document.getElementById('urgent').checked,
            has_lift: document.getElementById('has-lift').checked,
            floor: parseInt(document.getElementById('floor').value)
        };

        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/delivery/calculate-cost/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            if (response.ok) {
                const result = await response.json();
                this.displayDeliveryResult(result);
                this.showToast('Расчет выполнен успешно', 'success');
            } else {
                throw new Error('Ошибка расчета');
            }
        } catch (error) {
            // Fallback to local calculation
            const result = this.calculateDeliveryLocally(formData);
            this.displayDeliveryResult(result);
            this.showToast('Расчет выполнен локально', 'info');
        } finally {
            this.hideLoading();
        }
    }

    calculateDeliveryLocally(data) {
        const baseCost = 50;
        let weightCost = data.weight > 5 ? (data.weight - 5) * 10 : 0;
        let distanceCost = data.distance > 10 ? (data.distance - 10) * 5 : 0;
        let urgentCost = data.is_urgent ? 100 : 0;
        let floorCost = data.has_lift && data.floor > 1 ? (data.floor - 1) * 20 : 0;
        
        // Method multiplier
        let methodMultiplier = 1;
        switch(data.delivery_method) {
            case 'курьер': methodMultiplier = 1.2; break;
            case 'самовывоз': methodMultiplier = 0.5; break;
            case 'почта': methodMultiplier = 0.8; break;
            case 'экспресс-доставка': methodMultiplier = 1.5; break;
        }
        
        const totalCost = (baseCost + weightCost + distanceCost + urgentCost + floorCost) * methodMultiplier;
        const deliveryDays = data.is_urgent ? 1 : Math.ceil(data.distance / 50);
        
        return {
            base_cost: baseCost,
            weight_cost: weightCost,
            distance_cost: distanceCost,
            urgent_cost: urgentCost,
            floor_cost: floorCost,
            total_cost: totalCost,
            delivery_days: deliveryDays
        };
    }

    displayDeliveryResult(result) {
        const resultDiv = document.getElementById('delivery-result');
        document.getElementById('base-cost').textContent = `${result.base_cost.toFixed(2)} сомони`;
        document.getElementById('weight-cost').textContent = `${result.weight_cost.toFixed(2)} сомони`;
        document.getElementById('distance-cost').textContent = `${result.distance_cost.toFixed(2)} сомони`;
        document.getElementById('urgent-cost').textContent = `${result.urgent_cost.toFixed(2)} сомони`;
        document.getElementById('floor-cost').textContent = `${result.floor_cost.toFixed(2)} сомони`;
        document.getElementById('total-cost').textContent = `${result.total_cost.toFixed(2)} сомони`;
        document.getElementById('delivery-days').textContent = `${result.delivery_days} дней`;
        
        resultDiv.classList.remove('hidden');
        resultDiv.classList.add('fade-in');
    }

    // Warehouse Management
    setupWarehouse() {
        const searchBtn = document.getElementById('search-btn');
        const searchInput = document.getElementById('warehouse-search');
        const addForm = document.getElementById('add-item-form');

        if (searchBtn) {
            searchBtn.addEventListener('click', () => this.searchWarehouseItems());
        }
        
        if (searchInput) {
            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchWarehouseItems();
                }
            });
        }
        
        if (addForm) {
            addForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.addWarehouseItem();
            });
        }
    }

    async searchWarehouseItems() {
        const searchTerm = document.getElementById('warehouse-search').value;
        if (!searchTerm.trim()) {
            this.showToast('Введите поисковый запрос', 'warning');
            return;
        }

        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/warehouse/search?query=${encodeURIComponent(searchTerm)}`);
            
            if (response.ok) {
                const items = await response.json();
                this.displayWarehouseResults(items);
            } else {
                throw new Error('Ошибка поиска');
            }
        } catch (error) {
            // Fallback to mock data
            const mockItems = this.getMockWarehouseItems(searchTerm);
            this.displayWarehouseResults(mockItems);
            this.showToast('Поиск выполнен с тестовыми данными', 'info');
        } finally {
            this.hideLoading();
        }
    }

    getMockWarehouseItems(searchTerm) {
        return [
            {
                id: 1,
                name: `Диван ${searchTerm}`,
                quantity: 5,
                location: 'Склад А-01',
                price: 1500
            },
            {
                id: 2,
                name: `Стол ${searchTerm}`,
                quantity: 12,
                location: 'Склад Б-03',
                price: 800
            }
        ];
    }

    displayWarehouseResults(items) {
        const resultsDiv = document.getElementById('warehouse-results');
        
        if (items.length === 0) {
            resultsDiv.innerHTML = '<p>Товары не найдены</p>';
            return;
        }
        
        const html = items.map(item => `
            <div class="result-item-card">
                <h4>${item.name}</h4>
                <p><strong>Количество:</strong> ${item.quantity} шт.</p>
                <p><strong>Местоположение:</strong> ${item.location}</p>
                <p><strong>Цена:</strong> ${item.price} сомони</p>
                <div style="margin-top: 10px;">
                    <button class="btn btn-sm btn-primary" onclick="app.updateWarehouseQuantity(${item.id}, ${item.quantity + 1})">
                        <i class="fas fa-plus"></i> +1
                    </button>
                    <button class="btn btn-sm btn-warning" onclick="app.updateWarehouseQuantity(${item.id}, ${item.quantity - 1})">
                        <i class="fas fa-minus"></i> -1
                    </button>
                </div>
            </div>
        `).join('');
        
        resultsDiv.innerHTML = html;
    }

    async addWarehouseItem() {
        const itemData = {
            name: document.getElementById('item-name').value,
            quantity: parseInt(document.getElementById('item-quantity').value),
            location: document.getElementById('item-location').value,
            price: parseFloat(document.getElementById('item-price').value)
        };

        if (!itemData.name || !itemData.quantity || !itemData.location || !itemData.price) {
            this.showToast('Заполните все поля', 'warning');
            return;
        }

        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/warehouse/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(itemData)
            });

            if (response.ok) {
                const result = await response.json();
                this.showToast('Товар добавлен на склад', 'success');
                document.getElementById('add-item-form').reset();
                
                // Обновляем список товаров
                this.searchWarehouseItems();
            } else {
                throw new Error('Ошибка добавления');
            }
        } catch (error) {
            this.showToast('Ошибка при добавлении товара', 'error');
        } finally {
            this.hideLoading();
        }
    }

    // Prices Analysis
    setupPrices() {
        const analyzeBtn = document.getElementById('analyze-prices-btn');
        if (analyzeBtn) {
            analyzeBtn.addEventListener('click', () => this.analyzePrices());
        }
    }

    async analyzePrices() {
        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/prices/create-report/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            if (response.ok) {
                const result = await response.json();
                this.displayPricesResults(result);
                this.showToast('Анализ цен выполнен', 'success');
            } else {
                throw new Error('Ошибка анализа');
            }
        } catch (error) {
            // Fallback to mock data
            const mockResult = this.getMockPricesResult();
            this.displayPricesResults(mockResult);
            this.showToast('Анализ выполнен с тестовыми данными', 'info');
        } finally {
            this.hideLoading();
        }
    }

    getMockPricesResult() {
        return {
            comparisons_count: 15,
            cheaper_products: 8,
            expensive_products: 7,
            average_difference: 12.5,
            csv_file: 'price_report_mock.csv',
            json_file: 'price_report_mock.json'
        };
    }

    displayPricesResults(result) {
        const resultsDiv = document.getElementById('prices-results');
        
        const html = `
            <div class="result-item-card">
                <h4>Результаты анализа цен</h4>
                <p><strong>Всего сравнений:</strong> ${result.comparisons_count}</p>
                <p><strong>Товаров дешевле конкурентов:</strong> ${result.cheaper_products}</p>
                <p><strong>Товаров дороже конкурентов:</strong> ${result.expensive_products}</p>
                <p><strong>Средняя разница в цене:</strong> ${result.average_difference}%</p>
                <p><strong>CSV отчет:</strong> ${result.csv_file}</p>
                <p><strong>JSON отчет:</strong> ${result.json_file}</p>
            </div>
        `;
        
        resultsDiv.innerHTML = html;
    }

    // Products Management
    setupProducts() {
        // Products are loaded when section is switched
    }

    async loadProducts() {
        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/products/`);
            
            if (response.ok) {
                const products = await response.json();
                this.displayProducts(products);
            } else {
                throw new Error('Ошибка загрузки товаров');
            }
        } catch (error) {
            // Fallback to mock data
            const mockProducts = this.getMockProducts();
            this.displayProducts(mockProducts);
            this.showToast('Загружены тестовые данные товаров', 'info');
        } finally {
            this.hideLoading();
        }
    }

    getMockProducts() {
        return [
            { id: 1, name: 'Диван JYSK Stockholm', price: 1500, currency: 'TJS' },
            { id: 2, name: 'Стол обеденный JYSK', price: 800, currency: 'TJS' },
            { id: 3, name: 'Кресло JYSK Malmö', price: 1200, currency: 'TJS' },
            { id: 4, name: 'Шкаф JYSK Oslo', price: 2000, currency: 'TJS' },
            { id: 5, name: 'Кровать JYSK Copenhagen', price: 1800, currency: 'TJS' }
        ];
    }

    displayProducts(products) {
        const tbody = document.querySelector('#products-table tbody');
        
        const html = products.map(product => `
            <tr>
                <td>${product.id}</td>
                <td>${product.name}</td>
                <td>${product.price}</td>
                <td>${product.currency}</td>
                <td>
                    <button class="btn btn-sm btn-primary" onclick="app.updateProductPrice(${product.id})">
                        <i class="fas fa-edit"></i> Обновить цену
                    </button>
                </td>
            </tr>
        `).join('');
        
        tbody.innerHTML = html;
    }

    async updateProductPrice(productId) {
        const newPrice = prompt('Введите новую цену:');
        if (!newPrice || isNaN(newPrice)) {
            this.showToast('Некорректная цена', 'error');
            return;
        }

        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/products/${productId}/update-price`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ new_price: parseFloat(newPrice) })
            });

            if (response.ok) {
                const result = await response.json();
                this.showToast('Цена обновлена', 'success');
                this.loadProducts(); // Reload products
            } else {
                throw new Error('Ошибка обновления цены');
            }
        } catch (error) {
            this.showToast('Ошибка при обновлении цены', 'error');
        } finally {
            this.hideLoading();
        }
    }

    // Utility Functions
    setupEventListeners() {
        // Add any global event listeners here
    }

    showLoading() {
        document.getElementById('loading').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading').classList.add('hidden');
    }

    showToast(message, type = 'info') {
        const toastContainer = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = this.getToastIcon(type);
        toast.innerHTML = `<i class="fas ${icon}"></i> ${message}`;
        
        toastContainer.appendChild(toast);
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            toast.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                toast.remove();
            }, 300);
        }, 3000);
    }

    getToastIcon(type) {
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        return icons[type] || icons.info;
    }

    async updateWarehouseQuantity(itemId, newQuantity) {
        if (newQuantity < 0) {
            this.showToast('Количество не может быть отрицательным', 'error');
            return;
        }

        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiBase}/api/v1/warehouse/${itemId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ quantity: newQuantity })
            });

            if (response.ok) {
                this.showToast('Количество обновлено', 'success');
                this.searchWarehouseItems(); // Reload search results
            } else {
                throw new Error('Ошибка обновления');
            }
        } catch (error) {
            this.showToast('Ошибка при обновлении количества', 'error');
        } finally {
            this.hideLoading();
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new JYSKApp();
});

// Add some CSS classes dynamically
const style = document.createElement('style');
style.textContent = `
    .btn-sm {
        padding: 6px 12px;
        font-size: 0.8rem;
    }
`;
document.head.appendChild(style);
