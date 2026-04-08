import { Network, TrendingUp, Users, Activity, Share2 } from 'lucide-react';
import PageContainer from '../components/PageContainer';

export default function ENAAnalysis() {
  const stats = [
    { label: 'Network Density', value: '0.73', change: '+12%', color: 'text-primary-light' },
    { label: 'Central Nodes', value: '8', change: '+2', color: 'text-accent-teal' },
    { label: 'Avg Connections', value: '4.2', change: '+0.3', color: 'text-accent-violet' },
  ];

  return (
    <PageContainer
      title="ENA Analysis"
      description="Epistemic Network Analysis (ENA) of cognitive interactions and relationships"
    >
      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {stats.map((stat, index) => (
          <div key={index} className="glass-card p-6 scale-in" style={{ animationDelay: `${index * 0.1}s` }}>
            <div className="flex items-center justify-between mb-4">
              <span className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-60">
                {stat.label}
              </span>
              <span className="text-[10px] font-bold bg-surface-premium text-accent-teal border border-white/5 px-2 py-1 rounded-lg">
                {stat.change}
              </span>
            </div>
            <p className={`text-3xl font-display font-bold ${stat.color}`}>{stat.value}</p>
          </div>
        ))}
      </div>

      {/* Main Chart Area */}
      <div className="glass-card p-10 scale-in card-stagger-2">
        <div className="flex items-center justify-between mb-10">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-primary flex items-center justify-center shadow-premium">
              <Network className="w-6 h-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-display font-bold text-white mb-1">Knowledge Interaction Map</h3>
              <p className="text-xs text-content-muted">Node relationships and semantic connections</p>
            </div>
          </div>
          <button className="p-3 rounded-xl bg-surface-premium hover:bg-surface-card border border-white/5 text-white transition-all shadow-premium">
            <Share2 size={18} />
          </button>
        </div>

        {/* Premium Placeholder Chart */}
        <div className="h-96 bg-surface-premium rounded-3xl border border-white/5 flex items-center justify-center relative overflow-hidden group shadow-premium">
          <div className="text-center relative z-10 px-6">
            <div className="w-20 h-20 bg-surface-card rounded-full flex items-center justify-center mx-auto mb-6 transform transition-transform group-hover:scale-110 duration-700 shadow-premium">
              <Network className="w-10 h-10 text-primary-light opacity-40" />
            </div>
            <h4 className="text-lg font-display font-bold text-white mb-2">ENA Dynamics Graph</h4>
            <p className="text-sm text-content-muted max-w-xs mx-auto mb-8 font-medium italic">
              "Mapping the invisible threads of collective knowledge construction."
            </p>
            <div className="inline-flex items-center gap-3 px-6 py-2 rounded-full bg-surface-card border border-primary/30 text-[10px] font-bold text-primary-light tracking-widest uppercase shadow-premium">
              Processing Large Dataset
            </div>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
