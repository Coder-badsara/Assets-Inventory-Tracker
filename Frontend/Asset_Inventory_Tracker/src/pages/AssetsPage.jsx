import { createColumnHelper } from '@tanstack/react-table'
import { useEffect, useMemo, useState } from 'react'
import { fetchData } from '../api/client'
import { DataTable } from '../components/DataTable'
import { StatusBadge } from '../components/StatusBadge'

const columnHelper = createColumnHelper()

export function AssetsPage() {
  const [assets, setAssets] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadAssets = async () => {
      try {
        setLoading(true)
        setError('')
        const response = await fetchData('/assets')
        setAssets(response.data)
      } catch {
        setError('Failed to load assets.')
      } finally {
        setLoading(false)
      }
    }

    loadAssets()
  }, [])

  const columns = useMemo(
    () => [
      columnHelper.accessor('asset_tag', { header: 'Asset Tag' }),
      columnHelper.accessor('name', { header: 'Name' }),
      columnHelper.accessor('serial_number', { header: 'Serial Number' }),
      columnHelper.accessor('category_name', { header: 'Category', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('status', {
        header: 'Status',
        cell: (info) => <StatusBadge value={info.getValue()} />,
      }),
      columnHelper.accessor('assigned_to', { header: 'Assigned To', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('location_name', { header: 'Location', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('warranty_expiry', {
        header: 'Warranty Expiry',
        cell: (info) => info.getValue() || '-',
      }),
    ],
    [],
  )

  if (loading) return <p>Loading assets...</p>
  if (error) return <p className="error-text">{error}</p>

  return <DataTable columns={columns} data={assets} searchPlaceholder="Search assets by tag, serial, name" />
}
