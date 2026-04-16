import { createColumnHelper } from '@tanstack/react-table'
import { useEffect, useMemo, useState } from 'react'
import { fetchData } from '../api/client'
import { DataTable } from '../components/DataTable'
import { StatusBadge } from '../components/StatusBadge'

const columnHelper = createColumnHelper()

export function EmployeesPage() {
  const [employees, setEmployees] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadEmployees = async () => {
      try {
        setLoading(true)
        setError('')
        const response = await fetchData('/users')
        setEmployees(response.data)
      } catch {
        setError('Failed to load employees.')
      } finally {
        setLoading(false)
      }
    }

    loadEmployees()
  }, [])

  const columns = useMemo(
    () => [
      columnHelper.accessor('employee_code', { header: 'Employee Code' }),
      columnHelper.accessor('full_name', { header: 'Name' }),
      columnHelper.accessor('email', { header: 'Email' }),
      columnHelper.accessor('department', { header: 'Department' }),
      columnHelper.accessor('job_title', { header: 'Job Title', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('location_name', { header: 'Location', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('status', {
        header: 'Status',
        cell: (info) => <StatusBadge value={info.getValue()} />,
      }),
    ],
    [],
  )

  if (loading) return <p>Loading employees...</p>
  if (error) return <p className="error-text">{error}</p>

  return <DataTable columns={columns} data={employees} searchPlaceholder="Search by name, email, code" />
}
