export default function FiltersBar({ filters, setFilters, products, regions }) {
  function update(field, value) {
    setFilters((prev) => ({ ...prev, [field]: value || undefined }))
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm flex flex-wrap gap-4 items-end">
      <div>
        <label className="block text-xs text-slate-500 mb-1">Start date</label>
        <input type="date" className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm"
          value={filters.start_date || ''} onChange={(e) => update('start_date', e.target.value)} />
      </div>
      <div>
        <label className="block text-xs text-slate-500 mb-1">End date</label>
        <input type="date" className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm"
          value={filters.end_date || ''} onChange={(e) => update('end_date', e.target.value)} />
      </div>
      <div>
        <label className="block text-xs text-slate-500 mb-1">Product</label>
        <select className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm min-w-[150px]"
          value={filters.product_id || ''} onChange={(e) => update('product_id', e.target.value)}>
          <option value="">All products</option>
          {products.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-500 mb-1">Region</label>
        <select className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm min-w-[150px]"
          value={filters.region_id || ''} onChange={(e) => update('region_id', e.target.value)}>
          <option value="">All regions</option>
          {regions.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
        </select>
      </div>
      <button
        onClick={() => setFilters({})}
        className="text-sm text-slate-500 hover:text-slate-800 underline"
      >
        Clear filters
      </button>
    </div>
  )
}
