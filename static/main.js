// Cart State
let cart = JSON.parse(localStorage.getItem('canteen_cart')) || [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    updateCartUI();
});

function saveCart() {
    localStorage.setItem('canteen_cart', JSON.stringify(cart));
    updateCartUI();
}

function addToCart(id, name, price, btnElement) {
    const existing = cart.find(item => item.id === id);
    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({ id, name, price, quantity: 1 });
    }
    saveCart();
    
    if (btnElement) {
        const originalText = btnElement.innerHTML;
        btnElement.innerHTML = '<i class="bi bi-check2-circle"></i> Added!';
        btnElement.classList.replace('btn-outline-success', 'btn-success');
        setTimeout(() => {
            btnElement.innerHTML = originalText;
            btnElement.classList.replace('btn-success', 'btn-outline-success');
        }, 1500);
    }
}

function removeFromCart(id) {
    cart = cart.filter(item => item.id !== id);
    saveCart();
}

function changeQuantity(id, delta) {
    const item = cart.find(item => item.id === id);
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) {
            removeFromCart(id);
        } else {
            saveCart();
        }
    }
}

function clearCart() {
    cart = [];
    saveCart();
}

function updateCartUI() {
    // Update badge count
    const countBadge = document.getElementById('cart-count');
    if (countBadge) {
        const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
        countBadge.innerText = totalItems;
    }

    // Update modal content
    const cartContainer = document.getElementById('cart-items');
    const cartTotalEl = document.getElementById('cart-total');
    
    if (cartContainer && cartTotalEl) {
        if (cart.length === 0) {
            cartContainer.innerHTML = '<p class="text-center text-muted">Your cart is empty.</p>';
            cartTotalEl.innerText = '₹0.00';
            return;
        }

        let html = '';
        let total = 0;
        cart.forEach(item => {
            const itemTotal = item.price * item.quantity;
            total += itemTotal;
            html += `
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <div>
                        <h6 class="mb-0">${item.name}</h6>
                        <small class="text-muted">₹${item.price.toFixed(2)} x ${item.quantity}</small>
                    </div>
                    <div class="d-flex align-items-center">
                        <button class="btn btn-sm btn-outline-secondary me-2" onclick="changeQuantity(${item.id}, -1)">-</button>
                        <span>${item.quantity}</span>
                        <button class="btn btn-sm btn-outline-secondary ms-2 me-3" onclick="changeQuantity(${item.id}, 1)">+</button>
                        <button class="btn btn-sm btn-danger" onclick="removeFromCart(${item.id})"><i class="bi bi-trash"></i></button>
                    </div>
                </div>
            `;
        });
        cartContainer.innerHTML = html;
        cartTotalEl.innerText = `₹${total.toFixed(2)}`;
    }
}

async function checkout() {
    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    const confirmBtn = document.querySelector('.modal-footer .btn-primary');
    confirmBtn.disabled = true;
    confirmBtn.innerText = 'Processing...';

    try {
        const response = await fetch('/order', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ cart: cart, payment_method: 'Cash' })
        });

        const data = await response.json();
        
        if (response.ok && data.success) {
            alert('Order placed successfully! Order ID: ' + data.order_id);
            clearCart();
            const modalEl = document.getElementById('cartModal');
            const modal = bootstrap.Modal.getInstance(modalEl);
            modal.hide();
            window.location.href = '/orders';
        } else {
            alert(data.error || 'Failed to place order.');
        }
    } catch (err) {
        console.error(err);
        alert('A network error occurred.');
    } finally {
        confirmBtn.disabled = false;
        confirmBtn.innerText = 'Checkout';
    }
}

async function viewOrder(id) {
    try {
        const response = await fetch(`/order/${id}`, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });
        
        if (!response.ok) throw new Error('Failed to fetch order');
        
        const data = await response.json();
        
        document.getElementById('modalOrderId').innerText = `#${data.order.id}`;
        document.getElementById('modalOrderTotal').innerText = `₹${data.order.total_amount.toFixed(2)}`;
        
        const list = document.getElementById('orderItemsList');
        list.innerHTML = '';
        
        data.items.forEach(item => {
            list.innerHTML += `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    ${item.name}
                    <span class="badge bg-primary rounded-pill">${item.quantity} x ₹${item.price_at_time.toFixed(2)}</span>
                </li>
            `;
        });
        
        const modal = new bootstrap.Modal(document.getElementById('orderDetailModal'));
        modal.show();
    } catch (err) {
        alert(err.message);
    }
}

async function cancelOrder(id) {
    if (!confirm('Are you sure you want to cancel this order?')) return;
    
    try {
        const response = await fetch(`/order/${id}/cancel`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (response.ok && data.success) {
            alert('Order cancelled successfully.');
            location.reload();
        } else {
            alert(data.error || 'Failed to cancel order.');
        }
    } catch (err) {
        alert('A network error occurred.');
    }
}
