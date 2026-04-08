import { ArrowRightLeft, GitBranch, Zap, Layers } from 'lucide-react';
import PageContainer from '../components/PageContainer';

export default function Transitions() {
  const transitions = [
    { from: 'State A', to: 'State B', count: 234, percentage: 45 },
    { from: 'State B', to: 'State C', count: 189, percentage: 32 },
    { from: 'State A', to: 'State C', count: 156, percentage: 28 },
    { from: 'State C', to: 'State A', count: 98, percentage: 18 },
  ];

  return (
    <PageContainer
      title="Transitions"
      description="State transition analysis and flow patterns"
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Transition Stats */}
        <div className="lg:col-span-1 space-y-4">
          <div className="bg-white rounded-xl border border-border p-5">
            <div className="flex items-center gap-2 mb-4">
              <GitBranch className="w-4 h-4 text-text-secondary" />
              <span className="text-xs font-medium text-text-secondary">Total Transitions</span>
            </div>
            <p className="text-3xl font-semibold text-text-primary">1,847</p>
            <p className="text-xs text-green-600 mt-1">+12% from last week</p>
          </div>

          <div className="bg-white rounded-xl border border-border p-5">
            <div className="flex items-center gap-2 mb-4">
              <Zap className="w-4 h-4 text-text-secondary" />
              <span className="text-xs font-medium text-text-secondary">Avg Rate</span>
            </div>
            <p className="text-3xl font-semibold text-text-primary">23/min</p>
            <p className="text-xs text-text-secondary mt-1">During peak hours</p>
          </div>
        </div>

        {/* Transition List */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-border p-6">
          <div className="flex items-center justify-between mb-5">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-blue-50 flex items-center justify-center">
                <ArrowRightLeft className="w-5 h-5 text-accent" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-text-primary">Transition Flow</h3>
                <p className="text-xs text-text-secondary">Most common state changes</p>
              </div>
            </div>
          </div>

          <div className="space-y-3">
            {transitions.map((transition, index) => (
              <div key={index} className="flex items-center gap-4 p-3 rounded-lg hover:bg-gray-50 transition-colors">
                <div className="flex items-center gap-3 flex-1">
                  <span className="px-2.5 py-1 bg-gray-100 rounded-md text-xs font-medium text-text-primary">
                    {transition.from}
                  </span>
                  <ArrowRightLeft className="w-4 h-4 text-text-secondary" />
                  <span className="px-2.5 py-1 bg-accent/10 rounded-md text-xs font-medium text-accent">
                    {transition.to}
                  </span>
                </div>
                <div className="text-right">
                  <p className="text-sm font-semibold text-text-primary">{transition.count}</p>
                  <div className="w-24 h-1.5 bg-gray-100 rounded-full mt-1.5">
                    <div
                      className="h-full bg-accent rounded-full"
                      style={{ width: `${transition.percentage}%` }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
