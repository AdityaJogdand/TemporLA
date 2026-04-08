import { NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  Clock,
  ArrowRightLeft,
  MessageSquare,
  ChevronRight
} from 'lucide-react';

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/ena', label: 'ENA Analysis', icon: Activity },
  { path: '/temporal', label: 'Temporal Analysis', icon: Clock },
  { path: '/transitions', label: 'Transitions', icon: ArrowRightLeft },
  { path: '/chat', label: 'Chat Assistant', icon: MessageSquare },
];

function NavItem({ item }) {
  const location = useLocation();
  const isActive = location.pathname === item.path;
  const Icon = item.icon;

  return (
    <NavLink
      to={item.path}
      className={`group flex items-center justify-between px-4 py-3 rounded-xl text-sm font-medium transition-all duration-300 ${
        isActive
          ? 'bg-gradient-primary text-white shadow-glow'
          : 'text-text-secondary hover:bg-white/5 hover:text-white'
      }`}
    >
      <div className="flex items-center gap-3.5">
        <Icon
          className={`w-5 h-5 transition-colors duration-300 ${
            isActive ? 'text-white' : 'text-secondary group-hover:text-white'
          }`}
        />
        <span className="font-sans">{item.label}</span>
      </div>
      {isActive && <ChevronRight className="w-4 h-4 text-white/70" />}
    </NavLink>
  );
}

export default function Sidebar() {
  return (
    <aside className="w-72 bg-background/50 backdrop-blur-3xl border-r border-white/5 h-full flex flex-col z-50">
      {/* Logo Section */}
      <div className="px-8 py-8">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-primary rounded-xl flex items-center justify-center shadow-glow">
            <Clock className="w-5 h-5 text-white" />
          </div>
          <h1 className="text-xl font-display font-bold text-white tracking-tight">
            Tempor<span className="text-primary-light">LA</span>
          </h1>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-4 space-y-1.5 overflow-y-auto scrollbar-thin">
        <div className="px-4 mb-4">
          <p className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-50">
            Analytics Console
          </p>
        </div>
        {navItems.map((item) => (
          <NavItem key={item.path} item={item} />
        ))}
      </nav>

      {/* Bottom Section */}
      <div className="p-6">
        <div className="p-4 rounded-2xl bg-white/5 border border-white/5 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-accent-teal to-accent-violet flex items-center justify-center text-[10px] font-bold text-white">
              AJ
            </div>
            <div>
              <p className="text-xs font-semibold text-white">Pro Plan</p>
              <p className="text-[10px] text-text-secondary">Unlimited access</p>
            </div>
          </div>
          <button className="w-full py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-lg text-xs font-medium text-white transition-all">
            Upgrade
          </button>
        </div>
      </div>
    </aside>
  );
}
