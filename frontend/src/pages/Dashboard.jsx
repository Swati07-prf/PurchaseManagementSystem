import { useEffect, useState } from 'react';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import toast from 'react-hot-toast';
import api from '../api/client';

export default function Dashboard() {
  const [summary, setSummary] = useState({});
  const [lowStock, setLowStock] = useState([]);
  const [recent, setRecent] = useState([]);
  const [stockByCategory, setStockByCategory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/api/dashboard/summary'),
      api.get('/api/dashboard/low-stock'),
      api.get('/api/dashboard/recent-transactions'),
      api.get('/api/dashboard/stock-by-category'),
    ])
      .then(([summaryResponse, lowResponse, recentResponse, categoryResponse]) => {
        setSummary(summaryResponse.data);
        setLowStock(lowResponse.data);
        setRecent(recentResponse.data);
        setStockByCategory(categoryResponse.data);
      })
      .catch((error) => toast.error(error.userMessage))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div role="status" aria-label="Loading dashboard" className="card animate-pulse">Loading dashboard…</div>;
  }

  const cards = [
    ['Products', summary.totalProducts ?? 0],
    ['Suppliers', summary.totalSuppliers ?? 0],
    ['Low stock', summary.lowStockCount ?? 0],
    ['Open purchase orders', summary.openPurchaseOrders ?? 0],
  ];

  return (
    <div>
      <h2 className="mb-6 text-2xl font-bold">Inventory Dashboard</h2>
      {lowStock.length > 0 && (
        <div className="mb-6 rounded-lg border border-red-300 bg-red-50 p-4 text-red-900" role="alert">
          <strong>Low stock alert:</strong> {lowStock.map((product) => product.name).join(', ')}
        </div>
      )}
      <div className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map(([label, value]) => (
          <div className="card" key={label}>
            <p className="text-sm text-slate-500">{label}</p>
            <p className="text-2xl font-bold">{value}</p>
          </div>
        ))}
        <div className="card sm:col-span-2 xl:col-span-4">
          <p className="text-sm text-slate-500">Stock value</p>
          <p className="text-2xl font-bold">
            ₹{Number(summary.stockValue || 0).toLocaleString()}
          </p>
        </div>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h3 className="mb-4 font-semibold">Stock by category</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stockByCategory}>
                <XAxis dataKey="category" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="totalStock" fill="#2563eb" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="card">
          <h3 className="mb-4 font-semibold">Recent transactions</h3>
          {recent.length === 0 ? (
            <p className="text-sm text-slate-500">No stock movements yet.</p>
          ) : (
            <div className="space-y-3">
              {recent.map((transaction) => (
                <div key={transaction.id} className="flex justify-between border-b pb-2 text-sm">
                  <span>{transaction.productName}</span>
                  <b>{transaction.type} {transaction.quantity}</b>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
