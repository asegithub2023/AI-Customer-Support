type ChatInputProps = {
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  loading: boolean;
};

function ChatInput({ value, onChange, onSend, loading }: ChatInputProps) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
      <textarea
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Type your question here..."
        rows={2}
        className="min-h-[72px] flex-1 resize-none rounded-3xl border border-slate-800 bg-slate-950 px-4 py-4 text-slate-100 outline-none transition focus:border-sky-400 focus:ring-2 focus:ring-sky-500/20"
      />
      <button
        type="button"
        onClick={onSend}
        disabled={loading}
        className="inline-flex h-14 items-center justify-center rounded-3xl bg-sky-500 px-5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? "Sending…" : "Send"}
      </button>
    </div>
  );
}

export default ChatInput;
