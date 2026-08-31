import { useEffect, useState, useCallback } from 'react'
import Navbar from '../components/Navbar'
import StatCard from '../components/StatCard'
import FiltersBar from '../components/FiltersBar'
import RevenueTrendChart from '../components/RevenueTrendChart'
import TopProductsChart from '../components/TopProductsChart'
import TopRegionsChart from '../components/TopRegionsChart'
import apiClient, { API_BASE_URL } from '../api/client'

export default function Dashboard() {
  const [filters, setFilters] = useState({})
  const [granularity, setGranularity] = useState('month')
  const [products, setProducts] = useState([])
  const [regions, setRegions] = useState([])
  const [summary, setSummary] = useState(null)
  const [trends, setTrends] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [topRegions, setTopRegions] = useState([])
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.get('/dashboard/products').then((res) => setProducts(res.data))
    apiClient.get('/dashboard/regions').then((res) => setRegions(res.data))
  }, [])

  const loadData = useCallback(async () => {
    setLoading(true)
    const params = { ...filters }
    const [s, t, p, r, c] = await Promise.all([
      apiClient.get('/dashboard/summary', { params }),
      apiClient.get('/dashboard/trends', { params: { ...params, granularity } }),
      apiClient.get('/dashboard/top-products', { params }),
      apiClient.get('/dashboard/top-regions', { params }),
      apiClient.get('/dashboard/customers', { params }),
    ])
    setSummary(s.data)
    setTrends(t.data)
    setTopProducts(p.data)
    setTopRegions(r.data)
    setCustomers(c.data)
    setLoading(false)
  }, [filters, granularity])

  useEffect(() => { loadData() }, [loadData])

  function handleExport() {
    const params = new URLSearchParams(filters).toString()
    const token = localStorage.getItem('access_token')
    fetch(`${API_BASE_URL}/dashboard/export?${params}`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => res.blob())
      .then((blob) => {
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'sales_report.csv'
        a.click()
      })
  }

  return (
    <div>
      <Navbar />
      <div className="max-w-6xl mx-auto p-6 space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-semibold">Sales Overview</h1>
          <div className="flex gap-3 items-center">
            <select value={granularity} onChange={(e) => setGranularity(e.target.value)}
              className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm">
              <option value="week">Weekly</option>
              <option value="month">Monthly</option>
            </select>
            <button onClick={handleExport}
              className="bg-slate-800 hover:bg-slate-900 text-white rounded-lg px-4 py-1.5 text-sm font-medium">
              Export CSV
            </button>
          </div>
        </div>

        <FiltersBar filters={filters} setFilters={setFilters} products={products} regions={regions} />

        {loading ? (
          <p className="text-slate-500 text-sm">Loading dashboard...</p>
        ) : (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <StatCard label="Total Revenue" value={`UGX ${summary.total_revenue.toLocaleString()}`} />
              <StatCard label="Total Profit" value={`UGX ${summary.total_profit.toLocaleString()}`} accent="text-green-600" />
              <StatCard label="Total Orders" value={summary.total_orders.toLocaleString()} />
              <StatCard label="Avg Order Value" value={`UGX ${summary.average_order_value.toLocaleString()}`} />
            </div>

            <RevenueTrendChart data={trends} />

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <TopProductsChart data={topProducts} />
              <TopRegionsChart data={topRegions} />
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-semibold text-slate-800 mb-4">Top Customers</h3>
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-slate-500 border-b border-slate-200">
                    <th className="py-2">Customer</th>
                    <th className="py-2">Orders</th>
                    <th className="py-2">Total Spent</th>
                  </tr>
                </thead>
                <tbody>
                  {customers.map((c, i) => (
                    <tr key={i} className="border-b border-slate-100 last:border-0">
                      <td className="py-2">{c.customer_name}</td>
                      <td className="py-2">{c.total_orders}</td>
                      <td className="py-2">UGX {c.total_spent.toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
