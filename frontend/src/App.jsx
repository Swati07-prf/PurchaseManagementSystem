import { NavLink, Route, Routes } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Products from './pages/Products';
import PurchaseOrders from './pages/PurchaseOrders';
import StockMovements from './pages/StockMovements';
import Suppliers from './pages/Suppliers';

const links = [
  ['/', 'Dashboard'],
  ['/products', 'Products'],
  ['/suppliers', 'Suppliers'],
  ['/purchase-orders', 'Purchase Orders'],
  ['/stock', 'Stock Movements'],
];

export default function App() {
  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="w-full bg-slate-900 p-5 text-white md:w-60 md:shrink-0">
        <h1 className="mb-5 text-xl font-bold md:mb-8">Inventory System</h1>
        <nav className="flex flex-wrap gap-2 md:flex-col">
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `rounded-lg px-3 py-2 ${isActive ? 'bg-blue-600' : 'hover:bg-slate-800'}`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="flex-1 overflow-auto p-4 sm:p-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/products" element={<Products />} />
          <Route path="/suppliers" element={<Suppliers />} />
          <Route path="/purchase-orders" element={<PurchaseOrders />} />
          <Route path="/stock" element={<StockMovements />} />
        </Routes>
      </main>
    </div>
  );
}
