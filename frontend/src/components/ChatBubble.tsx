type ChatBubbleProps = {
  role: "user" | "assistant";
  content: string;
};

function ChatBubble({ role, content }: ChatBubbleProps) {
  const isUser = role === "user";
  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[85%] rounded-3xl px-5 py-4 text-sm leading-6 shadow-soft transition ${
          isUser
            ? "bg-sky-500 text-slate-950 ring-1 ring-sky-400/40"
            : "bg-slate-800 text-slate-100 ring-1 ring-slate-700/60"
        }`}
      >
        <p>{content}</p>
      </div>
    </div>
  );
}

export default ChatBubble;
