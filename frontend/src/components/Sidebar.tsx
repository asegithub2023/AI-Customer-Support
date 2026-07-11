import type { ChangeEvent } from "react";

type SidebarProps = {
  onUpload: (file: File) => void;
  onLogout: () => void;
};

function Sidebar({ onUpload, onLogout }: SidebarProps) {
  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      onUpload(file);
      event.target.value = "";
    }
  };

  return (
    <aside className="flex w-full max-w-sm flex-col gap-6 rounded-[32px] border border-slate-800/90 bg-slate-900/80 p-6 shadow-soft backdrop-blur sm:w-80">
      <div className="space-y-2">
        <p className="text-sm uppercase tracking-[0.3em] text-sky-300/80">
          AI Support
        </p>
        <h1 className="text-3xl font-semibold text-slate-100">AI Support</h1>
        <p className="text-sm leading-6 text-slate-400">
          Upload knowledge base documents and start conversations with your AI
          customer support assistant.
        </p>
      </div>

      <div className="space-y-4">
        <label className="block">
          <span className="sr-only">Upload documents</span>
          <input
            type="file"
            accept=".pdf,.txt"
            onChange={handleFileChange}
            className="hidden"
            id="document-upload"
          />
          <button
            type="button"
            onClick={() => document.getElementById("document-upload")?.click()}
            className="inline-flex w-full items-center justify-center rounded-3xl bg-slate-800 px-4 py-3 text-sm font-semibold text-sky-200 transition hover:bg-slate-700"
          >
            Upload document
          </button>
        </label>

        <button
          type="button"
          onClick={onLogout}
          className="inline-flex w-full items-center justify-center rounded-3xl border border-slate-700 bg-transparent px-4 py-3 text-sm font-semibold text-slate-300 transition hover:border-slate-500 hover:text-slate-100"
        >
          Logout
        </button>
      </div>

      <div className="rounded-3xl border border-slate-800/90 bg-slate-950/80 p-4 text-sm text-slate-400">
        <p className="text-slate-200">Tips</p>
        <ul className="mt-3 list-disc space-y-2 pl-5 leading-6 text-slate-400">
          <li>Upload PDF or TXT documents</li>
          <li>Ask support questions in the chat</li>
          <li>Get fast answers from your uploaded documents</li>
        </ul>
      </div>
    </aside>
  );
}

export default Sidebar;
