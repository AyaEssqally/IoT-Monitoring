import { NavLink } from "react-router-dom";
import { clsx } from "clsx";
import { useAuth } from "../../hooks/useAuth";

const links = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/devices", label: "Devices" },
  { to: "/monitoring", label: "Monitoring" },
];

export function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="fixed left-0 top-0 flex h-screen w-64 flex-col border-r border-slate-800 bg-primary">
      <div className="p-6">
        <h1 className="text-xl font-bold text-accent">IoT Monitor</h1>
        <p className="mt-1 text-xs text-slate-400">Cloud-Native Platform</p>
      </div>
      <nav className="flex-1 space-y-1 px-3">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.end}
            className={({ isActive }) =>
              clsx(
                "block rounded-lg px-3 py-2 text-sm font-medium transition",
                isActive ? "bg-accent/20 text-accent" : "text-slate-300 hover:bg-slate-800",
              )
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
      <div className="border-t border-slate-700 p-4">
        <p className="text-xs text-slate-400">{user?.email}</p>
        <button
          onClick={logout}
          className="mt-2 text-sm text-red-400 hover:text-red-300"
        >
          Logout
        </button>
      </div>
    </aside>
  );
}
