import { render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import api from '../api/client';
import Dashboard from './Dashboard';

vi.mock('recharts', () => ({
  Bar: () => null,
  BarChart: () => null,
  ResponsiveContainer: () => null,
  Tooltip: () => null,
  XAxis: () => null,
  YAxis: () => null,
}));

vi.mock('../api/client', () => ({
  default: { get: vi.fn() },
}));

describe('Dashboard', () => {
  beforeEach(() => {
    api.get.mockImplementation((path) => {
      const responses = {
        '/api/dashboard/summary': {
          totalProducts: 9,
          totalSuppliers: 3,
          lowStockCount: 1,
          openPurchaseOrders: 2,
          stockValue: 100,
        },
        '/api/dashboard/low-stock': [{ id: 1, name: 'USB-C Cable' }],
        '/api/dashboard/recent-transactions': [],
        '/api/dashboard/stock-by-category': [{ category: 'Electronics', totalStock: 40 }],
      };
      return Promise.resolve({ data: responses[path] });
    });
  });

  it('shows the low-stock alert and dashboard metrics', async () => {
    render(<Dashboard />);

    expect(await screen.findByRole('alert')).toHaveTextContent('USB-C Cable');
    expect(screen.getByText('Products')).toBeInTheDocument();
    expect(screen.getByText('9')).toBeInTheDocument();
    expect(screen.getByText('Stock by category')).toBeInTheDocument();
  });
});
