import { useState } from "react";

import ChatPanel from "./components/ChatPanel";
import ToolTracePanel from "./components/ToolTracePanel";

function App() {
  const [token, setToken] = useState("");
  const [toolTraces, setToolTraces] = useState([]);

  return (
    <div className="min-h-screen bg-canvas text-ink">
      <header className="mx-auto flex w-full max-w-6xl items-center justify-between px-4 py-6">
        <div>
          <h1 className="font-display text-3xl font-bold tracking-tight">Smart Travel Planner</h1>
          <p className="font-body text-sm text-slate-600">AI travel agent with RAG + ML + live data</p>
        </div>
      </header>

      <main className="mx-auto grid w-full max-w-6xl grid-cols-1 gap-4 px-4 pb-10 lg:grid-cols-3">
        <section className="rounded-2xl border border-slate-200 bg-white/80 p-4 shadow-sm lg:col-span-2">
          {!token ? (
            <div className="space-y-3">
              <h2 className="font-display text-xl font-semibold">Sign In Token (Scaffold)</h2>
              <input
                value={token}
                onChange={(event) => setToken(event.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
                placeholder="Paste JWT after login"
              />
            </div>
          ) : (
            <ChatPanel token={token} onTraces={setToolTraces} />
          )}
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white/80 p-4 shadow-sm">
          <ToolTracePanel traces={toolTraces} />
        </section>
      </main>
    </div>
  );
}

export default App;
