import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import api from '../api/client';

const emptyForm = { name: '', email: '', phone: '', address: '' };

export default function Suppliers() {
  const [suppliers, setSuppliers] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState(null);

  const load = () =>
    api.get('/api/suppliers').then((response) => setSuppliers(response.data));

  useEffect(() => {
    load().catch((error) => toast.error(error.userMessage));
  }, []);

  const submit = async (event) => {
    event.preventDefault();
    const body = Object.fromEntries(
      Object.entries(form).map(([field, value]) => [field, value || null]),
    );
    try {
      if (editing) await api.put(`/api/suppliers/${editing}`, body);
      else await api.post('/api/suppliers', body);
      toast.success(editing ? 'Supplier updated' : 'Supplier added');
      setForm(emptyForm);
      setEditing(null);
      await load();
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  const edit = (supplier) => {
    setEditing(supplier.id);
    setForm({
      name: supplier.name,
      email: supplier.email || '',
      phone: supplier.phone || '',
      address: supplier.address || '',
    });
  };

  const remove = async (id) => {
    if (!window.confirm('Delete this supplier?')) return;
    try {
      await api.delete(`/api/suppliers/${id}`);
      await load();
      toast.success('Supplier deleted');
    } catch (error) {
      toast.error(error.userMessage);
    }
  };

  return (
    <div>
      <h2 className="mb-6 text-2xl font-bold">Suppliers</h2>
      <div className="grid gap-6 md:grid-cols-3">
        <form onSubmit={submit} className="card space-y-3">
          <h3 className="font-semibold">{editing ? 'Edit' : 'Add'} supplier</h3>
          {Object.keys(emptyForm).map((field) => (
            <input
              key={field}
              className="input"
              type={field === 'email' ? 'email' : 'text'}
              placeholder={field[0].toUpperCase() + field.slice(1)}
              required={field === 'name'}
              value={form[field]}
              onChange={(event) => setForm({ ...form, [field]: event.target.value })}
            />
          ))}
          <div className="flex gap-2">
            <button className="btn" type="submit">{editing ? 'Save changes' : 'Add supplier'}</button>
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
        <section className="card md:col-span-2">
          {suppliers.length === 0 && <p className="text-sm text-slate-500">No suppliers found.</p>}
          {suppliers.map((supplier) => (
            <div key={supplier.id} className="flex justify-between border-b py-3">
              <div>
                <b>{supplier.name}</b>
                <p className="text-sm text-slate-500">
                  {supplier.email || 'No email'} · {supplier.phone || 'No phone'}
                </p>
              </div>
              <div className="flex gap-3">
                <button className="text-blue-600" onClick={() => edit(supplier)}>Edit</button>
                <button className="text-red-600" onClick={() => remove(supplier.id)}>Delete</button>
              </div>
            </div>
          ))}
        </section>
      </div>
    </div>
  );
}
