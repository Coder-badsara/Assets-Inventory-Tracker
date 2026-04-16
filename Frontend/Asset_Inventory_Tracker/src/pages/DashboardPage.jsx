import { useEffect, useState } from 'react'
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'
import { fetchData, postData } from '../api/client'
import { StatusBadge } from '../components/StatusBadge'

const pieColors = ['#1d4ed8', '#16a34a']

export function DashboardPage() {
  const [summary, setSummary] = useState(null)
  const [users, setUsers] = useState([])
  const [assets, setAssets] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [forms, setForms] = useState({
    employee_code: '',
    first_name: '',
    last_name: '',
    email: '',
    department: '',
    job_title: '',
    asset_tag: '',
    asset_name: '',
    serial_number: '',
    brand: '',
    model: '',
    user_id: '',
    asset_id: '',
    checkout_date: '',
    expected_return_date: '',
    software_name: '',
    vendor: '',
    seats_total: '1',
    expiry_date: '',
  })

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')
      const [summaryResponse, usersResponse, assetsResponse] = await Promise.all([
        fetchData('/dashboard/summary'),
        fetchData('/users'),
        fetchData('/assets'),
      ])
      setSummary(summaryResponse.data)
      setUsers(usersResponse.data)
      setAssets(assetsResponse.data)
    } catch {
      setError('Failed to load dashboard data.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const updateField = (event) => {
    const { name, value } = event.target
    setForms((current) => ({ ...current, [name]: value }))
  }

  const handleCreateEmployee = async (event) => {
    event.preventDefault()
    await postData('/users', {
      employee_code: forms.employee_code,
      first_name: forms.first_name,
      last_name: forms.last_name,
      email: forms.email,
      department: forms.department,
      job_title: forms.job_title,
    })
    setMessage('Employee created successfully.')
    setForms((current) => ({
      ...current,
      employee_code: '',
      first_name: '',
      last_name: '',
      email: '',
      department: '',
      job_title: '',
    }))
    await loadData()
  }

  const handleCreateAsset = async (event) => {
    event.preventDefault()
    await postData('/assets', {
      asset_tag: forms.asset_tag,
      name: forms.asset_name,
      serial_number: forms.serial_number,
      brand: forms.brand,
      model: forms.model,
    })
    setMessage('Asset created successfully.')
    setForms((current) => ({
      ...current,
      asset_tag: '',
      asset_name: '',
      serial_number: '',
      brand: '',
      model: '',
    }))
    await loadData()
  }

  const handleCreateAssignment = async (event) => {
    event.preventDefault()
    await postData('/assignments', {
      user_id: Number(forms.user_id),
      asset_id: Number(forms.asset_id),
      checkout_date: forms.checkout_date,
      expected_return_date: forms.expected_return_date || null,
    })
    setMessage('Assignment created successfully.')
    setForms((current) => ({
      ...current,
      user_id: '',
      asset_id: '',
      checkout_date: '',
      expected_return_date: '',
    }))
    await loadData()
  }

  const handleCreateLicense = async (event) => {
    event.preventDefault()
    await postData('/licenses', {
      software_name: forms.software_name,
      vendor: forms.vendor,
      seats_total: Number(forms.seats_total),
      expiry_date: forms.expiry_date || null,
    })
    setMessage('License created successfully.')
    setForms((current) => ({
      ...current,
      software_name: '',
      vendor: '',
      seats_total: '1',
      expiry_date: '',
    }))
    await loadData()
  }

  if (loading) return <p>Loading dashboard...</p>
  if (error) return <p className="error-text">{error}</p>

  const pieData = [
    { name: 'Assigned', value: summary.assigned_assets },
    { name: 'Available', value: summary.available_assets },
  ]

  return (
    <div className="dashboard-grid">
      {message && <p className="success-text">{message}</p>}

      <div className="kpi-grid">
        <KpiCard label="Total Assets" value={summary.total_assets} />
        <KpiCard label="Assigned" value={summary.assigned_assets} />
        <KpiCard label="Available" value={summary.available_assets} />
        <KpiCard label="Maintenance" value={summary.maintenance_assets} />
        <KpiCard label="Retired" value={summary.retired_assets} />
        <KpiCard label="Expiring Licenses (30d)" value={summary.expiring_licenses_30_days} />
      </div>

      <div className="chart-card">
        <h3>Assigned vs Available</h3>
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie data={pieData} dataKey="value" nameKey="name" outerRadius={96}>
              {pieData.map((entry, index) => (
                <Cell key={entry.name} fill={pieColors[index % pieColors.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="panel-card">
        <h3>Recent Assignments</h3>
        <ul className="list-card">
          {summary.recent_assignments.map((item) => (
            <li key={item.id}>
              <span>{item.asset_tag} - {item.user_name}</span>
              <StatusBadge value={item.status} />
            </li>
          ))}
          {summary.recent_assignments.length === 0 && <li>No recent assignments</li>}
        </ul>
      </div>

      <div className="forms-grid">
        <form className="panel-card form-card" onSubmit={handleCreateEmployee}>
          <h3>Add Employee</h3>
          <input name="employee_code" placeholder="Employee Code" value={forms.employee_code} onChange={updateField} required />
          <input name="first_name" placeholder="First Name" value={forms.first_name} onChange={updateField} required />
          <input name="last_name" placeholder="Last Name" value={forms.last_name} onChange={updateField} required />
          <input name="email" type="email" placeholder="Email" value={forms.email} onChange={updateField} required />
          <input name="department" placeholder="Department" value={forms.department} onChange={updateField} required />
          <input name="job_title" placeholder="Job Title" value={forms.job_title} onChange={updateField} />
          <button type="submit" className="primary-btn">Create Employee</button>
        </form>

        <form className="panel-card form-card" onSubmit={handleCreateAsset}>
          <h3>Add Asset</h3>
          <input name="asset_tag" placeholder="Asset Tag" value={forms.asset_tag} onChange={updateField} required />
          <input name="asset_name" placeholder="Asset Name" value={forms.asset_name} onChange={updateField} required />
          <input name="serial_number" placeholder="Serial Number" value={forms.serial_number} onChange={updateField} required />
          <input name="brand" placeholder="Brand" value={forms.brand} onChange={updateField} />
          <input name="model" placeholder="Model" value={forms.model} onChange={updateField} />
          <button type="submit" className="primary-btn">Create Asset</button>
        </form>

        <form className="panel-card form-card" onSubmit={handleCreateAssignment}>
          <h3>Add Assignment</h3>
          <select name="user_id" value={forms.user_id} onChange={updateField} required>
            <option value="">Select Employee</option>
            {users.map((user) => (
              <option key={user.id} value={user.id}>
                {user.full_name} ({user.employee_code})
              </option>
            ))}
          </select>
          <select name="asset_id" value={forms.asset_id} onChange={updateField} required>
            <option value="">Select Asset</option>
            {assets.map((asset) => (
              <option key={asset.id} value={asset.id}>
                {asset.asset_tag} - {asset.name}
              </option>
            ))}
          </select>
          <input name="checkout_date" type="date" value={forms.checkout_date} onChange={updateField} required />
          <input name="expected_return_date" type="date" value={forms.expected_return_date} onChange={updateField} />
          <button type="submit" className="primary-btn">Create Assignment</button>
        </form>

        <form className="panel-card form-card" onSubmit={handleCreateLicense}>
          <h3>Add License</h3>
          <input name="software_name" placeholder="Software Name" value={forms.software_name} onChange={updateField} required />
          <input name="vendor" placeholder="Vendor" value={forms.vendor} onChange={updateField} required />
          <input name="seats_total" type="number" min="1" placeholder="Seats Total" value={forms.seats_total} onChange={updateField} required />
          <input name="expiry_date" type="date" value={forms.expiry_date} onChange={updateField} />
          <button type="submit" className="primary-btn">Create License</button>
        </form>
      </div>
    </div>
  )
}

function KpiCard({ label, value }) {
  return (
    <article className="kpi-card">
      <p>{label}</p>
      <strong>{value}</strong>
    </article>
  )
}
