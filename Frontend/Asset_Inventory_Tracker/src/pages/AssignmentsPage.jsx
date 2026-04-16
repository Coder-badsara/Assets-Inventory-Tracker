import { createColumnHelper } from '@tanstack/react-table'
import { useCallback, useEffect, useMemo, useState } from 'react'
import { fetchData, patchData } from '../api/client'
import { DataTable } from '../components/DataTable'
import { StatusBadge } from '../components/StatusBadge'

const columnHelper = createColumnHelper()

export function AssignmentsPage() {
  const [assignments, setAssignments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionError, setActionError] = useState('')

  const loadAssignments = async () => {
    try {
      setLoading(true)
      setError('')
      const response = await fetchData('/assignments')
      setAssignments(response.data)
    } catch {
      setError('Failed to load assignments.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAssignments()
  }, [])

  const handleReturn = useCallback(async (assignmentId) => {
    try {
      setActionError('')
      await patchData(`/assignments/${assignmentId}/return`, {})
      await loadAssignments()
    } catch {
      setActionError('Failed to return selected asset.')
    }
  }, [])

  const columns = useMemo(
    () => [
      columnHelper.accessor('asset_tag', { header: 'Asset Tag' }),
      columnHelper.accessor('asset_name', { header: 'Asset Name' }),
      columnHelper.accessor('user_name', { header: 'Assigned To' }),
      columnHelper.accessor('checkout_date', { header: 'Checkout Date' }),
      columnHelper.accessor('expected_return_date', { header: 'Expected Return', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('return_date', { header: 'Returned On', cell: (info) => info.getValue() || '-' }),
      columnHelper.accessor('status', {
        header: 'Status',
        cell: (info) => <StatusBadge value={info.getValue()} />,
      }),
      columnHelper.display({
        id: 'actions',
        header: 'Actions',
        cell: (info) => {
          const row = info.row.original
          if (row.return_date) return <span>-</span>
          return (
            <button className="small-btn" onClick={() => handleReturn(row.id)}>
              Return
            </button>
          )
        },
      }),
    ],
    [handleReturn],
  )

  if (loading) return <p>Loading assignments...</p>
  if (error) return <p className="error-text">{error}</p>

  return (
    <>
      {actionError && <p className="error-text">{actionError}</p>}
      <DataTable columns={columns} data={assignments} searchPlaceholder="Search assignments by asset or user" />
    </>
  )
}
