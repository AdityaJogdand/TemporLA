import { Network, TrendingUp, Users, Activity } from 'lucide-react';
import PageContainer from '../components/PageContainer';
import Card from '../components/Card';

export default function ENAAnalysis() {
  const stats = [
    { label: 'Network Density', value: '0.73', change: '+12%' },
    { label: 'Central Nodes', value: '8', change: '+2' },
    { label: 'Avg Connections', value: '4.2', change: '+0.3' },
  ];

  return (
    <PageContainer
      title="ENA Analysis"
      description="Epistemic Network Analysis of interactions and relationships"
    >
      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        {stats.map((stat, index) => (
          <div key={index} className="bg-white rounded-xl border border-border p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-medium uppercase tracking-wide text-text-secondary">
                {stat.label}
              </span>
              <span className="text-xs font-medium text-green-600 bg-green-50 px-2 py-1 rounded-full">
                {stat.change}
              </span>
            </div>
            <p className="text-2xl font-semibold text-text-primary">{stat.value}</p>
          </div>
        ))}
      </div>

      {/* Main Chart Area */}
      <div className="bg-white rounded-xl border border-border p-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-50 flex items-center justify-center">
              <Network className="w-5 h-5 text-accent" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-text-primary">Network Visualization</h3>
              <p className="text-xs text-text-secondary">Node relationships and connections</p>
            </div>
          </div>
        </div>

        {/* Placeholder Chart */}
        <div className="h-80 bg-gradient-to-br from-gray-50 to-gray-100 rounded-xl border border-dashed border-border flex items-center justify-center">
          <div className="text-center">
            <Network className="w-12 h-12 text-text-secondary mx-auto mb-3 opacity-50" />
            <p className="text-sm font-medium text-text-secondary">
              ENA Network Graph
            </p>
            <p className="text-xs text-text-secondary mt-1">
              Visualization coming soon
            </p>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
