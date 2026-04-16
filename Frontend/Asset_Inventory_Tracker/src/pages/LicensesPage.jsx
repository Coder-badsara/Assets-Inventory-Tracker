import { createColumnHelper } from '@tanstack/react-table'
import { useEffect, useMemo, useState } from 'react'
import { fetchData } from '../api/client'
import { DataTable } from '../components/DataTable'
import { StatusBadge } from '../components/StatusBadge'

const columnHelper = createColumnHelper()

export function LicensesPage() {
  const [licenses, setLicenses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadLicenses = async () => {
      try {
        setLoading(true)
        setError('')
        const response = await fetchData('/licenses')
        setLicenses(response.data)
      } catch {
        setError('Failed to load software licenses.')
      } finally {
        setLoading(false)
      }
    }

    loadLicenses()
  }, [])

  const columns = useMemo(
    () => [
      columnHelper.accessor('software_name', { header: 'Software' }),
      columnHelper.accessor('vendor', { header: 'Vendor' }),
      columnHelper.accessor('license_type', { header: 'Type', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('seats_total', { header: 'Seats Total' }),
      columnHelper.accessor('seats_used', { header: 'Seats Used' }),
      columnHelper.accessor('expiry_date', { header: 'Expiry Date', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('status', {
        header: 'Status',
        cell: (info) => <StatusBadge value={info.getValue()} />,
      }),
    ],
    [],
  )

  if (loading) return <p>Loading licenses...</p>
  if (error) return <p className="error-text">{error}</p>

  return <DataTable columns={columns} data={licenses} searchPlaceholder="Search licenses by software or vendor" />
}
