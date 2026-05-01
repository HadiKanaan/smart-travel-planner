function ToolTracePanel({ traces }) {
  return (
    <div className="space-y-3">
      <h2 className="font-display text-xl font-semibold">Tool Transparency</h2>
      <p className="text-sm text-slate-600">Shows which tools fired and whether they succeeded.</p>
      <ul className="space-y-2">
        {traces.length === 0 ? (
          <li className="rounded-lg border border-dashed border-slate-300 p-3 text-sm text-slate-500">
            No tool calls yet.
          </li>
        ) : (
          traces.map((trace) => (
            <li key={`${trace.tool_name}-${trace.summary}`} className="rounded-lg border border-slate-200 p-3">
              <p className="font-semibold">{trace.tool_name}</p>
              <p className="text-sm text-slate-600">{trace.summary}</p>
              <p className="text-xs uppercase tracking-wide text-slate-500">
                {trace.success ? "success" : "failed"}
              </p>
            </li>
          ))
        )}
      </ul>
    </div>
  );
}

export default ToolTracePanel;
