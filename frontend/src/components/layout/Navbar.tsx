import { useEffect, useState } from "react";

export function Navbar({ title }: { title: string }) {
  const [dark, setDark] = useState(true);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  return (
    <header className="mb-6 flex items-center justify-between">
      <h2 className="text-2xl font-semibold text-white">{title}</h2>
      <button
        onClick={() => setDark(!dark)}
        className="rounded-lg border border-slate-700 px-3 py-1.5 text-sm text-slate-300 hover:bg-slate-800"
      >
        {dark ? "Light mode" : "Dark mode"}
      </button>
    </header>
  );
}
