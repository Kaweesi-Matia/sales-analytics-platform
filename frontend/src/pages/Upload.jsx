import { useState } from 'react'
import Navbar from '../components/Navbar'
import apiClient from '../api/client'

export default function Upload() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleUpload(e) {
    e.preventDefault()
    if (!file) return
    setLoading(true)
    setError('')
    setResult(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await apiClient.post('/upload/csv', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResult(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <Navbar />
      <div className="max-w-2xl mx-auto p-6">
        <h1 className="text-xl font-semibold mb-1">Import Sales Data</h1>
        <p className="text-sm text-slate-500 mb-6">
          Upload a CSV with columns: date, product_name, category, region, customer_name,
          customer_email, quantity, unit_price, cost_price
        </p>

        <form onSubmit={handleUpload} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])}
            className="block w-full text-sm mb-4" />
          <button type="submit" disabled={!file || loading}
            className="bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white rounded-lg px-4 py-2 text-sm font-medium">
            {loading ? 'Uploading...' : 'Upload CSV'}
          </button>
        </form>

        {error && <div className="bg-red-50 text-red-700 text-sm rounded-lg px-4 py-3 mt-4">{error}</div>}

        {result && (
          <div className="bg-white border border-slate-200 rounded-xl p-5 mt-4 shadow-sm">
            <h3 className="font-semibold mb-2">Import Result</h3>
            <ul className="text-sm text-slate-600 space-y-1">
              <li>Rows received: <b>{result.rows_received}</b></li>
              <li>Rows inserted: <b className="text-green-600">{result.rows_inserted}</b></li>
              <li>Rows skipped: <b className="text-red-600">{result.rows_skipped}</b></li>
            </ul>
            {result.errors.length > 0 && (
              <div className="mt-3">
                <p className="text-sm font-medium text-slate-700">Issues:</p>
                <ul className="text-xs text-slate-500 list-disc list-inside">
                  {result.errors.map((e, i) => <li key={i}>{e}</li>)}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
