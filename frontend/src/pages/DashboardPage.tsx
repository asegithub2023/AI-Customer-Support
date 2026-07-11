import { useMemo, useState, useEffect } from "react";
import { useAuth } from "../hooks/useAuth";
import { askQuestion } from "../services/chatService";
import { uploadDocument } from "../services/documentService";
import Sidebar from "../components/Sidebar";
import ChatBubble from "../components/ChatBubble";
import ChatInput from "../components/ChatInput";
import Toast from "../components/Toast";

type Message = {
  role: "user" | "assistant";
  content: string;
};

function DashboardPage() {
  const { logout } = useAuth();
  const [messages, setMessages] = useState<Message[]>(() => {
    const saved = localStorage.getItem("chatHistory");
    return saved ? JSON.parse(saved) : [];
  });
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState<{
    type: "success" | "error";
    message: string;
  } | null>(null);

  useEffect(() => {
    localStorage.setItem("chatHistory", JSON.stringify(messages));
  }, [messages]);

  const handleSend = async () => {
    if (!draft.trim()) {
      setToast({
        type: "error",
        message: "Please enter a question before sending.",
      });
      return;
    }

    const userMessage: Message = { role: "user", content: draft.trim() };
    setMessages((current) => [...current, userMessage]);
    setDraft("");
    setLoading(true);

    try {
      const response = await askQuestion(draft.trim());
      setMessages((current) => [
        ...current,
        { role: "assistant", content: response.answer },
      ]);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Unable to reach AI service.";
      setToast({ type: "error", message });
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: "Sorry, I could not get an answer right now.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (file: File) => {
    if (!file) {
      return;
    }

    if (
      !["application/pdf", "text/plain"].includes(file.type) &&
      !file.name.endsWith(".txt")
    ) {
      setToast({ type: "error", message: "Please upload a PDF or TXT file." });
      return;
    }

    setLoading(true);

    try {
      await uploadDocument(file);
      setToast({
        type: "success",
        message: "Document uploaded and indexed successfully.",
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Upload failed.";
      setToast({ type: "error", message });
    } finally {
      setLoading(false);
    }
  };

  const recentMessages = useMemo(() => messages.slice(-30), [messages]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto flex min-h-screen max-w-[1600px] gap-6 px-4 py-6 sm:px-6 lg:px-8">
        <Sidebar onUpload={handleUpload} onLogout={logout} />

        <section className="relative flex min-h-[calc(100vh-48px)] flex-1 flex-col overflow-hidden rounded-[32px] border border-slate-800/90 bg-slate-900/80 p-4 shadow-soft backdrop-blur sm:p-6">
          <div className="mb-6 flex items-center justify-between gap-4 px-2 sm:px-0">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-sky-300/70">
                AI Support
              </p>
              <h2 className="text-2xl font-semibold text-slate-100">
                Customer support assistant
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Ask questions about uploaded documents and get instant answers.
              </p>
            </div>
            <div className="rounded-2xl bg-slate-800 px-4 py-3 text-sm text-slate-300">
              {loading
                ? "Working on your latest request…"
                : "Ready to answer your next question."}
            </div>
          </div>

          <div className="flex-1 overflow-hidden rounded-3xl border border-slate-800/90 bg-slate-950/70 p-4 shadow-inner">
            <div
              className="flex h-full flex-col gap-4 overflow-y-auto pr-2"
              style={{ scrollbarGutter: "stable" }}
            >
              {recentMessages.length === 0 ? (
                <div className="flex flex-1 items-center justify-center rounded-3xl border border-dashed border-slate-700/80 bg-slate-900/80 p-10 text-center text-slate-400">
                  <div>
                    <p className="text-lg font-medium text-slate-100">
                      Start the conversation
                    </p>
                    <p className="mt-2 text-sm text-slate-400">
                      Upload a document and ask a question to retrieve smart
                      answers.
                    </p>
                  </div>
                </div>
              ) : (
                recentMessages.map((message, index) => (
                  <ChatBubble
                    key={`${message.role}-${index}`}
                    role={message.role}
                    content={message.content}
                  />
                ))
              )}
            </div>
          </div>

          <div className="mt-4 rounded-3xl border border-slate-800/90 bg-slate-900/80 p-4 shadow-soft">
            <ChatInput
              value={draft}
              onChange={setDraft}
              onSend={handleSend}
              loading={loading}
            />
          </div>
        </section>
      </div>

      {toast ? (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      ) : null}
    </div>
  );
}

export default DashboardPage;
