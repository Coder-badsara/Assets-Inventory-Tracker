const classMap = {
  available: 'badge badge-green',
  assigned: 'badge badge-blue',
  maintenance: 'badge badge-orange',
  retired: 'badge badge-gray',
  active: 'badge badge-green',
  inactive: 'badge badge-gray',
  returned: 'badge badge-gray',
  expiring_soon: 'badge badge-yellow',
  expired: 'badge badge-red',
  cancelled: 'badge badge-gray',
}

export function StatusBadge({ value }) {
  const normalized = String(value ?? '').toLowerCase()
  const className = classMap[normalized] ?? 'badge badge-gray'
  const label = normalized.replaceAll('_', ' ')

  return <span className={className}>{label || 'unknown'}</span>
}
