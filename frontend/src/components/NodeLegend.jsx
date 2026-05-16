const TYPES = [
  { type: 'Drug',    color: '#4F6EF7', label: 'Drug' },
  { type: 'Disease', color: '#EF4444', label: 'Disease' },
  { type: 'Gene',    color: '#22C55E', label: 'Gene' },
  { type: 'Symptom', color: '#F59E0B', label: 'Symptom' },
]

export default function NodeLegend({ counts = {} }) {
  return (
    <div className="flex gap-6 flex-wrap items-center">
      {TYPES.map(({ type, color, label }) => (
        <div key={type} className="flex items-center gap-2 text-[11px] font-medium tracking-tight">
          <div 
            className="w-2.5 h-2.5 rounded-full shadow-sm" 
            style={{ 
              background: color,
              boxShadow: `0 0 10px ${color}40`
            }} 
          />
          <span className="text-white/70 uppercase tracking-wider text-[9px]">{label}</span>
          {counts[type] !== undefined && (
            <span className="font-mono text-white/30 text-[10px] ml-1">({counts[type]})</span>
          )}
        </div>
      ))}
    </div>
  )
}
