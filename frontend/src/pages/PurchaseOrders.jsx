import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import api from '../api/client';

const emptyItem = () => ({ productId: '', quantity: '1', unitCost: '' });

export default function PurchaseOrders() {
  const [orders, setOrders] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [products, setProducts] = useState([]);
  const [form, setForm] = useState({
    supplierId: '',
    orderDate: new Date().toISOString().slice(0, 10),
    items: [emptyItem()],
  });

  const load = async () => {
    const [orderResponse, supplierResponse, productResponse] = await Promise.all([
      api.get('/api/purchase-orders'),
      api.get('/api/suppliers'),
      api.get('/api/products', { params: { size: 100 } }),
    ]);
    setOrders(orderResponse.data);
    setSuppliers(supplierResponse.data);
    setProducts(productResponse.data.items);
  };

  useEffect(() => {
    load().catch((error) => toast.error(error.userMessage));
  }, []);

  const updateItem = (index, key, value) => {
    setForm({
      ...form,
      items: form.items.map((item, itemIndex) =>
        itemIndex === index ? { ...item, [key]: value } : item,
      ),
    });
  };

  const submit = async (event) => {
    event.preventDefault();
    try {
      await api.post('/api/purchase-orders', {
        supplierId: Number(form.supplierId),
        orderDate: form.orderDate,
        items: form.items.map((item) => ({
          productId: Number(item.productId),
          quantity: Number(item.quantity),
          unitCost: Number(item.unitCost),
        })),
      });
      toast.success('Purchase order created');
      setForm({ ...form, supplierId: '', items: [emptyItem()] });
      await load();
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  const receive = async (id) => {
    try {
      await api.post(`/api/purchase-orders/${id}/receive`);
      toast.success('Order received and stock updated');
      await load();
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  return (
    <div>
      <h2 className="mb-6 text-2xl font-bold">Purchase Orders</h2>
      <form onSubmit={submit} className="card mb-6 space-y-4">
        <div className="grid gap-3 md:grid-cols-2">
          <select
            className="input"
            required
            value={form.supplierId}
            onChange={(event) => setForm({ ...form, supplierId: event.target.value })}
          >
            <option value="">Supplier</option>
            {suppliers.map((supplier) => (
              <option key={supplier.id} value={supplier.id}>{supplier.name}</option>
            ))}
          </select>
          <input
            className="input"
            type="date"
            required
            value={form.orderDate}
            onChange={(event) => setForm({ ...form, orderDate: event.target.value })}
          />
        </div>
        {form.items.map((item, index) => (
          <div className="grid gap-3 border-t pt-4 md:grid-cols-4" key={index}>
            <select
              className="input"
              required
              aria-label={`Product for item ${index + 1}`}
              value={item.productId}
              onChange={(event) => updateItem(index, 'productId', event.target.value)}
            >
              <option value="">Product</option>
              {products.map((product) => (
                <option key={product.id} value={product.id}>{product.name}</option>
              ))}
            </select>
            <input
              className="input"
              type="number"
              min="1"
              required
              placeholder="Quantity"
              value={item.quantity}
              onChange={(event) => updateItem(index, 'quantity', event.target.value)}
            />
            <input
              className="input"
              type="number"
              min="0"
              step="0.01"
              required
              placeholder="Unit cost"
              value={item.unitCost}
              onChange={(event) => updateItem(index, 'unitCost', event.target.value)}
            />
            <button
              className="rounded-lg border px-3 py-2 text-sm disabled:opacity-50"
              type="button"
              disabled={form.items.length === 1}
              onClick={() => setForm({
                ...form,
                items: form.items.filter((_, itemIndex) => itemIndex !== index),
              })}
            >
              Remove item
            </button>
          </div>
        ))}
        <div className="flex flex-wrap gap-3">
          <button
            className="rounded-lg border px-4 py-2 text-sm"
            type="button"
            onClick={() => setForm({ ...form, items: [...form.items, emptyItem()] })}
          >
            Add item
          </button>
          <button className="btn" type="submit">Create purchase order</button>
        </div>
      </form>

      <section className="card">
        <h3 className="mb-3 font-semibold">Purchase order history</h3>
        {orders.length === 0 && <p className="text-sm text-slate-500">No purchase orders found.</p>}
        {orders.map((order) => (
          <div key={order.id} className="flex flex-wrap justify-between gap-3 border-b py-3">
            <div>
              <b>PO #{order.id}</b> · {order.supplierName} · {order.status}
              <p className="text-sm text-slate-500">
                {order.items.map((item) => `${item.productName} × ${item.quantity}`).join(', ')}
              </p>
            </div>
            {['DRAFT', 'ORDERED'].includes(order.status) && (
              <button className="btn" onClick={() => receive(order.id)}>Receive</button>
            )}
          </div>
        ))}
      </section>
    </div>
  );
}
