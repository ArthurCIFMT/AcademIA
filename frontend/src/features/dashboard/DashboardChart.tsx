type ChartPoint = {
  label: string;
  value: number;
  formatted: string;
  tone?: "neutral" | "positive" | "warning" | "critical";
};

export function DashboardChart({ points, label, columns = false }: {
  points: ChartPoint[];
  label: string;
  columns?: boolean;
}) {
  const max = Math.max(1, ...points.map(point => point.value));
  return <ul aria-label={label} className={columns ? "dashboard-columns" : "dashboard-bars"}
    style={columns && points.length ? { gridTemplateColumns: `repeat(${points.length}, minmax(0, 1fr))` } : undefined}>
    {points.map(point => <li key={point.label}>
      <span className="dashboard-chart-label">{point.label}</span>
      <div className="dashboard-chart-track" aria-hidden="true">
        <span className="dashboard-chart-fill" data-tone={point.tone}
          style={{ [columns ? "blockSize" : "inlineSize"]: `${100 * point.value / max}%` }} />
      </div>
      <strong>{point.formatted}</strong>
    </li>)}
  </ul>;
}
