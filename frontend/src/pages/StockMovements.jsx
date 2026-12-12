import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import api from '../api/client';

export default function StockMovements() {
  const [products, setProducts] = useState([]);
  const [rows, setRows] = useState([]);
  const [filter, setFilter] = useState({ productId: '', transactionType: '' });
  const [form, setForm] = useState({
    productId: '',
    quantity: '',
    type: 'issue',
    reference: '',
    note: '',
  });

  const load = async () => {
    const [productResponse, transactionResponse] = await Promise.all([
      api.get('/api/products', { params: { size: 100 } }),
      api.get('/api/transactions', {
        params: {
          productId: filter.productId || undefined,
          transactionType: filter.transactionType || undefined,
          size: 100,
        },
      }),
    ]);
    setProducts(productResponse.data.items);
    setRows(transactionResponse.data.items);
  };

  useEffect(() => {
    load().catch((error) => toast.error(error.userMessage));
  }, [filter]);

  const submit = async (event) => {
    event.preventDefault();
    try {
      await api.post(`/api/stock/${form.type}`, {
        productId: Number(form.productId),
        quantity: Number(form.quantity),
        reference: form.reference || undefined,
        note: form.note || undefined,
      });
      toast.success('Stock updated');
      setForm({ ...form, quantity: '', reference: '', note: '' });
      await load();
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  return (
    <div>
      <h2 className="mb-6 text-2xl font-bold">Stock Movements</h2>
      <form onSubmit={submit} className="card mb-6 grid gap-3 md:grid-cols-2 xl:grid-cols-5">
        <select
          className="input"
          required
          value={form.productId}
          onChange={(event) => setForm({ ...form, productId: event.target.value })}
        >
          <option value="">Product</option>
          {products.map((product) => (
            <option key={product.id} value={product.id}>
              {product.name} ({product.currentStock})
            </option>
          ))}
        </select>
        <select
          className="input"
          value={form.type}
          onChange={(event) => setForm({ ...form, type: event.target.value })}
        >
          <option value="issue">Issue</option>
          <option value="receipt">Receipt</option>
          <option value="adjust">Adjustment</option>
        </select>
        <input
          className="input"
          type="number"
          min={form.type === 'adjust' ? undefined : '1'}
          required
          placeholder={form.type === 'adjust' ? 'Adjustment (+/-)' : 'Quantity'}
          value={form.quantity}
          onChange={(event) => setForm({ ...form, quantity: event.target.value })}
        />
        <input
          className="input"
          placeholder="Reference"
          value={form.reference}
          onChange={(event) => setForm({ ...form, reference: event.target.value })}
        />
        <input
          className="input"
          placeholder="Note"
          value={form.note}
          onChange={(event) => setForm({ ...form, note: event.target.value })}
        />
        <button className="btn md:col-span-2 xl:col-span-5" type="submit">Apply movement</button>
      </form>

      <section className="card">
        <div className="mb-4 grid gap-3 sm:grid-cols-2">
          <select
            className="input"
            aria-label="Filter by product"
            value={filter.productId}
            onChange={(event) => setFilter({ ...filter, productId: event.target.value })}
          >
            <option value="">All products</option>
            {products.map((product) => (
              <option key={product.id} value={product.id}>{product.name}</option>
            ))}
          </select>
          <select
            className="input"
            aria-label="Filter by movement type"
            value={filter.transactionType}
            onChange={(event) => setFilter({ ...filter, transactionType: event.target.value })}
          >
            <option value="">All movement types</option>
            {['RECEIPT', 'ISSUE', 'ADJUSTMENT'].map((type) => (
              <option key={type} value={type}>{type}</option>
            ))}
          </select>
        </div>
        {rows.length === 0 && <p className="text-sm text-slate-500">No stock movements found.</p>}
        {rows.map((transaction) => (
          <div key={transaction.id} className="flex justify-between border-b py-3 text-sm">
            <span>{transaction.productName}</span>
            <b>{transaction.type} {transaction.quantity}</b>
            <span>Stock after: {transaction.stockAfter}</span>
          </div>
        ))}
      </section>
    </div>
  );
}
