import { useState } from "react";

import { runAgent } from "../lib/api";

function ChatPanel({ token, onTraces }) {
  const [prompt, setPrompt] = useState("I have $1500 and want culture + good weather in September");
  const [response, setResponse] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    try {
      const result = await runAgent({
        token,
        payload: {
          budget_usd: 1500,
          start_date: "2026-09-10",
          end_date: "2026-09-18",
          preferences: ["culture", "food"],
          origin_city: "Toronto",
        },
      });
      setResponse(result.rationale || "No response");
      onTraces(result.traces || []);
      setPrompt("");
    } catch (error) {
      setResponse(`Request failed: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="font-display text-xl font-semibold">Trip Chat</h2>
      <form onSubmit={handleSubmit} className="space-y-3">
        <textarea
          rows={4}
          value={prompt}
          onChange={(event) => setPrompt(event.target.value)}
          className="w-full rounded-lg border border-slate-300 px-3 py-2"
          placeholder="Describe your trip request"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="rounded-lg bg-brand px-4 py-2 font-semibold text-white disabled:opacity-60"
        >
          {isLoading ? "Planning..." : "Ask Planner"}
        </button>
      </form>

      <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
        <h3 className="font-semibold">Assistant Response</h3>
        <p className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{response || "No response yet."}</p>
      </div>
    </div>
  );
}

export default ChatPanel;
