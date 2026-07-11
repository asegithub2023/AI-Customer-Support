type ToastProps = {
  message: string;
  type: "success" | "error";
  onClose: () => void;
};

function Toast({ message, type, onClose }: ToastProps) {
  return (
    <div className="fixed bottom-6 right-6 z-50 w-full max-w-sm rounded-3xl border border-slate-700/90 bg-slate-950/95 p-4 shadow-soft backdrop-blur">
      <div className="flex items-start gap-3">
        <div
          className={`mt-1 h-3 w-3 rounded-full ${type === "success" ? "bg-emerald-400" : "bg-rose-400"}`}
        />
        <div className="flex-1 text-sm leading-6 text-slate-200">{message}</div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-full p-2 text-slate-400 transition hover:bg-slate-800 hover:text-slate-100"
          aria-label="Close notification"
        >
          ×
        </button>
      </div>
    </div>
  );
}

export default Toast;
