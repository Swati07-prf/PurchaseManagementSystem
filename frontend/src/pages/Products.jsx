import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import api from '../api/client';

const emptyForm = {
  sku: '',
  name: '',
  description: '',
  categoryId: '',
  unit: 'pcs',
  unitPrice: '',
  reorderLevel: '10',
  currentStock: '0',
  supplierIds: [],
};
const pageSize = 10;

export default function Products() {
  const [data, setData] = useState({ items: [], total: 0 });
  const [categories, setCategories] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [query, setQuery] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [lowStock, setLowStock] = useState(false);
  const [page, setPage] = useState(1);
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState(null);

  const load = async () => {
    const [productsResponse, categoriesResponse, suppliersResponse] = await Promise.all([
      api.get('/api/products', {
        params: {
          q: query || undefined,
          categoryId: categoryId || undefined,
          lowStock,
          page,
          size: pageSize,
        },
      }),
      api.get('/api/categories'),
      api.get('/api/suppliers'),
    ]);
    setData(productsResponse.data);
    setCategories(categoriesResponse.data);
    setSuppliers(suppliersResponse.data);
  };

  useEffect(() => {
    load().catch((error) => toast.error(error.userMessage));
  }, [categoryId, lowStock, page]);

  const submit = async (event) => {
    event.preventDefault();
    const body = {
      ...form,
      categoryId: Number(form.categoryId),
      unitPrice: Number(form.unitPrice),
      reorderLevel: Number(form.reorderLevel),
      supplierIds: form.supplierIds.map(Number),
    };
    if (editing) delete body.currentStock;
    else body.currentStock = Number(form.currentStock);

    try {
      if (editing) await api.put(`/api/products/${editing}`, body);
      else await api.post('/api/products', body);
      toast.success('Product saved');
      setForm(emptyForm);
      setEditing(null);
      await load();
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  const edit = (product) => {
    setEditing(product.id);
    setForm({
      sku: product.sku,
      name: product.name,
      description: product.description || '',
      categoryId: String(product.categoryId),
      unit: product.unit,
      unitPrice: String(product.unitPrice),
      reorderLevel: String(product.reorderLevel),
      currentStock: String(product.currentStock),
      supplierIds: product.suppliers.map((supplier) => String(supplier.id)),
    });
  };

  const remove = async (id) => {
    if (!window.confirm('Delete this product? It will be archived if it has stock history.')) return;
    try {
      await api.delete(`/api/products/${id}`);
      await load();
      toast.success('Product deleted');
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  const changePage = (nextPage) => setPage(Math.max(1, nextPage));

  return (
    <div>
      <h2 className="mb-6 text-2xl font-bold">Products</h2>
      <div className="grid gap-6 lg:grid-cols-3">
        <form onSubmit={submit} className="card space-y-3">
          <h3 className="font-semibold">{editing ? 'Edit' : 'Add'} product</h3>
          <input
            className="input"
            placeholder="SKU"
            required
            value={form.sku}
            onChange={(event) => setForm({ ...form, sku: event.target.value })}
          />
          <input
            className="input"
            placeholder="Name"
            required
            value={form.name}
            onChange={(event) => setForm({ ...form, name: event.target.value })}
          />
          <textarea
            className="input"
            placeholder="Description"
            value={form.description}
            onChange={(event) => setForm({ ...form, description: event.target.value })}
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              className="input"
              type="number"
              min="0"
              step="0.01"
              placeholder="Unit price"
              required
              value={form.unitPrice}
              onChange={(event) => setForm({ ...form, unitPrice: event.target.value })}
            />
            <input
              className="input"
              type="number"
              min="0"
              placeholder="Reorder level"
              required
              value={form.reorderLevel}
              onChange={(event) => setForm({ ...form, reorderLevel: event.target.value })}
            />
          </div>
          <input
            className="input"
            type="number"
            min="0"
            placeholder="Opening stock"
            disabled={Boolean(editing)}
            required={!editing}
            value={form.currentStock}
            onChange={(event) => setForm({ ...form, currentStock: event.target.value })}
          />
          <select
            className="input"
            required
            value={form.categoryId}
            onChange={(event) => setForm({ ...form, categoryId: event.target.value })}
          >
            <option value="">Category</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>{category.name}</option>
            ))}
          </select>
          <select
            className="input"
            multiple
            aria-label="Suppliers"
            value={form.supplierIds}
            onChange={(event) =>
              setForm({
                ...form,
                supplierIds: [...event.target.selectedOptions].map((option) => option.value),
              })
            }
          >
            {suppliers.map((supplier) => (
              <option key={supplier.id} value={supplier.id}>{supplier.name}</option>
            ))}
          </select>
          <div className="flex gap-2">
            <button className="btn" type="submit">Save product</button>
            {editing && (
              <button
                className="rounded-lg border px-4 py-2 text-sm"
                type="button"
                onClick={() => {
                  setEditing(null);
                  setForm(emptyForm);
                }}
              >
                Cancel
              </button>
            )}
          </div>
        </form>

        <section className="card lg:col-span-2">
          <form
            className="mb-4 grid gap-3 sm:grid-cols-3"
            onSubmit={(event) => {
              event.preventDefault();
              setPage(1);
              load().catch((error) => toast.error(error.userMessage));
            }}
          >
            <input
              className="input"
              placeholder="Search name or SKU"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
            <select
              className="input"
              aria-label="Filter by category"
              value={categoryId}
              onChange={(event) => {
                setPage(1);
                setCategoryId(event.target.value);
              }}
            >
              <option value="">All categories</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>{category.name}</option>
              ))}
            </select>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={lowStock}
                onChange={(event) => {
                  setPage(1);
                  setLowStock(event.target.checked);
                }}
              />
              Low stock only
            </label>
            <button className="btn sm:col-span-3" type="submit">Search</button>
          </form>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b text-left">
                <tr><th>SKU</th><th>Name</th><th>Stock</th><th>Reorder</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {data.items.map((product) => (
                  <tr key={product.id} className="border-b">
                    <td>{product.sku}</td>
                    <td>{product.name}</td>
                    <td>{product.currentStock}</td>
                    <td>{product.reorderLevel}</td>
                    <td className="space-x-2 py-2">
                      <button className="text-blue-600" onClick={() => edit(product)}>Edit</button>
                      <button className="text-red-600" onClick={() => remove(product.id)}>Delete</button>
                    </td>
                  </tr>
                ))}
                {data.items.length === 0 && (
                  <tr><td className="py-6 text-center text-slate-500" colSpan="5">No products found.</td></tr>
                )}
              </tbody>
            </table>
          </div>
          <div className="mt-4 flex items-center justify-between text-sm">
            <span>{data.total} products</span>
            <div className="flex gap-2">
              <button className="btn" disabled={page <= 1} onClick={() => changePage(page - 1)}>Previous</button>
              <span className="py-2">Page {page}</span>
              <button
                className="btn"
                disabled={page * pageSize >= data.total}
                onClick={() => changePage(page + 1)}
              >
                Next
              </button>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
